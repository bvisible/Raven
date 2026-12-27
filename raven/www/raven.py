# //// Neoffice - Frappe Shell Native (1c1c81edc, 2026-05-11 "feat(frappe-shell): integrate native Frappe sidebar+navbar in /raven"): module docstring for the
# //// rewritten controller.
"""Controller Jinja for the /raven website page (and all its sub-routes).

Populates the context with:
  - boot               -> window.frappe.boot for FrappeSidebar/Navbar + frappe-react-sdk
  - csrf_token         -> for POST calls to /api/method/*
  - neoffice_theme_css_url -> `neoffice-theme.css` (theme shell)
  - PWA metadata       -> kept from the original Raven controller (icons,
                          splash screens, app_name, preload_links).

Pattern aligned with mint/www/mint.py and the Frappe Shell Native doc.
"""
import json
import re

import frappe
import frappe.sessions
from frappe import _
from frappe.utils.telemetry import capture

# //// Neoffice - Frappe Shell Native (1c1c81edc, 2026-05-11 "feat(frappe-shell): integrate native Frappe sidebar+navbar in /raven"): the curated mini-boot.
from raven.api.boot import get_navbar_boot

no_cache = 1

SCRIPT_TAG_PATTERN = re.compile(r"\<script[^<]*\</script\>")
CLOSING_SCRIPT_TAG_PATTERN = re.compile(r"</script\>")


# //// Neoffice - Frappe Shell Native (1c1c81edc, 2026-05-11 "feat(frappe-shell): integrate native Frappe sidebar+navbar in /raven"): resolves
# //// neoffice-theme.css to its hashed URL, so the chrome around Raven is styled. The desk's own sheet is not loaded
# //// (22.12.2026): its utility classes win over Raven's of the same name (see apps/web/index.html).
def _get_asset_url(asset_path: str) -> str:
	"""Resolve `<bundle>.bundle.css|js` to its hashed URL via Frappe's assets map.

	Returns an empty string when no hashed URL is found, so the caller can fall
	back to a non-hashed path.
	"""
	if ".bundle." not in asset_path:
		return ""
	try:
		from frappe.utils.jinja_globals import bundled_asset

		resolved = bundled_asset(asset_path) or ""
		if resolved and ".bundle." in resolved and resolved != asset_path:
			return resolved
		return ""
	except Exception:
		return ""


