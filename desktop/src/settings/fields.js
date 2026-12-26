// Draft snapshots are plain values shared with Python. A deep copy also unwraps Vue proxies.
export const clone = value => JSON.parse(JSON.stringify(value))

export function bounded(value, min, max, step = 1) {
  const v = Math.max(min, Math.min(max, value))
  if (Number.isInteger(step) && step > 1) return Math.floor(v / step) * step
  return step === 1 ? Math.round(v) : Number(v.toFixed(3))
}

export function maxInterval(seconds, step) {
  return Math.max(step, Math.floor((seconds * 500 + 1e-8) / step) * step)
}

export function parseExtra(text) {
  if (!text.trim()) return null
  const value = JSON.parse(text)
  if (!value || Array.isArray(value) || typeof value !== 'object') throw Error('JSON object required')
  for (const key of ['messages', 'stream', 'stream_options']) {
    if (Object.hasOwn(value, key)) throw Error(`Reserved field “${key}”`)
  }
  return value
}

export function modelRecord(model, mode, proxy, extra) {
  const record = clone(model)
  for (const key of ['name', 'model', 'api_base', 'api_key']) record[key] = (record[key] || '').trim()
  record.proxy = mode === 'custom' ? proxy.trim() || 'none' : mode
  if (record.thinking_style === 'auto') delete record.thinking_style
  for (const key of ['json_response', 'input_price', 'output_price']) {
    if (!record[key]) delete record[key]
  }
  if (!Object.keys(record.overrides || {}).length) delete record.overrides
  if (extra && Object.keys(extra).length) record.extra_body = extra
  else delete record.extra_body
  return record
}

// Store selected images under the install directory as project-relative paths.
// Native file pickers return absolute paths, potentially on another volume.
export function imagePath(selected, root) {
  if (!root || !selected) return selected
  const filename = selected.replaceAll('\\', '/')
  const prefix = root.replaceAll('\\', '/').replace(/\/+$/, '') + '/'
  return filename.toLowerCase().startsWith(prefix.toLowerCase()) ? filename.slice(prefix.length) : selected
}
