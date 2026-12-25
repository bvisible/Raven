# //// Neoffice — added file (no upstream equivalent)
# Mentions, threads, notifications, saved messages and their counters are raw queries: the role permissions of the doctypes do not
# filter them, so each of these methods asks for the Raven User role itself. Played by real accounts: a Raven User, a desk account
# without the role and a customer of the portal. The last two are in the same places as the first: only the role tells them apart.
import json

import frappe
from frappe.tests import IntegrationTestCase
from frappe.tests.roles import make_persona

from raven.api.mentions import get_mentions, get_unread_mention_count
from raven.api.mobile_chat import get_ai_conversations, get_thread_messages
from raven.api.notifications import get_notifications, get_unread_notification_message_ids
from raven.api.raven_message import get_saved_messages, get_unread_count_for_channels
from raven.api.threads import get_all_threads, get_other_threads, get_unread_threads

EXTRA_TEST_RECORD_DEPENDENCIES = ["User", "Raven User"]

AUTHOR = "test@example.com"
RAVEN_USER = "test1@example.com"
DESK_ACCOUNT = "test2@example.com"
PORTAL_ACCOUNT = "raven-role-portal@example.com"


class TestTheChatsOwnListsAskForTheRavenRole(IntegrationTestCase):
	def setUp(self):
		self.addCleanup(self.put_back)
		frappe.get_doc("User", AUTHOR).add_roles("Raven Admin", "Raven User")
		frappe.get_doc("User", RAVEN_USER).add_roles("Raven User")
		frappe.get_doc("User", DESK_ACCOUNT).remove_roles("Raven Admin", "Raven User")
		make_persona("portal_customer", email=PORTAL_ACCOUNT)
		frappe.clear_cache()
		self.assertIn("Raven User", frappe.get_roles(RAVEN_USER))
		for account in (DESK_ACCOUNT, PORTAL_ACCOUNT):
			self.assertNotIn("Raven User", frappe.get_roles(account))
		self.people = (RAVEN_USER, DESK_ACCOUNT, PORTAL_ACCOUNT)

		frappe.set_user(AUTHOR)
		self.workspace = frappe.get_doc(
			{"doctype": "Raven Workspace", "workspace_name": "Role Lists Workspace", "type": "Public"}
		).insert()
		for person in self.people:
			self.row("Raven Workspace Member", user=person, workspace=self.workspace.name)
		self.channel = frappe.get_doc(
			{
				"doctype": "Raven Channel",
				"channel_name": "role-lists-public",
				"type": "Public",
				"workspace": self.workspace.name,
			}
		).insert()
		self.join(self.channel.name)
		self.message = self.a_message(self.channel.name)
		for person in self.people:
			self.row(
				"Raven Mention",
				parent=self.message.name,
				parenttype="Raven Message",
				parentfield="mentions",
				user=person,
			)
		self.message.db_set("_liked_by", json.dumps(list(self.people)), update_modified=False)
		# one thread the three accounts are in, one they are not, and one with an assistant
		self.joined = self.a_thread(self.message)
		self.join(self.joined)
		self.not_joined = self.a_thread(self.a_message(self.channel.name))
		self.assistant = self.a_thread(self.a_message(self.channel.name), is_ai_thread=1)
		self.join(self.assistant)
		for thread in (self.joined, self.assistant):
			self.a_message(thread)
		frappe.clear_cache()

	def put_back(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()
		frappe.clear_cache()

	def row(self, doctype, **values):
		# A row as the chat finds it, without the controllers: they would not let an account without the role in.
		doc = frappe.new_doc(doctype)
		doc.update(values)
		doc.name = frappe.generate_hash(length=10)
		doc.db_insert()
		return doc

	def join(self, channel):
		for person in self.people:
			self.row("Raven Channel Member", channel_id=channel, user_id=person, last_visit="2000-11-11")

	def a_message(self, channel):
		return frappe.get_doc(
			{
				"doctype": "Raven Message",
				"channel_id": channel,
				"message_type": "Text",
				"text": "about the role",
			}
		).insert()

	def a_thread(self, message, is_ai_thread=0):
		message.db_set("is_thread", 1, update_modified=False)
		thread = frappe.new_doc("Raven Channel")
		thread.update(
			{
				"channel_name": message.name,
				"type": "Private",
				"workspace": self.workspace.name,
				"is_thread": 1,
				"is_ai_thread": is_ai_thread,
			}
		)
		thread.name = message.name
		thread.db_insert()
		self.row("Raven Channel Member", channel_id=thread.name, user_id=AUTHOR)
		return thread.name

	def the_lists(self):
		"""Each method, and what a Raven User finds in it."""
		return {
			# before the list: reading the mentions is what makes them read
			"get_unread_mention_count": (lambda: [get_unread_mention_count()], 1),
			"get_mentions": (lambda: names(get_mentions()), self.message.name),
			"get_all_threads": (lambda: names(get_all_threads()), self.joined),
			"get_other_threads": (lambda: names(get_other_threads()), self.not_joined),
			"get_unread_threads": (lambda: names(get_unread_threads()), self.joined),
			"get_ai_conversations": (lambda: names(get_ai_conversations()), self.assistant),
			"get_thread_messages": (lambda: names(get_thread_messages(self.joined)), self.message.name),
			"get_notifications": (
				lambda: [row["message_id"] for row in get_notifications(notification_type="mention")],
				self.message.name,
			),
			"get_unread_notification_message_ids": (get_unread_notification_message_ids, self.message.name),
			"get_saved_messages": (lambda: names(get_saved_messages()), self.message.name),
			"get_unread_count_for_channels": (
				lambda: names(get_unread_count_for_channels()),
				self.channel.name,
			),
		}

	def test_a_raven_user_finds_their_own(self):
		frappe.set_user(RAVEN_USER)
		for name, (read, expected) in self.the_lists().items():
			with self.subTest(method=name):
				self.assertIn(expected, read())

	def test_an_account_without_the_role_is_refused(self):
		for account in (DESK_ACCOUNT, PORTAL_ACCOUNT):
			frappe.set_user(account)
			for name, (read, _expected) in self.the_lists().items():
				with self.subTest(account=account, method=name), self.assertRaises(frappe.PermissionError):
					read()

	def test_the_administrator_is_not_locked_out(self):
		frappe.set_user("Administrator")
		for name, (read, _expected) in self.the_lists().items():
			with self.subTest(method=name):
				read()


def names(rows):
	return [row["name"] for row in rows]
