import frappe

import raven
from raven.www.raven import get_favicon

# The app's OAuth redirect URI; the RN app used the bare "raven.thecommit.company:".
NATIVE_REDIRECT_URI = "raven.thecommit.company://oauth"
# //// Neoffice - the Synk app (apps/mobile, bundle io.synk.app) signs in through this redirect.
SYNK_REDIRECT_URI = "io.synk.app:"
# Bump to prompt older app builds to update; the app compares its own version against it.
MIN_APP_VERSION = "3.1.0"


def has_auth_method() -> bool:
	# Frappe 17 checks a client's token endpoint auth method; 15 and 16 have no such field.
	return frappe.get_meta("OAuth Client").has_field("token_endpoint_auth_method")


def make_public(client) -> None:
	"""The app keeps no secret; it proves itself with PKCE, which Frappe requires of public clients."""
	if has_auth_method():
		client.token_endpoint_auth_method = "None"


def usable_client_id(client_id: str | None) -> str | None:
	"""The client, when the app can sign in with it: its redirect URI listed, no secret demanded."""
	if not client_id:
		return None
	fields = (
		["redirect_uris", "token_endpoint_auth_method"] if has_auth_method() else ["redirect_uris"]
	)
	client = frappe.db.get_value("OAuth Client", client_id, fields, as_dict=True)
	if not client or NATIVE_REDIRECT_URI not in (client.redirect_uris or "").split():
		return None
	if has_auth_method() and client.token_endpoint_auth_method != "None":
		return None
	return client_id


# //// Neoffice - a guest reads it before sign-in, to add the site: the site's public identity
# //// only (no document, no user); the mark on the def line says so to the permission check
# //// (maintenance#3818).
# nosemgrep: guest-whitelisted-method
@frappe.whitelist(allow_guest=True, methods=["GET", "POST"], rate_limit=None)
def get_client_id():  # permission-check: ok a guest adds the site before sign-in, public identity
	"""What the app needs before login: OAuth client, versions, site identity. Stored on the device."""
	app_name = frappe.get_website_settings("app_name") or frappe.get_system_settings("app_name")

	if not app_name or app_name == "Frappe":
		app_name = "Raven"

	# //// Neoffice - read here, handed out as it is (see "client_id" below).
	client_id = frappe.db.get_single_value("Raven Settings", "oauth_client")

	return {
		# //// Neoffice - upstream (#2266, 2026-09-25) hands out the client only when it accepts its
		# //// native app's redirect (usable_client_id). Our sites' client serves our own apps (the Neoffice
		# //// app, io.neoffice.app:, made by neoffice_theme.mobile.ensure_all_oauth_clients), which that
		# //// check does not know: they would read no client_id. The configured client is handed out,
		# //// as before (30.09.2026), and None when there is none (the single reads "" then).
		"client_id": client_id or None,
		"system_timezone": frappe.get_system_settings("time_zone"),
		"app_name": app_name,
		"sitename": frappe.local.site,
		# //// Neoffice - the site's canonical address: the hub gives a site a new address and its old one redirects to
		# //// it only for a while; the app moves its stored address to this one when they differ (maintenance#3818).
		"site_url": frappe.utils.get_url(),
		# Read from the modules: Frappe's get_versions is closed to guests.
		"raven_version": raven.__version__,
		"frappe_version": frappe.__version__,
		"min_app_version": MIN_APP_VERSION,
		# Only a favicon the site set for itself; the app carries Raven's own artwork.
		"logo": get_favicon(),
	}


# TODO: API to fetch boot information for the app - settings like GIF API key etc.


@frappe.whitelist(methods=["POST"])
def create_oauth_client():
	"""Creates, or repairs, the OAuth client the app signs in with. Runs on install and by the
	3.1 patch; by hand with `bench execute` when a site needs it again."""
	raven_settings = frappe.get_doc("Raven Settings")
	existing_oauth_client = raven_settings.oauth_client

	# A settings link to a client since deleted gets a fresh one.
	if existing_oauth_client and frappe.db.exists("OAuth Client", existing_oauth_client):
		oauth_client = frappe.get_doc("OAuth Client", existing_oauth_client)
	else:
		oauth_client = frappe.new_doc("OAuth Client")

	oauth_client.app_name = "Raven Mobile"
	oauth_client.scopes = "all openid"
	# //// Neoffice - rebrand (1d6dea095, 2026-01-03 "feat: Rebrand app from Raven to Synk"): the OAuth redirect scheme must match the bundle id the
	# //// app is published under (io.synk.app). Upstream's raven.thecommit.company: belongs to their
	# //// own App Store build. Mirrored in apps/mobile/components/features/auth/AddSite.tsx.
	# //// Upstream v3 also registers its Capacitor app's NATIVE_REDIRECT_URI here (2026-09-25,
	# //// #2266): not ours, so it is left out; get_client_id hands out the configured client.
	oauth_client.redirect_uris = SYNK_REDIRECT_URI
	oauth_client.default_redirect_uri = "io.synk.app:"
	oauth_client.grant_type = "Authorization Code"
	oauth_client.response_type = "Code"
	oauth_client.allowed_roles = []
	oauth_client.append("allowed_roles", {"role": "Raven User"})
	make_public(oauth_client)
	oauth_client.save()
	raven_settings.oauth_client = oauth_client.name
	raven_settings.save()
	return {"message": "OAuth Client created successfully"}
