import frappe


def execute():
	"""The setting is on by default, but settings saved before it existed hold no value for it."""
	# //// Neoffice — neutralised: upstream turns the year recap on for every existing site. It ranks the people who
	# //// write the most by name and announces Raven's own releases, so ours stays off until a site ticks the box
	# //// (Raven Settings, « Show year recap », whose default is 0 here). To remove if the recap is wanted on by default.
	return
	if "show_year_recap" not in frappe.db.get_singles_dict("Raven Settings"):
		frappe.db.set_single_value("Raven Settings", "show_year_recap", 1)
