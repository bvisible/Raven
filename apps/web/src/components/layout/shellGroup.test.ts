//// Neoffice — added file (no upstream equivalent)
// The group « In Raven » of the desk's answering bar: what the shell's search field found when it opened Raven's own palette
// (the channels and people the person sees, and the two lines that lead to the search of messages) the bar finds too, from the
// same lists, with no read of its own.
import { describe, expect, it } from 'vitest'
import { ravenGroup, scopeOf, type GroupChannel, type GroupDM, type GroupSnapshot, type GroupUser } from './shellGroup'

const t = (text: string, args?: string[]) => (args ?? []).reduce((out, value, at) => out.replace(`{${at}}`, value), text)

const channels: GroupChannel[] = [
    { name: 'Raven-projet-com', channel_name: 'projet-com', workspace: 'Synk', type: 'Public' },
    { name: 'Raven-general', channel_name: 'general', workspace: 'Synk', type: 'Public' },
    { name: 'Raven-old', channel_name: 'projet-old', workspace: 'Synk', type: 'Public', is_archived: 1 },
]
const dms: GroupDM[] = [{ name: 'DM1', peer_user_id: 'ana@example.com' }]
const users = new Map<string, GroupUser>([
    ['ana@example.com', { name: 'ana@example.com', full_name: 'Ana Projet', first_name: 'Ana', enabled: 1 }],
    ['bob@example.com', { name: 'bob@example.com', full_name: 'Bob Projet', first_name: 'Bob', enabled: 1 }],
    ['gone@example.com', { name: 'gone@example.com', full_name: 'Gone Projet', first_name: 'Gone', enabled: 0 }],
    ['me@example.com', { name: 'me@example.com', full_name: 'Moi Projet', first_name: 'Moi', enabled: 1 }],
])

function setup(snapshot: Partial<GroupSnapshot> = {}) {
    const went: string[] = []
    const opened: string[] = []
    const group = ravenGroup({
        read: () => ({ channels, dms, users, pathname: '/Synk/Raven-general', me: 'me@example.com', ...snapshot }),
        go: (path) => went.push(path),
        openDM: (userID) => opened.push(userID),
        label: () => 'In Raven',
        translate: t,
    })
    return { group, went, opened }
}

