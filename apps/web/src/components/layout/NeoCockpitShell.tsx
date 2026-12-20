//// Neoffice — added file (no upstream equivalent). The Frappe-embedded shell for /raven.
//// Replaces the v2 `components/layout/frappe/FrappeLayout.tsx`, which upstream deleted with the
//// whole `frontend/` folder at v3.0.0 (ac601a48f:frontend/src/components/layout/frappe/).
import type { ReactNode } from 'react'
import { useSetAtom } from 'jotai'
import { NeoCockpit } from '@neoffice/frappe-sidebar-react'
import { commandMenuOpenAtom } from '@components/features/cmdk/atoms'
import { useFrappeThemeBridge } from './useFrappeThemeBridge'
//// Neoffice - the shell's search field is the desk's answering bar (20.12.2026, « one bar »), with the group « In Raven » that gives it
//// what the palette's field found; Raven's palette stays on its own keys and answers when the bar does not open.
import { openSearchBar } from './shellBar'
import { RavenShellGroup } from './RavenShellGroup'

/**
 * NeoCockpitShell — the Neoffice chrome around the Raven SPA.
 *
 * `/raven` is a page of Neoffice, not a third-party app opened in a tab: it must carry the same
 * rail, the same app switcher and the same theme as the rest of the product. NeoCockpit
 * (bvisible/frappe-sidebar-react) is the shared chrome that provides all three; it reads
 * `window.frappe.boot`, which `raven/www/raven.py` fills with the curated mini-boot from
 * `raven.api.boot.get_navbar_boot()` rather than the full ~150 KB desk bootinfo.
 *
 * `layout="shell"` (the default) renders the gray frame + rail and puts `children` inside a
 * floating rounded panel. Raven's own `PrimarySidebar` lives INSIDE that panel — the two are not
 * duplicates: the cockpit rail navigates between Neoffice apps, Raven's rail navigates within
 * Raven. That is exactly the v2 arrangement, where the cockpit wrapped a panel containing
 * Raven's `WorkspacesSidebar` + channel list.
 *
 * `onSynk` is deliberately NOT passed: that button opens the docked Raven chat from elsewhere in
 * Neoffice, and here we already are Raven. The lib only renders it when the prop is given.
 *
 * `onSearch` IS passed, and it is what lets the two searches become one. The cockpit rail already
 * carries a search field; wiring it to Raven's own command palette means the user has a single
 * place to search from, and Raven's duplicate magnifier comes out of its rail (PrimarySidebar).
 * The lib turns its input read-only and click-through as soon as the prop is there — the same
 * pattern Drive uses for its own overlay.
 */
export function NeoCockpitShell({ children }: { children: ReactNode }) {
	//// Neoffice - the panel must follow the theme of the desk around it, and mirror it onto
	//// <html data-theme>, which is what the injected chrome stylesheets read.
	useFrappeThemeBridge(true)

	//// Neoffice - one search bar for both: the cockpit's field opens Raven's command palette,
	//// the same overlay its own magnifier opened. `searchKbd` shows the shortcut Raven actually
	//// binds for it, so the hint does not promise a key that does something else.
	//// Neoffice - since 20.12.2026 the field opens the desk's answering bar first (with Raven's channels, people and the search of
	//// messages in it: RavenShellGroup); the palette opens when the bar does not. ⌘K is still the palette's.
	const openCommandMenu = useSetAtom(commandMenuOpenAtom)

	return (
		<>
			<RavenShellGroup />
			{/* //// Neoffice - tabApp: the browser tab takes the brand's Synk icon from the theme (#1316). */}
			<NeoCockpit
				env='spa'
				tabApp='raven'
				homeUrl='/app/home'
				onSearch={() => openSearchBar(() => openCommandMenu(true))}
				searchKbd={navigator.platform.toLowerCase().includes('mac') ? '⌘K' : 'Ctrl K'}
			>
				{children}
			</NeoCockpit>
		</>
	)
}

/**
 * True when the SPA is served embedded inside Frappe at /raven.
 *
 * `raven/www/raven.html` sets the flag in the inline boot script, BEFORE the bundle loads, so it
 * is readable at module scope. Bracket notation is mandatory: Frappe's Jinja `safe_render`
 * refuses any dot followed by two underscores anywhere in a template as an anti-SSTI guard and
 * answers HTTP 417 — which is what killed /raven for every visitor on 2026-09-03.
 */
export const FRAPPE_INTEGRATION =
	typeof window !== 'undefined' &&
	(window as unknown as { __FRAPPE_INTEGRATION__?: boolean })['__FRAPPE_INTEGRATION__'] === true
