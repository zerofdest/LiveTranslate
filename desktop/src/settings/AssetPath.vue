<script setup>
import { computed, inject, onMounted, watch } from 'vue'
import { pick } from '../bridge.js'
import { FolderOpen, Download, FolderSearch, CircleCheck, CircleAlert, RefreshCw } from 'lucide-vue-next'

const props = defineProps({ group: String, label: String })
const { meta, draft, t, status, check, invalidate, chooseDownload, openPath, report } = inject('editor')
const { group } = props
const [obj, pathField, modelField] = {
  crispasr: [draft.crispasr_local, 'crispasr_path'],
  asr: [draft.crispasr_local, 'model_path', 'asr_model'],
  vad: [draft.crispasr_local, 'vad_model_path', 'vad_model'],
  llama: [draft.llama_cpp_local, 'llama_path'],
  translation: [draft.llama_cpp_local, 'model_path', 'model'],
}[group]
const directory = computed(() => obj[pathField]?.trim() || meta.folders[group])
const result = computed(() => status[group])
const refresh = () => check(group)
watch(directory, () => invalidate(group), { flush: 'sync' })
if (modelField) watch(() => obj[modelField], refresh)
onMounted(() => { if (!result.value) refresh() })

async function browse() {
  try {
    const path = await pick('folder', directory.value)
    if (!path) return
    obj[pathField] = path === meta.folders[group] ? '' : path
    refresh()
  } catch (e) { report(e) }
}
</script>

<template>
  <div class="asset wide" :id="'asset-' + group">
    <label :for="'dir-' + group">{{ label }}</label>
    <div class="path-row">
      <input v-model.trim="obj[pathField]" :id="'dir-' + group" :placeholder="meta.folders[group]"
             :title="directory" spellcheck="false" @change="refresh" @keydown.enter.prevent="$event.target.blur()">
      <button :title="t('subwin_bg_image_select')" :aria-label="t('subwin_bg_image_select')" @click="browse">
        <FolderSearch :size="16"/>
      </button>
      <button :title="t('local_open_folder')" :aria-label="t('local_open_folder')" @click="openPath(directory)">
        <FolderOpen :size="16"/>
      </button>
      <button :disabled="group === 'crispasr'"
              :title="group === 'crispasr' ? t('crispasr_ensemble_required') : undefined"
              @click="chooseDownload(group)">
        <Download :size="15"/>{{ t(modelField ? 'local_download' : 'local_download_update') }}
      </button>
    </div>
    <button class="probe ghost" :class="result?.ready === false ? 'failed' : ''"
            :disabled="result?.pending" @click="refresh">
      <CircleCheck v-if="result?.ready" :size="14" class="valid"/>
      <CircleAlert v-else-if="result?.ready === false" :size="14"/>
      <RefreshCw v-else :size="13" :class="{ spinning: result?.pending }"/>
      {{ result?.message || t('local_check_on_focus_out') }}
    </button>
  </div>
</template>

<style scoped>
.asset { display:grid; gap:6px; }
.probe { background:transparent; border:none; padding:0; height:auto; min-height:17px; line-height:1.45; text-align:left; justify-self:start; white-space:normal; overflow-wrap:anywhere; font-size:12px; color:var(--muted); }
.probe:hover, .valid { color:var(--accent); }
.probe.failed { color:var(--danger); }
.spinning { animation: checking 1s infinite linear; }
@keyframes checking { to { transform: rotate(360deg); } }
</style>
