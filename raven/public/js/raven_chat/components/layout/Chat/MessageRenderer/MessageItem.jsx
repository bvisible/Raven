//// Neoffice — added file (no upstream equivalent): part of the desk chat widget that upstream removed in 3.1 (#2311) and we keep, the Synk icon of the cockpit opens it. Goes away with the widget.
import React from 'react'
import useGetUser from '../../../../hooks/useGetUser'
import Avatar from '../../../common/Avatar'
import ImageMessageBlock from './renderers/ImageMessageBlock'
import TiptapRenderer from './renderers/TiptapRenderer'
import FileMessageBlock from './renderers/FileMessageBlock'
const MessageItem = ({ message }) => {

    const { name, owner: userID, creation: timestamp, message_reactions, is_continuation, is_reply, linked_message } = message
    const { user, isActive } = useGetUserDetails(userID)

    const isOwner = frappe.session.user === userID

    return (
        <div style={{ paddingLeft: '4px', paddingRight: '4px  ' }} data-message-id={message.name} className='message-item'>
            <MessageLeftElement message={message} user={user} isActive={isActive} />
            <div>
                <MessageHeader message={message} user={user} />

                {/* Message content goes here */}

                {/* TODO: If it's a reply, then show the linked message */}

                {/* Show message according to type */}
                <MessageContent message={message} user={user} />

                {/** TODO: Show message reactions */}
            </div>
        </div>
    )
}

const useGetUserDetails = (userID) => {

    const user = useGetUser(userID)

    //TODO: Implement useIsUserActive
    // const isActive = useIsUserActive(userID)
    const isActive = false

    return { user, isActive }
}

const MessageLeftElement = ({ message, user, isActive }) => {
    return <div>
        {message.is_continuation ? <div style={{
            width: "1.8rem",
            height: "1.8rem",
        }}></div> :
            <Avatar user={user} isActive={isActive} />
        }
    </div>
}

const MessageHeader = ({ message, user }) => {
    if (message.is_continuation) return null
    return <div className='raven-message-item-header'>
        <span className='raven-message-item-header-name'>{user?.full_name}</span>
        <span className='raven-message-item-header-time'>{moment(message.creation, frappe.defaultDatetimeFormat).format('HH:mm A')}</span>
    </div>
}

const MessageContent = ({ message, user }) => {
    return <div>
        {message.text && message.message_type !== 'Location' && <TiptapRenderer message={{
            ...message,
            message_type: 'Text'
        }} />}
        {message.message_type === 'Image' && <ImageMessageBlock message={message} user={user} />}
        {message.message_type === 'File' && <FileMessageBlock message={message} user={user} />}
        {/* A voice note (Raven 3.3) has no text: without its player the message would read as empty. Its width is its own:
            this block is only as wide as what it holds, so a share of it was 0 px under a message of the same person. */}
        {message.message_type === 'Voice' && <audio src={message.file} controls preload='metadata' style={{ width: '280px', maxWidth: '100%' }} />}
        {message.message_type === 'Location' && <LocationBlock message={message} />}
    </div>
}

/** A shared location (Raven 3.3): its map, that opens the maps app. Its text is only that link's bare address. */
const LocationBlock = ({ message }) => {
    const link = new DOMParser().parseFromString(message.text ?? '', 'text/html').querySelector('a[href^="https://"]')?.href
    const label = __('Open location in maps')
    return <a href={link} target='_blank' rel='noopener noreferrer' style={{ display: 'inline-block', maxWidth: '100%' }}>
        {message.file && <img src={message.file} alt='' loading='lazy' style={{ display: 'block', width: '280px', maxWidth: '100%', borderRadius: '8px', marginBottom: '4px' }} />}
        {label}
    </a>
}

export default MessageItem