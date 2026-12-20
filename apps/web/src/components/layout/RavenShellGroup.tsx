//// Neoffice — added file (no upstream equivalent): offers the group « In Raven » (shellGroup.ts) to the desk's answering bar. It draws
//// nothing and subscribes to no list: the group reads the channel, DM and user stores when the person types, so a page at rest
//// does no work. Only what changes the answer is kept fresh here — the address (the scope of the search), and the ways to go.
import { useEffect, useRef } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import _ from '@lib/translate'
import { sessionUser } from '@lib/sessionUser'
import { useCreateDM } from '@hooks/useCreateDM'
import { channelStore } from '@stores/channels/store'
import { usersStore } from '@stores/usersStore'
import { whenShellBar } from './shellBar'
import { ravenGroup, type GroupChannel, type GroupDM, type GroupSnapshot, type GroupUser } from './shellGroup'

export function RavenShellGroup() {
	const { pathname } = useLocation()
	const navigate = useNavigate()
	const { createDM } = useCreateDM()
	// the group is made once; what changes (the address, the ways to go) is read through this box when the person types
	const live = useRef({ pathname, navigate, openDM: createDM })
	live.current = { pathname, navigate, openDM: createDM }

	useEffect(
		() =>
			whenShellBar((bar) =>
				bar.register(
					ravenGroup({
						read: (): GroupSnapshot => ({
							channels: channelStore.getChannels() as GroupChannel[],
							dms: channelStore.getDMChannels() as GroupDM[],
							users: usersStore.getSnapshot() as Map<string, GroupUser>,
							pathname: live.current.pathname,
							me: sessionUser().name,
						}),
						go: (path) => live.current.navigate(path),
						openDM: (userID) => {
							void live.current.openDM(userID)
						},
						label: () => _('In Raven'),
						translate: _,
					}),
				),
			),
		[],
	)

	return null
}