describe('the group « In Raven »', () => {
    it('is Raven\'s, comes first on its pages and offers no starters', () => {
        const { group } = setup()
        expect(group.id).toBe('raven')
        expect(group.label).toBe('In Raven')
        expect(group.here()).toBe(true)
        expect(group.rest()).toEqual({ starters: [] })
    })

    it('finds the channel and the people the palette found, then the line that leads to the search of messages', async () => {
        const { group, went, opened } = setup({ pathname: '/home' })
        const rows = await group.search('projet-com')
        const titles = rows.map((row) => row.title)
        expect(titles[0]).toBe('projet-com')
        expect(rows[0].sub).toBe('Synk')
        expect(rows[0].doctype).toBe('Raven Channel')
        expect(titles[titles.length - 1]).toBe('Search for projet-com')
        expect(rows.every((row) => row.id)).toBe(true)
        expect(new Set(rows.map((row) => row.id)).size).toBe(rows.length)

        rows[0].run()
        rows[rows.length - 1].run()
        expect(went).toEqual(['/Synk/Raven-projet-com', '/search?q=projet-com'])
        expect(opened).toEqual([])
    })

    it('opens a person through the DM the app already knows or makes (never a path of its own)', async () => {
        const { group, went, opened } = setup({ pathname: '/home' })
        const rows = await group.search('Bob')
        const bob = rows.find((row) => row.title === 'Bob Projet')!
        expect(bob.sub).toBe('bob@example.com')
        expect(bob.doctype).toBe('User')
        bob.run()
        expect(opened).toEqual(['bob@example.com'])
        expect(went).toEqual([])
    })

    it('scopes the first line to the channel on show, and adds the line « anywhere »', async () => {
        const { group, went } = setup({ pathname: '/Synk/Raven-projet-com' })
        const rows = await group.search('budget')
        expect(rows.slice(-2).map((row) => row.title)).toEqual([
            'Search for budget in projet-com',
            'Search for budget anywhere',
        ])
        rows.slice(-2).forEach((row) => row.run())
        expect(went).toEqual(['/search?q=budget&channel=Raven-projet-com', '/search?q=budget'])
    })

    it('scopes it to the DM on show with the peer\'s first name', async () => {
        const { group, went } = setup({ pathname: '/dm-channel/DM1' })
        const rows = await group.search('budget')
        expect(rows.slice(-2).map((row) => row.title)).toEqual([
            'Search for budget in DMs with Ana',
            'Search for budget anywhere',
        ])
        rows.slice(-2).forEach((row) => row.run())
        expect(went).toEqual(['/search?q=budget&channel=DM1', '/search?q=budget'])
    })

    it('scopes it to the list of DMs, and to nothing on a page that shows no channel', async () => {
        const list = setup({ pathname: '/dm-channel' })
        const rows = await list.group.search('budget')
        expect(rows.slice(-2).map((row) => row.title)).toEqual([
            'Search for budget in Direct Messages',
            'Search for budget anywhere',
        ])
        rows.slice(-2).forEach((row) => row.run())
        expect(list.went).toEqual(['/search?q=budget&is_dm=1', '/search?q=budget'])

        const settings = setup({ pathname: '/settings/Synk' })
        expect((await settings.group.search('budget')).map((row) => row.title)).toEqual(['Search for budget'])
        // a segment that names no channel (a thread, a message) is not a scope
        const thread = setup({ pathname: '/Synk/not-a-channel' })
        expect((await thread.group.search('budget')).map((row) => row.title)).toEqual(['Search for budget'])
    })

    it('sends the typed text encoded', async () => {
        const { group, went } = setup({ pathname: '/home' })
        const rows = await group.search('a&b c')
        rows[rows.length - 1].run()
        // the palette's own line writes the query with URLSearchParams (a space is « + »), as the search page reads it
        expect(went).toEqual(['/search?q=a%26b+c'])
    })

    it('says archived channels, never lists a disabled person who has no DM, and writes « (You) » for the person herself', async () => {
        const { group } = setup({ pathname: '/home' })
        const rows = await group.search('projet')
        const byTitle = Object.fromEntries(rows.map((row) => [row.title, row]))
        expect(byTitle['projet-old'].sub).toBe('Synk · Archived')
        expect(byTitle['Gone Projet']).toBeUndefined()
        expect(byTitle['Moi Projet (You)']).toBeDefined()
    })

    it('keeps a disabled person who has a DM, and says so', async () => {
        const { group } = setup({
            pathname: '/home',
            dms: [{ name: 'DM9', peer_user_id: 'gone@example.com' }],
        })
        const rows = await group.search('Gone')
        expect(rows[0].title).toBe('Gone Projet')
        expect(rows[0].sub).toBe('gone@example.com · Disabled')
    })

    it('matches as the palette did (the same scorer: « gnrl » finds « general »)', async () => {
        const { group } = setup({ pathname: '/home' })
        const rows = await group.search('gnrl')
        expect(rows[0].title).toBe('general')
    })

    it('keeps the two lines of the search of messages in the eight rows the door shows, whatever is found', async () => {
        const many: GroupChannel[] = Array.from({ length: 30 }, (_, at) => ({
            name: `c${at}`, channel_name: `projet-${at}`, workspace: 'Synk', type: 'Public',
        }))
        const { group } = setup({ channels: many, pathname: '/Synk/c1' })
        const rows = await group.search('projet')
        expect(rows.length).toBeLessThanOrEqual(8)
        expect(rows.slice(-2).map((row) => row.title)).toEqual([
            'Search for projet in projet-1',
            'Search for projet anywhere',
        ])
    })

    it('asks nothing under two letters, and with no list at all still leads to the search of messages', async () => {
        const { group } = setup({ pathname: '/home' })
        expect(await group.search('p')).toEqual([])
        expect(await group.search('   ')).toEqual([])
        const empty = setup({ channels: [], dms: [], users: new Map(), pathname: '/home' })
        expect((await empty.group.search('budget')).map((row) => row.title)).toEqual(['Search for budget'])
    })
})

describe('the scope of a page', () => {
    it('is read from the address by hand, as the palette does (a channel sits in the second segment)', () => {
        expect(scopeOf('/Synk/Raven-general')).toEqual({ channelID: 'Raven-general', isDMRoute: false })
        expect(scopeOf('/dm-channel/DM1')).toEqual({ channelID: 'DM1', isDMRoute: false })
        expect(scopeOf('/dm-channel')).toEqual({ channelID: '', isDMRoute: true })
        expect(scopeOf('/settings/Synk')).toEqual({ channelID: '', isDMRoute: false })
        expect(scopeOf('/')).toEqual({ channelID: '', isDMRoute: false })
        expect(scopeOf('/Synk/Raven%2Dgeneral')).toEqual({ channelID: 'Raven-general', isDMRoute: false })
    })
})
