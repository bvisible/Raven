//// Neoffice — added file (no upstream equivalent): where the unread messages are, in the desk chat widget that upstream removed in 3.1 (#2311) and we keep. Goes away with the widget.

const countsById = (counts = []) => new Map(counts.map(({ name, unread_count }) => [name, unread_count ?? 0]));

/**
 * The list as the panel shows it: the conversations with something unread first, whatever their kind, then the others.
 * Each part keeps the order the server gave, so a conversation goes back to its own place once it is read.
 */
export const unreadFirst = (channels = [], dmChannels = [], counts = []) => {
  const byId = countsById(counts);
  const row = (channel) => ({ channel, count: byId.get(channel.name) ?? 0 });
  const rows = { channels: channels.map(row), dmChannels: dmChannels.map(row) };
  const isRead = ({ count }) => !count;
  return {
    unread: [...rows.channels, ...rows.dmChannels].filter(({ count }) => count),
    channels: rows.channels.filter(isRead),
    dmChannels: rows.dmChannels.filter(isRead),
  };
};

/**
 * The conversation « N unread » opens: the first of the list, and not the one already on screen when another waits.
 * The list is read when the panel first opens; before that, the counts alone say which conversation has something.
 */
export const firstUnread = (channels = [], dmChannels = [], counts = [], open = "") => {
  const listed = unreadFirst(channels, dmChannels, counts).unread.map(({ channel }) => channel.name);
  const waiting = listed.length ? listed : counts.filter((c) => c.unread_count).map((c) => c.name);
  return waiting.find((name) => name !== open) ?? waiting[0] ?? "";
};
