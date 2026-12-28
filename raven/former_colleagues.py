# //// Neoffice — added file (no upstream equivalent). The people list of the chat is for colleagues. An account that was once
# //// a System User was put in it (« auto_add_system_users »); made a customer of the portal since, it lost the role and its
# //// row was only disabled: the customer stayed in the list, badged « Disabled », for good (seen on a customer's instance
# //// on 28.12.2026, four customers there since April). Upstream keeps the row because a messenger's accounts are all
# //// colleagues: the name of someone who left must still stand over what they wrote. That reason is kept here: whoever
# //// wrote something, or was written to, stays.
import frappe


def leave_the_people_list(raven_user: str) -> bool:
	"""Take a customer of the portal out of the people list, unless a conversation still needs their name.

	Says whether the row went. Only a disabled person whose account is a Website User without the « Raven User » role is
	looked at: a customer someone gave the chat to on purpose holds that role and keeps their place.
	"""
	row = frappe.db.get_value(
		"Raven User", raven_user, ["name", "user", "type", "enabled"], as_dict=True
	)
	if not row or row.type != "User" or row.enabled or not row.user:
		return False
	if frappe.db.get_value("User", row.user, "user_type") != "Website User":
		return False
	if frappe.db.exists("Has Role", {"parent": row.user, "parenttype": "User", "role": "Raven User"}):
		return False

	conversations = _conversations_of(row)
	if frappe.db.exists("Raven Message", {"owner": row.user}) or (
		conversations and frappe.db.exists("Raven Message", {"channel_id": ["in", conversations]})
	):
		return False

	# A conversation opened with them and left empty: it names them, and would refuse their removal.
	for channel in conversations:
		frappe.delete_doc("Raven Channel", channel, ignore_permissions=True)
	frappe.delete_doc("Raven User", row.name, ignore_permissions=True)
	return True


def _conversations_of(row) -> list[str]:
	"""The direct conversations of this person, whichever side they are written on."""
	names = set()
	for side in ("dm_user_1", "dm_user_2"):
		names.update(
			frappe.get_all("Raven Channel", filters={"is_direct_message": 1, side: row.name}, pluck="name")
		)
	# An older conversation holds its two people as members only.
	joined = frappe.get_all("Raven Channel Member", filters={"user_id": row.name}, pluck="channel_id")
	if joined:
		names.update(
			frappe.get_all(
				"Raven Channel", filters={"is_direct_message": 1, "name": ["in", joined]}, pluck="name"
			)
		)
	return sorted(names)
