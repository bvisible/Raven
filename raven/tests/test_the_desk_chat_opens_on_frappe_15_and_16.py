# //// Neoffice — added file (no upstream equivalent): the desk chat widget is ours since upstream removed it in 3.1 (#2311).
"""The « Business messaging » entry of the desk's menu opens the chat, on Frappe 15 and on Frappe 16.

The entry only wakes the widget that `raven.bundle.js` docks when the desk is ready. Upstream hid its own floating bar on
Frappe 16 (a79c689aa, 2026-01-08), which hid the docked widget too: on Frappe 16 the entry opened nothing, and the icon
never counted what is unread (seen on 2026-12-27). The handler is plain JavaScript; node, which builds it, runs it here.
"""

import json
import subprocess
import unittest
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1] / "public" / "js" / "raven.bundle.js"

# The desk as the handler sees it: what it adds to the page, and what it gives the widget.
DESK = """
const seen = { classes: [], parents: [], docked: null };
const element = () => ({ addClass(names) { seen.classes.push(names); return this; } });
let ready = null;
const page = (name) => ({
	on: (event, handler) => { if (event === "app_ready") ready = handler; },
	find: () => page("main-section"),
	css: () => {},
	append: () => seen.parents.push(name),
});
globalThis.document = { createElement: () => "a new element" };
globalThis.$ = (what) => (what === "a new element" ? element() : page(what === "body" ? "body" : "document"));
globalThis.frappe = {
	boot: { show_raven_chat_on_desk: 1, home_page: "home", versions: { frappe: v.version }, ...v.boot },
	user: { has_role: (role) => role === "Raven User" && v.member },
	is_mobile: () => v.phone,
	require: () => Promise.resolve(),
	ui: { RavenChat: class { constructor({ docked = false }) { seen.docked = docked; } } },
};
"""


def chat(version, phone=False, member=True, **boot):
	"""« docked », « floating » or None: how the chat is put on a desk of this version."""
	handler = "\n".join(
		line for line in BUNDLE.read_text().splitlines() if not line.startswith("import ")
	)
	values = json.dumps({"version": version, "phone": phone, "member": member, "boot": boot})
	script = f"const v = {values};\n{DESK}\n{handler}\nready();\nawait null; await null;\nconsole.log(JSON.stringify(seen));"
	run = subprocess.run(
		["node", "--input-type=module", "-e", script],
		capture_output=True,
		text=True,
		timeout=60,
		check=False,
	)
	if run.returncode or run.stderr:
		raise AssertionError(run.stderr)
	seen = json.loads(run.stdout)
	if seen["docked"] is None:
		return None
	return "docked" if seen["docked"] and seen["parents"] == ["body"] else "floating"


class TestTheDeskChatOpensOnFrappe15And16(unittest.TestCase):
	def test_the_menu_finds_the_docked_chat_on_both_versions(self):
		for version in ("15.93.0", "16.68.0", "16.x.x-develop"):
			with self.subTest(version=version):
				self.assertEqual(chat(version), "docked")

	def test_the_floating_bar_stays_on_frappe_15(self):
		self.assertEqual(chat("15.93.0", neoffice_cockpit_disable=1), "floating")
		self.assertIsNone(chat("16.68.0", neoffice_cockpit_disable=1))

	def test_who_has_no_chat_still_has_none(self):
		self.assertIsNone(chat("16.68.0", phone=True))
		self.assertIsNone(chat("16.68.0", member=False))
		self.assertIsNone(chat("16.68.0", show_raven_chat_on_desk=0))
		self.assertIsNone(chat("17.0.0"))


if __name__ == "__main__":
	unittest.main()