def get_context(context):
	csrf_token = frappe.sessions.get_csrf_token()
	# Manually commit the CSRF token here
	frappe.db.commit()  # nosemgrep

	if frappe.session.user == "Guest":
		boot = frappe.website.utils.get_boot_data()
	else:
		try:
			# //// Neoffice - Frappe Shell Native (1c1c81edc, 2026-05-11 "feat(frappe-shell): integrate native Frappe sidebar+navbar in /raven"): frappe.sessions.get() ships the whole
			# //// desk bootinfo - large, and full of keys the SPA never reads. get_navbar_boot() returns the
			# //// ~28 keys the embedded sidebar/navbar actually need, guarantees the defensive ones exist and
			# //// bakes the UI translations into __messages (without them the chrome renders in English).
			# Curated mini-boot designed for FrappeNavbar/FrappeSidebar rather
			# than the full frappe.sessions.get() payload. Keeps surface small
			# and stable, guarantees defensive keys (is_fc_site, developer_mode)
			# are always set, and bakes UI translations into __messages so the
			# embedded shell renders in the user's language.
			boot = get_navbar_boot()
		except Exception as e:
			raise frappe.SessionBootFailed from e

	# Lets the client pick the socket.io port the same way desk does
	boot["dev_server"] = frappe._dev_server
	boot["layout_direction"] = layout_direction()
	# The scheduled messages settings warn when server scripts are off. Same default as Frappe.
	# Site config often holds 0 or 1, and the client checks for false.
	boot["server_script_enabled"] = frappe.session.user != "Guest" and bool(
		frappe.conf.get("server_script_enabled", False)
	)
	boot_json = frappe.as_json(boot, indent=None, separators=(",", ":"))
	boot_json = SCRIPT_TAG_PATTERN.sub("", boot_json)
	boot_json = CLOSING_SCRIPT_TAG_PATTERN.sub("", boot_json)
	boot_json = json.dumps(boot_json)

	context.update(
		{
			"build_version": frappe.utils.get_build_version(),
			"boot": boot_json,
			"csrf_token": csrf_token,
			# On the html tag, so the first paint already has the right direction.
			"lang": frappe.local.lang,
			"layout_direction": boot["layout_direction"],
		}
	)

	# //// Neoffice - the look of the chrome around Raven. Neither desk.bundle.js nor desk.bundle.css is loaded.
	context["neoffice_theme_css_url"] = (
		_get_asset_url("neoffice-theme.css") or "/assets/neoffice_theme/css/neoffice-theme.css"
	)

	app_name = frappe.get_website_settings("app_name") or frappe.get_system_settings("app_name")

	# //// Neoffice - the page title names the app as the cockpit's menu does, « Messagerie d'entreprise » (Jérémy,
	# //// 27.10; it read "Synk" from 1d6dea095, 2026-01-03). Upstream: "Raven".
	if app_name and app_name != "Frappe":
		context["app_name"] = app_name + " | " + _("Business messaging")
	else:
		context["app_name"] = _("Business messaging")
	# //// Neoffice - the name under the icon of the app installed on an iPhone: short, iOS cuts a long one.
	context["home_screen_title"] = _("Messaging")

	favicon = get_favicon()

	# //// Neoffice - Synk's icons are the brand's chat bubble, the drawing the cockpit shows for Synk, rendered
	# //// by neoffice_theme (maintenance#1316, 2026-10-08): Streamline's licence keeps the drawing and its renders
	# //// out of this public repository, which only names their address. Upstream's defaults were the Raven mark.
	# //// The touch icon no longer yields to the site's favicon: it is the icon of the app installed on iOS, and on
	# //// Android the manifest's icons, which are static, are Synk's whatever the site's favicon.
	synk_icons = "/assets/neoffice_theme/icons/synk"
	chat_bubble = "/assets/neoffice_theme/icons/streamline/chat-bubble-text.svg"
	context["icon_96"] = favicon or f"{synk_icons}/icon-96.png"
	context["apple_touch_icon"] = f"{synk_icons}/apple-touch-icon.png"
	context["mask_icon"] = favicon or chat_bubble
	context["favicon_svg"] = favicon or chat_bubble
	context["favicon_ico"] = favicon or f"{synk_icons}/icon-48.png"
	context["sitename"] = boot.get("sitename")

	if frappe.session.user != "Guest":
		capture("active_site", "raven")

	return context


# nosemgrep: guest-whitelisted-method
@frappe.whitelist(methods=["POST"], allow_guest=True, rate_limit=None)
def get_context_for_dev():
	if not frappe.conf.developer_mode:
		frappe.throw(_("This method is only meant for developer mode"))
	return json.loads(get_boot())


def get_boot():
	try:
		# //// Neoffice - Frappe Shell Native (1c1c81edc, 2026-05-11 "feat(frappe-shell): integrate native Frappe sidebar+navbar in /raven"): the dev-server context must return the
		# //// same mini-boot as production, or the chrome behaves differently in dev.
		# Curated mini-boot — same payload as get_context() so dev parity is kept.
		boot = get_navbar_boot()
	except Exception as e:
		raise frappe.SessionBootFailed from e

	boot["push_relay_server_url"] = frappe.conf.get("push_relay_server_url")
	boot["dev_server"] = frappe._dev_server
	boot["layout_direction"] = layout_direction()
	boot_json = frappe.as_json(boot, indent=None, separators=(",", ":"))
	boot_json = SCRIPT_TAG_PATTERN.sub("", boot_json)
	boot_json = CLOSING_SCRIPT_TAG_PATTERN.sub("", boot_json)
	boot_json = json.dumps(boot_json)

	return boot_json


def layout_direction() -> str:
	"""Right to left for the user's language when Frappe says so, else left to right."""
	from frappe.utils.jinja_globals import is_rtl

	return "rtl" if is_rtl() else "ltr"


def get_favicon():
	"""The site's own icon when Raven Settings opts into it; None means Raven's own artwork."""
	if frappe.db.get_single_value("Raven Settings", "use_website_favicon"):
		return frappe.get_website_settings("favicon")
	return None
