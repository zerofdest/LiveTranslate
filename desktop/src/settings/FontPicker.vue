<script setup>
import { computed, inject, ref, useId, watch } from 'vue'
import { ChevronDown } from '@lucide/vue'

defineProps({ label: String })
const family = defineModel(String)
const { fonts, loadingFonts, ensureFonts, t } = inject('editor')
const id = useId()
const input = ref()
const list = ref()
const open = ref(false)
const above = ref(false)
const height = ref(0)
const typed = ref(null)
const active = ref('')

// A saved name may come from another PC. Only filter after an edit, never on open.
const names = computed(() => family.value && !fonts.value.includes(family.value)
  ? [family.value, ...fonts.value] : fonts.value)
const query = computed(() => typed.value?.trim().toLowerCase())
const matches = computed(() => query.value
  ? names.value.filter(name => name.toLowerCase().includes(query.value)) : names.value)
const options = computed(() => matches.value.length || !query.value ? matches.value : [typed.value.trim()])
// On blur accept a full name or a custom entry, but never save a partial search.
const exact = computed(() => query.value && options.value.find(name => name.toLowerCase() === query.value))
const index = computed(() => options.value.indexOf(active.value))
watch([open, index], () => {
  list.value?.children[index.value]?.scrollIntoView({ block:'nearest' })
}, { flush:'post' })

function show() {
  if (open.value) return
  // Retry a failed probe without reloading the settings window.
  ensureFonts()
  const field = input.value
  field.focus()
  const bounds = field.closest('.scroll').getBoundingClientRect()
  const rect = field.getBoundingClientRect()
  const top = rect.top - bounds.top, bottom = bounds.bottom - rect.bottom
  above.value = bottom < 240 && top > bottom
  height.value = Math.min(230, (above.value ? top : bottom) - 8)
  open.value = true
  active.value = family.value
  if (typed.value === null) field.select()
}
function filter(event) {
  typed.value = event.target.value
  show()
  active.value = exact.value || options.value[0]
}
watch(fonts, () => {
  if (open.value && typed.value !== null) active.value = exact.value || options.value[0]
})
function finish(name) {
  if (name && name !== family.value) family.value = name
  open.value = false
  typed.value = null
}
function keydown(event) {
  if (event.isComposing) {
    event.stopPropagation()
    return
  }
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault()
    if (!open.value) return show()
    const next = index.value + (event.key === 'ArrowDown' ? 1 : -1)
    active.value = options.value[Math.max(0, Math.min(next, options.value.length - 1))]
  } else if (open.value && event.key === 'Enter') {
    event.preventDefault()
    finish(active.value)
  } else if (open.value && event.key === 'Escape') {
    event.stopPropagation()
    finish()
  }
}
</script>

<template>
  <div class="font-field">
    <label :for="id">{{ label }}</label>
    <div class="font-picker">
      <input ref="input" :id="id" role="combobox" aria-autocomplete="list" autocomplete="off" spellcheck="false"
             :aria-busy="loadingFonts" :aria-expanded="open" :aria-controls="open ? id + '-list' : null"
             :aria-activedescendant="open && index >= 0 ? id + '-' + index : null"
             :value="typed ?? family" @mousedown.left="!open && $event.preventDefault()" @click="show"
             @input.stop="filter" @keydown="keydown" @blur="finish(exact)">
      <button type="button" tabindex="-1" aria-haspopup="listbox" :aria-label="label" :aria-expanded="open"
              @mousedown.prevent @click="open ? finish() : show()">
        <span v-if="loadingFonts" aria-hidden="true">…</span>
        <ChevronDown v-else :size="15"/>
      </button>
      <ul v-if="open" ref="list" role="listbox" :id="id + '-list'" :aria-label="label"
          :class="{above}" :style="{maxHeight:height + 'px'}" @mousedown.prevent>
        <li v-for="(name, i) in options" :key="name" :id="id + '-' + i" role="option"
            :aria-selected="name === family" :class="{active:i === index}" @click="finish(name)">
          <span class="font-system">{{ name }}</span><small v-if="!matches.length"> · {{ t('preset_custom') }}</small>
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.font-field { display:grid; gap:6px; min-width:0; }
.font-picker { position:relative; min-width:0; }
input { padding-right:34px; text-overflow:ellipsis; }
button { position:absolute; right:1px; top:1px; bottom:1px; padding:0 8px; background:transparent; border:0; }
ul {
  position:absolute; z-index:5; top:calc(100% + 4px); left:0; right:0; margin:0; padding:4px;
  overflow:auto; overscroll-behavior:contain; list-style:none; background:var(--panel);
  border:1px solid var(--border); border-radius:8px; box-shadow:0 6px 20px #0006;
}
ul.above { top:auto; bottom:calc(100% + 4px); }
li { padding:5px 8px; border-radius:4px; overflow-wrap:anywhere; cursor:pointer; }
li[aria-selected=true] { color:var(--accent); }
li.active { background:var(--raised); }
li:hover { background:#2b3748; }
</style>
