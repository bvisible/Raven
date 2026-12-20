//// Neoffice — added file (no upstream equivalent)
// How the shell's search field and Raven's own keys share the work (20.12.2026, « one bar »): the cockpit opens the desk's
// answering bar by itself, from its field and from ⌘G, so the shell passes it no `onSearch` (a callback would hand the field
// back to Raven's palette), and Raven's own global ⌘G, which jumped to the search page, stands down: two things must not
// happen on one key. ⌘K and the palette's own ⌘G (typed text carried to the search page) stay.
import { readFileSync } from 'node:fs'
import path from 'node:path'
import { describe, expect, it } from 'vitest'

const source = (file: string) => readFileSync(path.resolve(__dirname, file), 'utf8')

describe('the shell search field and the keys of Raven', () => {
    it('leaves the field to the cockpit, which opens the bar, for an account that has the bar', () => {
        const shell = source('./NeoCockpitShell.tsx')
        expect(shell).not.toMatch(/onSearch\s*=\s*\{/)
        expect(shell).toContain('<RavenShellGroup />')
    })

    it('hands the field back to the palette for an account that has no bar, never leaving it dead', () => {
        const shell = source('./NeoCockpitShell.tsx')
        expect(shell).toContain('hasShellBar()')
        expect(shell).toMatch(/onSearch:\s*\(\)\s*=>\s*openCommandMenu\(true\)/)
    })

    it('has no global ⌘G that jumps to the search page, beside the cockpit ⌘G that opens the bar', () => {
        const menu = source('../features/cmdk/CommandMenu.tsx')
        expect(menu).not.toContain("navigate('/search')")
        // the palette keeps its ⌘K
        expect(menu).toContain("useHotkeys('mod+k'")
    })

    it('keeps the palette\'s own ⌘G (typed text goes to the search page) from also opening the bar', () => {
        const menu = source('../features/cmdk/CommandMenu.tsx')
        // the cockpit's ⌘G listens on the document in the bubbling phase: the palette's one stops the event first (capture phase)
        expect(menu).toContain("document.addEventListener('keydown', onKey, true)")
        expect(menu).toContain('stopImmediatePropagation()')
        expect(menu).not.toContain("useHotkeys('mod+g'")
    })
})
