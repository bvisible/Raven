# //// Neoffice — added file (no upstream equivalent): the desk chat widget is ours since upstream removed it in 3.1 (#2311).
"""The desk chat says where the unread messages are (neoffice-maintenance#1609).

Its header said « 2 unread » and nothing led to them: the count was a text, and a row with something unread kept its place
among forty others, in the same letters. The rows are now first, whatever their kind, and the count opens the first one.
The rule is plain JavaScript (`raven_chat/utils/unread.js`); node, which builds the widget, runs it here.
"""

import json
import subprocess
import unittest
from pathlib import Path

WIDGET = Path(__file__).resolve().parents[1] / "public" / "js" / "raven_chat"
CHANNELS = [{"name": "general"}, {"name": "sales"}, {"name": "stock"}]
DMS = [{"name": "ana", "is_direct_message": 1}, {"name": "bob", "is_direct_message": 1}]


def in_node(expression: str, **values):
    """The value of `expression` in node, with the exports of `unread.js` as `unread` and `values` as `v`."""
    source = json.dumps((WIDGET / "utils" / "unread.js").read_text())
    script = f"""
		const unread = await import("data:text/javascript," + encodeURIComponent({source}));
		const v = {json.dumps(values)};
		console.log(JSON.stringify({expression}));
	"""
    run = subprocess.run(
        ["node", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    if run.returncode:
        raise AssertionError(run.stderr)
    return json.loads(run.stdout)


def counted(**counts):
    return [{"name": name, "unread_count": count} for name, count in counts.items()]


class TestTheDeskChatShowsWhereTheUnreadMessagesAre(unittest.TestCase):
    def rows(self, counts):
        parts = in_node(
            "unread.unreadFirst(v.channels, v.dms, v.counts)",
            channels=CHANNELS,
            dms=DMS,
            counts=counts,
        )
        return {
            part: [(row["channel"]["name"], row["count"]) for row in rows]
            for part, rows in parts.items()
        }

    def opened(self, counts, on_screen="", channels=CHANNELS, dms=DMS):
        return in_node(
            "unread.firstUnread(v.channels, v.dms, v.counts, v.on_screen)",
            channels=channels,
            dms=dms,
            counts=counts,
            on_screen=on_screen,
        )

    def test_what_is_unread_comes_first_and_the_others_keep_their_place(self):
        self.assertEqual(
            self.rows(counted(bob=3, sales=1)),
            {
                "unread": [("sales", 1), ("bob", 3)],
                "channels": [("general", 0), ("stock", 0)],
                "dmChannels": [("ana", 0)],
            },
        )

    def test_a_list_with_nothing_unread_is_the_list_of_before(self):
        self.assertEqual(
            self.rows(counted(general=0)),
            {
                "unread": [],
                "channels": [("general", 0), ("sales", 0), ("stock", 0)],
                "dmChannels": [("ana", 0), ("bob", 0)],
            },
        )

    def test_the_count_opens_the_first_conversation_with_something_unread(self):
        self.assertEqual(self.opened(counted(bob=3, sales=1)), "sales")
        self.assertEqual(self.opened(counted(bob=3)), "bob")

    def test_the_count_goes_on_to_the_next_one_when_the_first_is_on_screen(self):
        self.assertEqual(self.opened(counted(bob=3, sales=1), on_screen="sales"), "bob")
        self.assertEqual(self.opened(counted(sales=1), on_screen="sales"), "sales")

    def test_the_count_leads_somewhere_before_the_list_was_ever_read(self):
        self.assertEqual(
            self.opened(counted(general=0, bob=3), channels=[], dms=[]), "bob"
        )

    def test_the_panel_uses_the_rule_and_the_count_is_a_button(self):
        header = (WIDGET / "components" / "layout" / "Header.jsx").read_text()
        self.assertIn(
            '<button className="raven-unread-count" onClick={openFirstUnread}>', header
        )
        self.assertIn(
            "unreadFirst(",
            (WIDGET / "components" / "layout" / "ChannelList.jsx").read_text(),
        )
