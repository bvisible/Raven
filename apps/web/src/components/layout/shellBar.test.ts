//// Neoffice — added file (no upstream equivalent)
// Who gets the desk's answering bar from the shell's search field (20.12.2026, « one bar »): a desk account (System User) does;
// a web account that only holds Raven's role does not, nora refuses it the bar's files, so its field keeps Raven's palette.
import { afterEach, describe, expect, it, vi } from 'vitest'
import { hasShellBar } from './shellBar'

// the tests run without a DOM: the page's `window` is a stand-in that carries only the boot
const asUser = (userType: string | undefined) => {
	vi.stubGlobal('window', { frappe: { boot: { user: userType === undefined ? undefined : { user_type: userType } } } })
}

afterEach(() => {
	vi.unstubAllGlobals()
})

describe('who the shell offers the answering bar to', () => {
	it('offers it to a desk account', () => {
		asUser('System User')
		expect(hasShellBar()).toBe(true)
	})

	it('does not offer it to a web account, which keeps the palette', () => {
		asUser('Website User')
		expect(hasShellBar()).toBe(false)
	})

	it('does not offer it when the boot says nothing about the account', () => {
		asUser(undefined)
		expect(hasShellBar()).toBe(false)
		vi.stubGlobal('window', {})
		expect(hasShellBar()).toBe(false)
	})
})
