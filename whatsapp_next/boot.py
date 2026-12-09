# Module role: `boot_session` hook — adds `frappe.boot.whatsapp_next` for the Desk client. It only
# carries what a page must know before its first call: whether Home sends this user to the
# Onboarding Wizard (spec #1, enabled in phase 10), and which plan features its screens may offer.
# Never raises: a broken Settings row must not break Desk boot.

from __future__ import annotations

import frappe


def boot_session(bootinfo) -> None:
	"""`bootinfo.whatsapp_next = {"setup_redirect": bool, "can_setup": bool, "features": {...},
	"region": "YE", "party_types": [...]}` — `region` is the country every phone field opens on: the
	user's own, from their network, else the site's (`phone.default_region`); `party_types` the
	DocTypes a contact may be linked to that this site has (none without ERPNext); `has_company`
	whether it has ERPNext's Company to choose a contact's company from."""
	redirect, can, features, region, parties, has_company = False, False, {}, None, [], False
	try:
		from whatsapp_next.services import onboarding, plan_features

		redirect = onboarding.should_redirect_to_wizard()
		can = onboarding.can_setup()
		features = plan_features.for_boot()
		from whatsapp_next.services import visitor_country
		from whatsapp_next.services.phone import default_region

		# the country the user is in, from their network (owner, 2026-11-19): the field starts on it
		# instead of showing the site's country and switching when phone.get_countries answers
		region = visitor_country.visitor_country() or default_region()
		from whatsapp_next.services.permissions import party_types

		parties = party_types()
		has_company = bool(frappe.db.exists("DocType", "Company"))
	except Exception:
		frappe.log_error(title="whatsapp_next boot_session")
	bootinfo.whatsapp_next = frappe._dict(
		setup_redirect=redirect,
		can_setup=can,
		features=features,
		region=region,
		party_types=parties,
		has_company=has_company,
	)
