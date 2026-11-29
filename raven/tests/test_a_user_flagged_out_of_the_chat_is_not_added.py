# //// Neoffice — added file (no upstream equivalent).
"""A User saved with `flags.deleting_raven_user` is left out of the company chat, and nothing is raised.

neoffice_theme marks the named accounts of an accounting firm with that flag on every save and refuses a Raven User for
them (`guard_raven_user`). `add_user_to_raven` stopped reading the flag when upstream rewrote it: it then tried to add the
account, the theme's guard threw, and the account's first sign-in failed with a 403. No site needed: the lookups are mocked.
"""

import unittest
from unittest.mock import patch

import frappe

from raven.raven.doctype.raven_user.raven_user import add_user_to_raven


class TestAUserFlaggedOutOfTheChatIsNotAdded(unittest.TestCase):
	def test_a_flagged_user_is_neither_looked_up_nor_added(self):
		doc = frappe._dict(name="seat@firm.example", flags=frappe._dict(deleting_raven_user=True))
		with patch.object(frappe.db, "exists") as exists, patch.object(frappe, "new_doc") as new_doc:
			add_user_to_raven(doc, "validate")
		exists.assert_not_called()
		new_doc.assert_not_called()

	def test_an_unflagged_user_is_still_looked_up(self):
		doc = frappe._dict(name="person@firm.example", flags=frappe._dict(), roles=[])
		with patch.object(frappe.db, "exists", return_value=False) as exists, patch.object(
			frappe, "new_doc"
		) as new_doc:
			add_user_to_raven(doc, "validate")
		self.assertTrue(exists.called)
		new_doc.assert_not_called()
