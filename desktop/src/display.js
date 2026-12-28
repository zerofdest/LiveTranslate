// Retain just the visible message window, preserving recognition/translation order.
export function updateRow(rows, event, data, limit=50) {
  if (event === 'message') {
    rows.push({...data, translated:null})
    if (rows.length > limit) rows.splice(0, rows.length - limit)
    return true
  }
  const row = rows.find(item => item.id === data.id)
  if (!row) return false
  if (event === 'translation') Object.assign(row, {translated:data.text, ms:data.ms})
  else if (event === 'diagnostics') row.error = data.text
  return true
}

// Overlay colors use the same conversion as the caption renderers.
export { rgba } from '../../livetranslate/resources/obs/caption.mjs'
