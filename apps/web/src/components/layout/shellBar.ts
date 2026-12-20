//// Neoffice — added file (no upstream equivalent): this page's side of nora's door to the desk's answering bar (nora_shell_bar.js).
//// The cockpit's search field opens that bar by itself (it asks nora for it); the group « In Raven » is offered to the door once
//// it is on the page, whoever loaded it.
interface ShellBar {
	register: (provider: unknown) => void
}

type ShellWindow = Window & { nora?: { shell_bar?: ShellBar } }

const READY_EVENT = 'nora-shell-bar-ready'

/** `callback(bar)` runs once the door is on the page (now, or when it says it is ready); returns a function that stops waiting. */
export function whenShellBar(callback: (bar: ShellBar) => void): () => void {
	const w = window as ShellWindow
	if (w.nora?.shell_bar) {
		callback(w.nora.shell_bar)
		return () => undefined
	}
	const onReady = () => {
		const ready = (window as ShellWindow).nora?.shell_bar
		if (ready) callback(ready)
	}
	document.addEventListener(READY_EVENT, onReady, { once: true })
	return () => document.removeEventListener(READY_EVENT, onReady)
}

/**
 * True when this account is offered the desk's answering bar: a desk account (System User). A web account that only holds Raven's
 * role is refused the bar's files by nora, so its search field must keep Raven's palette, or it would do nothing at all.
 */
export function hasShellBar(): boolean {
	const user = (window as Window & { frappe?: { boot?: { user?: { user_type?: string } } } }).frappe?.boot?.user
	return user?.user_type === 'System User'
}
