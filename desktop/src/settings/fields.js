// Keep credentials, prompts and unrelated settings out of all asset probes.
export function probeSettings(settings) {
  const a = settings.crispasr_local, l = settings.llama_cpp_local
  return {
    translation_backend: settings.translation_backend,
    crispasr_local: {
      crispasr_path: a.crispasr_path, asr_model: a.asr_model, model_path: a.model_path,
      vad_model: a.vad_model,
    },
    llama_cpp_local: { llama_path: l.llama_path, model: l.model, model_path: l.model_path },
  }
}

export function targetLanguages(settings, meta) {
  const plamo = settings.translation_backend === 'llama_cpp_local'
    ? meta.plamoModels.includes(settings.llama_cpp_local.model)
    : /plamo/i.test(settings.models[settings.active_model]?.model)
  return plamo ? meta.plamoTargets : meta.targets
}

// ASR and VAD intentionally share a directory, while their asset keys remain independent.
export function assetTarget(settings, group) {
  const a = settings.crispasr_local, l = settings.llama_cpp_local
  return {
    crispasr:[a.crispasr_path], llama:[l.llama_path], asr:[a.model_path,a.asr_model],
    vad:[a.model_path,a.vad_model], translation:[l.model_path,l.model],
  }[group]
}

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

function validateUrl(value, proxy = false) {
  const protocols = proxy ? ['http:', 'https:', 'socks5:', 'socks5h:'] : ['http:', 'https:']
  let parsed
  try { parsed = new URL(value) } catch { /* invalid input */ }
  if (!parsed?.hostname || !protocols.includes(parsed.protocol) || parsed.port === '0' ||
      !/^[a-z0-9]+:\/\/[^/]/i.test(value) || /[\s\\?#]/.test(value) ||
      (proxy ? !['', '/'].includes(parsed.pathname) : parsed.username || parsed.password)) {
    throw Error(proxy ? 'invalid_proxy' : 'invalid_api_base')
  }
}

export function modelRecord(model, mode, proxy, extra) {
  const record = clone(model)
  for (const key of ['name', 'model', 'api_base', 'api_key']) record[key] = (record[key] || '').trim()
  validateUrl(record.api_base)
  if (mode === 'custom') validateUrl(proxy.trim(), true)
  record.proxy = mode === 'custom' ? proxy.trim() : mode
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
