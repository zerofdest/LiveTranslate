<script setup>
import { computed, inject, onMounted, watch } from 'vue'
import { pick, validationMessage } from '../bridge.js'
import { FolderOpen, Download, FolderSearch } from '@lucide/vue'
import UiText from '../UiText.vue'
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
const cuda = computed(() => status[group]?.cuda)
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
    <div v-if="cuda" class="cuda" :class="{missing:!cuda.ready}">
      <span v-for="stem in ['cublas','cublasLt','cudart']" :key="stem">
        {{ stem }} {{ cuda.versions[stem] || '—' }}
      </span>
      <button @click="chooseDownload(group + '_cuda')"><Download :size="15"/>{{ t('cuda_download') }}</button>
      <span v-if="!cuda.ready"><UiText :message="validationMessage(cuda)"/></span>
    </div>
  </div>
</template>

<style scoped>
.asset { display:grid; gap:6px; }
.cuda { display:flex; flex-wrap:wrap; align-items:center; gap:5px 12px; font-size:12px; color:var(--muted); }
.cuda button { margin-left:auto; }
.cuda.missing { color:var(--danger); }
</style>
