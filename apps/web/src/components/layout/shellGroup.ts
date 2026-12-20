//// Neoffice — added file (no upstream equivalent): the group « In Raven » of the desk's own answering bar, which nora's door
//// (nora_shell_bar.js) brings to this page. The shell's search field opens that bar; this group gives it what the field found when
//// it opened Raven's palette — the channels and the people the person sees, and the lines that lead to the search of messages —
//// from the same lists the palette reads, so the field loses nothing and asks the server for nothing. The page hands it the lists
//// (a snapshot read at each search) and the ways to go; no component, no hook, no read of its own.
import { defaultFilter } from 'cmdk'

const MIN_QUERY_LENGTH = 2
// The door shows eight rows at most: the lines to the search of messages (two, one when nothing is scoped) are never cut.
const ROWS_SHOWN = 8

export interface GroupChannel {
    name: string
    channel_name: string
    workspace: string
    type?: string
    is_archived?: number | boolean
}
export interface GroupDM {
    name: string
    peer_user_id: string
}
export interface GroupUser {
    name: string
    full_name?: string
    first_name?: string
    enabled?: number
}
export interface GroupSnapshot {
    channels: GroupChannel[]
    dms: GroupDM[]
    users: Map<string, GroupUser>
    pathname: string
    me?: string
}

export interface BarRow {
    id: string
    kind: 'record' | 'command'
    title: string
    sub?: string
    doctype?: string
    run: () => void
}

export interface RavenGroupDeps {
    read: () => GroupSnapshot
    go: (path: string) => void
    /** Opens the DM with a person: the one the app already holds, or a new one (`useCreateDM`). */
    openDM: (userID: string) => void
    /** The group's name, written as a literal `_('…')` where it is passed, so the extractor of the catalogue sees it. */
    label: () => string
    translate: (text: string, args?: string[]) => string
}

const decode = (segment: string) => {
    try {
        return decodeURIComponent(segment)
    } catch {
        return segment
    }
}

// The scope of a page is read from its address by hand, as the palette does: a channel sits in the second segment of every route that
// shows one (/:workspace/:id, /dm-channel/:id); a segment that names no channel (a thread, a message) resolves to nothing below.
export function scopeOf(pathname: string): { channelID: string; isDMRoute: boolean } {
    const segments = pathname.split('/').filter(Boolean).map(decode)
    return {
        channelID: segments[0] === 'settings' ? '' : (segments[1] ?? ''),
        isDMRoute: segments[0] === 'dm-channel' && !segments[1],
    }
}

export function ravenGroup(deps: RavenGroupDeps) {
    const { translate: t } = deps

    function searchLines(text: string, snapshot: GroupSnapshot): BarRow[] {
        const { channelID, isDMRoute } = scopeOf(snapshot.pathname)
        // Only a channel the lists hold is a scope, never a raw segment of the address.
        const channel = snapshot.channels.find((c) => c.name === channelID)
        const dm = snapshot.dms.find((d) => d.name === channelID)
        const peer = dm ? snapshot.users.get(dm.peer_user_id) : undefined

        const params = new URLSearchParams()
        params.set('q', text)
        if (channel || dm) params.set('channel', channelID)
        else if (isDMRoute) params.set('is_dm', '1')

        const title = channel
            ? t('Search for {0} in {1}', [text, channel.channel_name])
            : peer
              ? t('Search for {0} in DMs with {1}', [text, peer.first_name || peer.name])
              : isDMRoute
                ? t('Search for {0} in {1}', [text, t('Direct Messages')])
                : t('Search for {0}', [text])
        const lines: BarRow[] = [
            { id: 'search', kind: 'command', title, run: () => deps.go(`/search?${params.toString()}`) },
        ]
        if (channel || peer || isDMRoute) {
            lines.push({
                id: 'search-anywhere',
                kind: 'command',
                title: t('Search for {0} anywhere', [text]),
                run: () => deps.go(`/search?q=${encodeURIComponent(text)}`),
            })
        }
        return lines
    }

    function records(text: string, snapshot: GroupSnapshot, shown: number): BarRow[] {
        const found: { row: BarRow; score: number }[] = []
        for (const channel of snapshot.channels) {
            const score = defaultFilter(channel.channel_name, text)
            if (score <= 0) continue
            found.push({
                score,
                row: {
                    id: `channel:${channel.name}`,
                    kind: 'record',
                    title: channel.channel_name,
                    sub: [channel.workspace, channel.is_archived ? t('Archived') : ''].filter(Boolean).join(' · '),
                    doctype: 'Raven Channel',
                    run: () => deps.go(`/${channel.workspace}/${channel.name}`),
                },
            })
        }
        const dmPeers = new Set(snapshot.dms.map((dm) => dm.peer_user_id))
        for (const user of snapshot.users.values()) {
            // A disabled person with no DM is a dead end (nobody can start one): the palette never listed her.
            if (user.enabled === 0 && !dmPeers.has(user.name)) continue
            const name = user.full_name || user.name
            const score = defaultFilter(`${user.full_name ?? ''} ${user.name}`, text)
            if (score <= 0) continue
            found.push({
                score,
                row: {
                    id: `user:${user.name}`,
                    kind: 'record',
                    title: user.name === snapshot.me ? t('{0} (You)', [name]) : name,
                    sub: [user.name, user.enabled === 0 ? t('Disabled') : ''].filter(Boolean).join(' · '),
                    doctype: 'User',
                    run: () => deps.openDM(user.name),
                },
            })
        }
        // channels and people compete on score, as in the palette; a tie keeps the channels first
        return found
            .map((entry, at) => ({ ...entry, at }))
            .sort((a, b) => b.score - a.score || a.at - b.at)
            .slice(0, shown)
            .map((entry) => entry.row)
    }

    return {
        id: 'raven',
        get label() {
            return deps.label()
        },
        here: () => true,
        rest: () => ({ starters: [] as { id: string; label: string; prompt: string }[] }),
        async search(input: string): Promise<BarRow[]> {
            const text = String(input ?? '').trim()
            if (text.length < MIN_QUERY_LENGTH) return []
            const snapshot = deps.read()
            const lines = searchLines(text, snapshot)
            return [...records(text, snapshot, ROWS_SHOWN - lines.length), ...lines]
        },
    }
}
