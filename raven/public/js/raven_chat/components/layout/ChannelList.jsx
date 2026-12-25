//// Neoffice — added file (no upstream equivalent): part of the desk chat widget that upstream removed in 3.1 (#2311) and we keep, the Synk icon of the cockpit opens it. Goes away with the widget.
import React from 'react'
import useChannelList from '../../hooks/useChannelList'
import useGetUser from '../../hooks/useGetUser'
import Avatar from '../common/Avatar'
import ChannelIcon from '../common/ChannelIcon'
import useUnreadCount from '../../hooks/useUnreadCount'
import { unreadFirst } from '../../utils/unread'

const ChannelList = ({ onSelectChannel }) => {

    const { isLoading, channels, dm_channels } = useChannelList()
    const { channels: counts } = useUnreadCount()

    // What is unread comes first, its name in bold: the header says how many, the list says where, without scrolling
    // (neoffice-maintenance#1609).
    const rows = unreadFirst(channels, dm_channels, counts)

    const item = ({ channel, count }) => {
        const Item = channel.is_direct_message ? DMChannelListItem : ChannelListItem
        return <Item key={channel.name} channel={channel} count={count} onClick={() => onSelectChannel(channel.name)} />
    }

    return (
        <div className="raven-channel-list">
            {isLoading && <SkeletonLoader />}
            {rows.unread.length ? <h4>{__("Unread")}</h4> : null}
            {rows.unread.map(item)}
            <h4 style={rows.unread.length ? { paddingTop: '1rem' } : undefined}>{__("Channels")}</h4>
            {rows.channels.map(item)}
            <h4 style={{ paddingTop: '1rem' }}>{__("Direct Messages")}</h4>
            {rows.dmChannels.map(item)}
        </div>
    )
}

export default ChannelList


const SkeletonLoader = () => {

    return <>{Array.from({ length: 17 }).map((_, i) => <div key={i} className="raven-channel-list-item">
        <span className='skeleton'></span>
    </div>)}
    </>

}

const ChannelListItem = ({ channel, count, onClick }) => {

    return <button className="raven-channel-list-item" data-unread={!!count} onClick={onClick}>
        <div className='channel-label'>
            <span className='raven-channel-icon'>
                <ChannelIcon channelType={channel.channel_type} />
            </span>
            <span className="raven-channel-list-item__name">{channel.channel_name}</span>
        </div>
        <div>
            {count ? <span className="channel-unread-count">{count}</span> : null}
        </div>
    </button>
}

const DMChannelListItem = ({ channel, count, onClick }) => {

    const user = useGetUser(channel.peer_user_id)

    return <button className="raven-channel-list-item" data-unread={!!count} onClick={onClick}>
        <div className='channel-label'>
            <Avatar user={user} />
            <span className="raven-channel-list-item__name">{user?.full_name}</span>
        </div>
        <div>
            {count ? <span className="channel-unread-count">{count}</span> : null}
        </div>
    </button>
}