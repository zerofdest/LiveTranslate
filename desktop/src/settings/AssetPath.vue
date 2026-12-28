<script setup>
import { computed, inject, onMounted, watch } from 'vue'
import { pick } from '../bridge.js'
import { FolderOpen, Download, FolderSearch } from '@lucide/vue'
import AssetProbe from './AssetProbe.vue'

const props = defineProps({ group: String, label: String })
const { meta, draft, t, status, check, invalidate, chooseDownload, openPath, report } = inject('editor')
const { group } = props
const [obj, pathField, modelField] = {
  crispasr: [draft.crispasr_local, 'crispasr_path'],
  asr: [draft.crispasr_local, 'model_path'],
  llama: [draft.llama_cpp_local, 'llama_path'],
  translation: [draft.llama_cpp_local, 'model_path', 'model'],
}[group]
const directory = computed(() => obj[pathField]?.trim() || meta.folders[group])
const shared = group === 'asr'
const groups = shared ? ['asr', 'vad'] : [group]
const refresh = () => groups.forEach(check)
watch(directory, () => groups.forEach(invalidate), { flush: 'sync' })
if (modelField) watch(() => obj[modelField], refresh)
onMounted(() => groups.forEach(key => { if (!status[key]) check(key) }))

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
  <div class="asset wide" :id="shared ? 'asset-model-path' : 'asset-' + group">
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
      <button v-if="!shared" @click="chooseDownload(group)">
        <Download :size="15"/>{{ t(modelField ? 'local_download' : 'local_download_update') }}
      </button>
    </div>
    <AssetProbe v-if="!shared" :group="group" />
  </div>
</template>

<style scoped>
.asset { display:grid; gap:6px; }
</style>
