# //// Neoffice — added file (no upstream equivalent)
# The channel lists and the message search are raw queries: the role permissions of the doctypes never applied to them, so a desk
# account that belonged to a workspace but held no Raven User role received its channels (with the last message of each) and could
# search their messages. Played by real accounts: a Raven User, and an account that is neither a Raven User nor a Raven Admin.
import frappe
from frappe.tests import IntegrationTestCase

from raven.api.raven_channel import get_all_channels, get_channels
from raven.api.search import RavenSearch, get_search_result, search_links

EXTRA_TEST_RECORD_DEPENDENCIES = ["User", "Raven User"]

WORDS = "rolecheckneedle"


class TestADeskAccountWithoutTheRavenRoleReadsNoChannel(IntegrationTestCase):
	def setUp(self):
		# test@example.com owns the workspace, test1 is a Raven User, test2 holds no Raven role. Both are members of the workspace.
		frappe.get_doc("User", "test@example.com").add_roles("Raven Admin", "Raven User")
		frappe.get_doc("User", "test1@example.com").add_roles("Raven User")
		# //// Neoffice — test2 holds a desk role: without one, losing the Raven User role makes it an account of the portal,
		# //// whose row leaves the people list at once (raven/former_colleagues.py).
		frappe.get_doc("User", "test2@example.com").add_roles("Website Manager")
		frappe.get_doc("User", "test2@example.com").remove_roles("Raven Admin", "Raven User")
		frappe.clear_cache()
		# a precondition that speaks: a hook that gave the role back would make every test below meaningless
		self.assertNotIn("Raven User", frappe.get_roles("test2@example.com"))
		self.assertIn("Raven User", frappe.get_roles("test1@example.com"))

		frappe.set_user("test@example.com")
		workspace = frappe.get_doc(
			{"doctype": "Raven Workspace", "workspace_name": "Role Check Workspace", "type": "Public"}
		).insert()
		for user in ("test1@example.com", "test2@example.com"):
			frappe.get_doc(
				{"doctype": "Raven Workspace Member", "user": user, "workspace": workspace.name}
			).insert(ignore_permissions=True)
		self.channel = frappe.get_doc(
			{
				"doctype": "Raven Channel",
				"channel_name": "role-check-public",
				"type": "Public",
				"workspace": workspace.name,
			}
		).insert()
		frappe.get_doc(
			{
				"doctype": "Raven Message",
				"channel_id": self.channel.name,
				"message_type": "Text",
				"text": f"about {WORDS}",
			}
		).insert()
		frappe.clear_cache()

	def tearDown(self):
		frappe.db.rollback()
		frappe.set_user("Administrator")
		frappe.clear_cache()

	def test_an_account_without_the_role_is_refused_the_channel_lists(self):
		frappe.set_user("test2@example.com")
		for lister in (get_all_channels, get_channels):
			with self.subTest(lister=lister.__name__), self.assertRaises(frappe.PermissionError):
				lister()

	def test_an_account_without_the_role_is_refused_the_message_search(self):
		frappe.set_user("test2@example.com")
		searches = {
			"get_search_result": lambda: get_search_result(filter_type="Message", search_text=WORDS),
			"search_links": lambda: search_links(search_text=WORDS),
			# the permission filter of the search index, which reads the same list of channels (the index itself is not built here)
			"the index's permission filter": lambda: RavenSearch().get_search_filters(),
		}
		for name, search in searches.items():
			with self.subTest(search=name), self.assertRaises(frappe.PermissionError):
				search()

	def test_a_raven_user_still_lists_the_channels_of_the_workspace(self):
		frappe.set_user("test1@example.com")
		self.assertIn(self.channel.name, {c["name"] for c in get_all_channels()["channels"]})
		self.assertIn(self.channel.name, {c["name"] for c in get_channels()})

	def test_a_raven_user_still_finds_the_message_of_the_workspace(self):
		frappe.set_user("test1@example.com")
		found = get_search_result(filter_type="Message", search_text=WORDS)
		self.assertEqual(len(found), 1)
		self.assertEqual(found[0]["channel_id"], self.channel.name)
		self.assertIn(self.channel.name, RavenSearch().get_search_filters()["parent_channel_id"])

	def test_the_administrator_is_not_locked_out(self):
		frappe.set_user("Administrator")
		get_all_channels()
		get_channels()
		get_search_result(filter_type="Message", search_text=WORDS)
