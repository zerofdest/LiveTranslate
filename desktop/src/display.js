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

export function transcript(rows, mode) {
  const out=[]
  for (const r of rows) {
    if (mode === 'original') out.push('['+r.time+'] '+r.text)
    else if (mode === 'translation') {
      if (r.translated) out.push('['+r.time+'] '+r.translated)
    } else {
      out.push('['+r.time+'] '+r.text)
      if (r.translated) out.push('  -> '+r.translated)
      out.push('')
    }
  }
  return out.join('\n').trimEnd()+'\n'
}

export function lineText(r, line) {
  if (line.type === 'original') return r.text || ''
  if (line.type === 'primary_translation') return r.translations?.[''] || ''
  return line.lang ? r.translations?.[line.lang] || '' : ''
}

export function holdTime(row, cfg) {
  if (!row) return 0
  const lengths = cfg.lines.filter(x=>x.enabled && x.type!=='original').map(x=>Array.from(lineText(row,x)).length)
  const count = Math.max(0,...lengths)
  if (count < cfg.translation_length_threshold_1) return cfg.min_display_ms_short
  if (count < cfg.translation_length_threshold_2) return cfg.min_display_ms_medium
  return cfg.min_display_ms_long
}

export const rgba = (hex,alpha) => /^#[\da-f]{6}$/i.test(hex)
    ? hex+Math.max(0,Math.min(255,Math.round(alpha))).toString(16).padStart(2,'0')
    : 'transparent'
