# //// Neoffice - added file (no upstream equivalent): get_client_id says the site's canonical address, which the app
# //// follows when the site was given a new one (maintenance#3818). Every reading of the site is replaced.

import unittest
from unittest.mock import patch

import frappe

from raven.api import raven_mobile

ADDRESS = "https://atelier-bleu.example.com"


class TestTheAppReadsTheSitesAddress(unittest.TestCase):
	def test_the_client_id_says_the_canonical_address(self):
		with (
			patch.object(frappe, "get_website_settings", return_value="Neoffice"),
			patch.object(frappe, "get_system_settings", return_value="Europe/Zurich"),
			patch.object(frappe.db, "get_single_value", return_value="abc123"),
			patch.object(raven_mobile, "get_favicon", return_value=None),
			patch("frappe.utils.get_url", return_value=ADDRESS),
		):
			answer = raven_mobile.get_client_id()
		self.assertEqual(answer["site_url"], ADDRESS)
		self.assertEqual(answer["client_id"], "abc123")
		self.assertIn("sitename", answer)
