# //// Neoffice — added file (no upstream equivalent): a customer of the portal is not listed among the colleagues of the chat
# //// (raven/former_colleagues.py and the patch customers_leave_the_people_list, 28.12.2026).
from unittest.mock import patch

import frappe

# //// Neoffice - Frappe v15 has no frappe.tests.IntegrationTestCase (v16): its FrappeTestCase plays it.
try:
	from frappe.tests import IntegrationTestCase
except ImportError:
	from frappe.tests.utils import FrappeTestCase as IntegrationTestCase

from raven.patches.neoffice.customers_leave_the_people_list import execute

CUSTOMER = "raven-former-customer@example.com"
COLLEAGUE = "raven-former-colleague@example.com"


class TestCustomersLeaveThePeopleList(IntegrationTestCase):
	def setUp(self):
		# No e-mail leaves the run: the fork sends at once and commits, a rollback would not take it back.
		self.sendmail = patch("frappe.sendmail")
		self.sendmail.start()
		frappe.set_user("Administrator")
		# A savepoint, never a rollback of the whole transaction: that one takes the global test records of the run with it.
		frappe.db.savepoint("people_list_test")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback(save_point="people_list_test")
		self.sendmail.stop()

	def _account(self, email, *roles):
		return frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": email.split("@")[0],
				"send_welcome_email": 0,
				"roles": [{"role": role} for role in roles],
			}
		).insert(ignore_permissions=True)

	def _customer_left_in_the_list(self):
		"""A row as the old versions left it: disabled, its account a Website User without the role."""
		self._account(CUSTOMER)
		frappe.db.set_value("User", CUSTOMER, "user_type", "Website User")
		frappe.db.delete("Has Role", {"parent": CUSTOMER, "role": "Raven User"})
		if not frappe.db.exists("Raven User", CUSTOMER):
			frappe.get_doc(
				{"doctype": "Raven User", "type": "User", "user": CUSTOMER, "full_name": "Former Customer"}
			).insert(ignore_permissions=True)
		frappe.db.set_value("Raven User", CUSTOMER, "enabled", 0)

	def _conversation(self):
		"""A direct conversation between the colleague and the customer, as the desk opens it."""
		self._account(COLLEAGUE, "Raven User", "Website Manager")
		channel = frappe.get_doc(
			{
				"doctype": "Raven Channel",
				"channel_name": f"{CUSTOMER} _ {COLLEAGUE}",
				"is_direct_message": 1,
			}
		)
		channel.flags.is_created_by_bot = True  # its members are written here, not read from the session
		channel.insert(ignore_permissions=True)
		frappe.db.set_value(
			"Raven Channel", channel.name, {"dm_user_1": CUSTOMER, "dm_user_2": COLLEAGUE}
		)
		return channel.name

	def _message(self, channel, author):
		message = frappe.get_doc(
			{"doctype": "Raven Message", "channel_id": channel, "message_type": "Text", "text": "Bonjour"}
		)
		message.name = frappe.generate_hash(length=10)
		message.owner = author
		message.db_insert()

	def test_a_customer_left_by_the_old_versions_goes_with_the_empty_conversation(self):
		self._customer_left_in_the_list()
		channel = self._conversation()
		execute()
		self.assertFalse(frappe.db.exists("Raven User", CUSTOMER))
		self.assertFalse(frappe.db.exists("Raven Channel", channel))
		self.assertTrue(frappe.db.exists("User", CUSTOMER), "the account of the portal is not touched")
		self.assertTrue(frappe.db.get_value("Raven User", COLLEAGUE, "enabled"))

	def test_whoever_wrote_or_was_written_to_stays(self):
		for author in (CUSTOMER, COLLEAGUE):
			with self.subTest(author=author):
				frappe.db.savepoint("one_author")
				self._customer_left_in_the_list()
				channel = self._conversation()
				self._message(channel, author)
				execute()
				self.assertTrue(frappe.db.exists("Raven User", CUSTOMER))
				self.assertTrue(frappe.db.exists("Raven Channel", channel))
				frappe.db.rollback(save_point="one_author")

	def test_a_colleague_who_loses_the_chat_stays_listed_as_disabled(self):
		account = self._account(COLLEAGUE, "Raven User", "Website Manager")
		account.set("roles", [role for role in account.roles if role.role != "Raven User"])
		account.save(ignore_permissions=True)
		execute()
		self.assertEqual(frappe.db.get_value("User", COLLEAGUE, "user_type"), "System User")
		self.assertEqual(frappe.db.get_value("Raven User", COLLEAGUE, "enabled"), 0)

	def test_an_account_that_becomes_a_customer_leaves_at_once(self):
		account = self._account(CUSTOMER, "Raven User", "Website Manager")
		self.assertTrue(frappe.db.exists("Raven User", CUSTOMER))
		account.set("roles", [])
		account.save(ignore_permissions=True)
		self.assertEqual(frappe.db.get_value("User", CUSTOMER, "user_type"), "Website User")
		self.assertFalse(frappe.db.exists("Raven User", CUSTOMER))
