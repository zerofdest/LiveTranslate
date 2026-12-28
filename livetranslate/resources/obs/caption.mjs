// Shared caption selection and timing. No DOM, Vue, OBS or transport dependencies.
export function lineText(row, line, lines) {
  if (row.original_only) {
    const enabled = lines?.filter(item => item.enabled) || [line]
    const selected = enabled.find(item => item.type === 'original')
      || enabled.find(item => item.type === 'primary_translation') || enabled[0]
    return line === selected ? row.text || '' : ''
  }
  if (line.type === 'original') return row.text || ''
  if (line.type === 'primary_translation') return [row.translations?.[''], row.diagnostics].filter(Boolean).join(' ')
  if (line.type === 'translation' && line.lang) return row.translations?.[line.lang] || ''
  return ''
}

export function captionLines(rows, config) {
  return config.lines.filter(line => line.enabled).map(line => ({
    line, text: rows.map(row => lineText(row, line, config.lines)).filter(Boolean).join(' | '),
  }))
}

export function holdTime(row, config) {
  if (!row) return 0
  const lengths = config.lines.filter(line => line.enabled && line.type !== 'original')
    .map(line => Array.from(lineText(row, line, config.lines)).length)
  const count = Math.max(0, ...lengths)
  if (count < config.translation_length_threshold_1) return config.min_display_ms_short
  if (count < config.translation_length_threshold_2) return config.min_display_ms_medium
  return config.min_display_ms_long
}

export const rgba = (hex, alpha) => /^#[\da-f]{6}$/i.test(hex)
  ? hex + Math.max(0, Math.min(255, Math.round(alpha))).toString(16).padStart(2, '0')
  : 'transparent'

export const emptyCaption = () => ({ rows: [], shownAt: 0, pending: null, latest: -Infinity })

// Incoming rows are complete and ordered, not patches. OBS may receive a batch
// after transport coalescing; the desktop normally receives one row at a time.
// 'key' is the transport's strictly increasing sequence (id or seq).
export function advanceCaption(state, config, now, incoming = [], age = 0, key = 'id') {
  if (!config?.enabled) return emptyCaption()
  const limit = Math.max(1, config.sentences)
  let {rows, shownAt, pending, latest} = state
  rows = rows.slice(-limit)
  const fresh = incoming.filter(row => row[key] > latest)
  const newest = fresh.at(-1)
  if (newest) latest = newest[key]

  if (!rows.length && newest) {
    // A reconnect can hydrate the available window and respect its age.
    rows = fresh.slice(-limit)
    shownAt = now - Math.max(0, age) * 1000
    pending = null
  } else if (rows.length && (pending || newest)) {
    const holdEnabled = [config.min_display_ms_short, config.min_display_ms_medium,
      config.min_display_ms_long].some(ms => ms > 0)
    if (holdTime(rows.at(-1), config) > now - shownAt) {
      if (newest) pending = newest // Only the most recent waiting row survives.
    } else {
      const queued = pending
      const additions = holdEnabled ? [newest || queued] : [...(queued ? [queued] : []), ...fresh]
      rows = [...rows, ...additions].slice(-limit)
      shownAt = queued ? now : now - Math.max(0, age) * 1000
      pending = null
    }
  }
  return {rows, shownAt, pending, latest}
}

export function captionTiming(state, config, now) {
  const elapsed = now - state.shownAt
  const hideAfter = config?.auto_hide_timeout * 1000
  const hidden = Boolean(state.rows.length && hideAfter > 0 && elapsed >= hideAfter)
  const holdDelay = state.pending ? Math.max(0, holdTime(state.rows.at(-1), config) - elapsed) : Infinity
  const hideDelay = state.rows.length && hideAfter > 0 && !hidden ? hideAfter - elapsed : Infinity
  return {hidden, delay: Math.min(holdDelay, hideDelay)}
}

// Both renderers drive this same reducer and use one next-deadline timer.
// Inject the clock and timer functions for deterministic event replay tests.
export function createCaptionTimeline(onChange, {
  key = 'id', now = () => performance.now(), schedule = setTimeout, cancel = clearTimeout,
} = {}) {
  let config, state = emptyCaption(), timer
  function refresh(incoming = [], age = 0) {
    cancel(timer)
    const at = now()
    state = advanceCaption(state, config, at, incoming, age, key)
    const {hidden, delay} = captionTiming(state, config, at)
    onChange(state.rows, hidden)
    if (Number.isFinite(delay)) timer = schedule(() => refresh(), Math.max(1, Math.ceil(delay)))
  }
  return {
    configure(next, rows = [], age = 0) { config = next; refresh(rows, age) },
    receive(rows, age = 0) { refresh(rows, age) },
    clear() { state = emptyCaption(); refresh() },
  }
}
