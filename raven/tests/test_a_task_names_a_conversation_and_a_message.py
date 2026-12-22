# //// Neoffice — added file (no upstream equivalent): what a task between colleagues says of a conversation (raven/neo_tasks.py).
import frappe
from frappe.tests.utils import FrappeTestCase

from raven import neo_tasks


class TestATaskNamesAConversationAndAMessage(FrappeTestCase):
	def setUp(self):
		self.addCleanup(frappe.set_user, "Administrator")
		self.anna = self.person("Anna")
		self.ben = self.person("Ben")

	def person(self, name):
		email = f"essais+raven-tasks-{name.lower()}@neoemail.ch"
		if not frappe.db.exists("User", email):
			frappe.get_doc(
				{"doctype": "User", "email": email, "first_name": name, "send_welcome_email": 0}
			).insert(ignore_permissions=True)
		return email

	def row(self, doctype, **values):
		"""A row as the table holds it: only its names are read here, not what Raven does when one is made."""
		doc = frappe.get_doc({"doctype": doctype, "name": frappe.generate_hash(length=10), **values})
		doc.db_insert()
		return doc.name

	def message(self, **values):
		return self.row("Raven Message", message_type="Text", **values)

	def test_a_direct_conversation_is_the_other_person(self):
		name = self.row(
			"Raven Channel",
			channel_name=f"{self.anna} _ {self.ben}",
			is_direct_message=1,
			dm_user_1=self.anna,
			dm_user_2=self.ben,
		)
		for reader, said in ((self.anna, "Ben"), (self.ben, "Anna")):
			frappe.set_user(reader)
			place = neo_tasks.channels([name])[name]
			self.assertEqual((place["title"], place["route"]), (said, f"/raven/dm-channel/{name}"))

	def test_a_channel_is_its_name_and_a_thread_is_what_started_it(self):
		channel = self.row("Raven Channel", channel_name="fair", workspace="Our house", type="Public")
		self.assertEqual(
			neo_tasks.channels([channel])[channel],
			{"title": "#fair", "kind": "Conversation", "route": f"/raven/Our%20house/{channel}"},
		)
		message = self.message(channel_id=channel, text="<p>Who <b>orders</b>\n the roll-ups?</p>")
		thread = self.row("Raven Channel", channel_name=message, is_thread=1, type="Private")
		self.assertEqual(
			neo_tasks.channels([thread])[thread],
			{"title": "Who orders the roll-ups?", "kind": "Message", "route": f"/raven/message/{message}"},
		)

	def test_a_long_message_is_cut_and_a_file_says_its_name(self):
		long = self.message(channel_id="x", content="word " * 60)
		plan = self.message(channel_id="x", file="/private/files/plan of the hall.pdf?fid=1")
		said = neo_tasks.messages([long, plan])
		self.assertLessEqual(len(said[long]["title"]), neo_tasks.EXCERPT + 1)
		self.assertTrue(said[long]["title"].endswith("…"))
		self.assertEqual(said[plan]["title"], "plan of the hall.pdf")
		self.assertEqual(neo_tasks.messages([]), {})
