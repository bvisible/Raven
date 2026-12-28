# //// Neoffice — added file (no upstream equivalent): the customers of the portal still in the people list of the chat, put
# //// there while their account was a System User, leave it (raven/former_colleagues.py says who stays and why).
import frappe

from raven.former_colleagues import leave_the_people_list


def execute():
	disabled = frappe.get_all("Raven User", filters={"type": "User", "enabled": 0}, pluck="name")
	gone = 0
	for name in disabled:
		frappe.db.savepoint("people_list")
		try:
			gone += leave_the_people_list(name)
		except Exception:
			# One row something else still names must not stop the migrate, nor the others.
			frappe.db.rollback(save_point="people_list")
			frappe.log_error(
				"Raven: a customer stays in the people list", f"{name}\n\n{frappe.get_traceback()}"
			)
	print(f"raven: {gone} customers of the portal left the people list")
