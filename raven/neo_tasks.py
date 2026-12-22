# //// Neoffice — added file (no upstream equivalent): how a conversation and a message are named on a task between
# //// colleagues (neoffice_theme `tasks`, 22.12.2026). A direct message's channel is called « a@x _ b@x » and a thread
# //// after its first message's id: on a card they say the other person and what was written. Read by the theme's hook
# //// `neo_task_places` (hooks.py), only for the documents the reader may open: Raven's own permissions decide that.
from urllib.parse import quote

import frappe
from frappe import _
from frappe.utils import strip_html

EXCERPT = 80


def channels(names) -> dict:
	"""{name: {title, kind, route}} of Raven Channel."""
	rows = frappe.get_all(
		"Raven Channel",
		filters={"name": ["in", list(names)]},
		fields=[
			"name",
			"channel_name",
			"workspace",
			"is_direct_message",
			"is_self_message",
			"is_thread",
			"dm_user_1",
			"dm_user_2",
		],
	)
	started = messages([row.channel_name for row in rows if row.is_thread])
	return {row.name: _channel(row, started) for row in rows}


def _channel(row, started) -> dict:
	if row.is_thread:
		return started.get(row.channel_name) or {}
	if row.is_direct_message:
		return {
			"title": _the_other(row),
			"kind": _("Conversation"),
			"route": f"/raven/dm-channel/{quote(row.name, safe='')}",
		}
	return {
		"title": f"#{row.channel_name}",
		"kind": _("Conversation"),
		"route": f"/raven/{quote(row.workspace or '', safe='')}/{quote(row.name, safe='')}",
	}


def _the_other(row) -> str:
	"""Whom the reader writes to there; both of them for a reader who is neither."""
	people = [user for user in (row.dm_user_1, row.dm_user_2) if user]
	others = [user for user in people if user != frappe.session.user] or people
	names = [frappe.get_cached_value("User", user, "full_name") or user for user in others]
	return ", ".join(names) or _("Conversation")


def messages(names) -> dict:
	"""{name: {title, kind, route}} of Raven Message. /raven/message/<id> finds the channel, the conversation or the
	thread by itself."""
	if not names:
		return {}
	rows = frappe.get_all(
		"Raven Message",
		filters={"name": ["in", list(names)]},
		fields=["name", "message_type", "text", "content", "file"],
	)
	return {
		row.name: {
			"title": _excerpt(row),
			"kind": _("Message"),
			"route": f"/raven/message/{quote(row.name, safe='')}",
		}
		for row in rows
	}


def _excerpt(row) -> str:
	said = " ".join(strip_html(row.content or row.text or "").split())
	if not said and row.file:
		said = row.file.split("?")[0].rsplit("/", 1)[-1]
	return f"{said[:EXCERPT].rstrip()}…" if len(said) > EXCERPT else said
