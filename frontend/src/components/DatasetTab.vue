<template>
  <div class="p-8">

    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-2xl font-bold mb-1" style="color:#f1f5f9;">📂 Dataset</h1>
      <p class="text-sm" style="color:#64748b;">Upload a CSV file to get started. Any classification dataset works.</p>
    </div>

    <!-- Upload zone -->
    <div v-if="!store.datasetInfo"
         @dragover.prevent="dragging = true"
         @dragleave="dragging = false"
         @drop.prevent="onDrop"
         class="card p-10 text-center cursor-pointer transition-all mb-6"
         :style="dragging ? 'border-color:#0d9488;box-shadow:0 0 0 3px rgba(13,148,136,.15)' : ''"
         @click="$refs.fileInput.click()">
      <div class="text-5xl mb-4">📤</div>
      <p class="text-lg font-semibold mb-1" style="color:#e2e8f0;">Drop your CSV here</p>
      <p class="text-sm mb-4" style="color:#64748b;">or click to browse</p>
      <span class="text-xs px-3 py-1 rounded-full font-mono"
            style="background:#102045; border:1px solid #162c5c; color:#94a3b8;">.csv files only</span>
      <input ref="fileInput" type="file" accept=".csv" class="hidden" @change="onFileChange" />
    </div>

    <!-- Error -->
    <div v-if="store.uploadError" class="mb-4 px-4 py-3 rounded-lg text-sm flex items-start gap-2"
         style="background:#4c0519; border:1px solid #dc2626; color:#f87171;">
      <span>❌</span>
      <div>
        <strong>Upload failed:</strong> {{ store.uploadError }}
      </div>
    </div>

    <!-- Dataset loaded state -->
    <div v-if="store.datasetInfo">

      <!-- Toolbar -->
      <div class="flex items-center justify-between mb-6">
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 rounded-lg flex items-center justify-center"
               style="background:#064e3b;">
            <span class="text-sm">✅</span>
          </div>
          <div>
            <p class="font-semibold" style="color:#e2e8f0;">{{ store.fileName }}</p>
            <p class="text-xs" style="color:#64748b;">Loaded successfully</p>
          </div>
        </div>
        <button @click="replaceFile" class="btn-secondary text-sm flex items-center gap-2">
          <span>🔄</span> Replace File
        </button>
        <input ref="fileInput" type="file" accept=".csv" class="hidden" @change="onFileChange" />
      </div>

      <!-- Stat cards -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div v-for="stat in stats" :key="stat.label" class="card p-4">
          <div class="text-2xl font-bold font-mono mb-1" style="color:#2dd4bf;">{{ stat.value }}</div>
          <div class="text-xs" style="color:#64748b;">{{ stat.label }}</div>
        </div>
      </div>

      <!-- Columns info -->
      <div class="card p-5 mb-6">
        <h3 class="text-sm font-semibold mb-4 flex items-center gap-2" style="color:#94a3b8;">
          <span>📋</span> Column Information
        </h3>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
          <div v-for="col in store.datasetInfo.columns" :key="col"
               class="card-inner px-3 py-2 flex items-center justify-between">
            <span class="text-sm font-mono truncate" style="color:#e2e8f0; max-width:140px;">{{ col }}</span>
            <div class="flex items-center gap-2">
              <span class="text-xs px-2 py-0.5 rounded font-mono"
                    :style="dtypeStyle(store.datasetInfo.dtypes[col])">
                {{ shortDtype(store.datasetInfo.dtypes[col]) }}
              </span>
              <span v-if="store.datasetInfo.missing[col] > 0"
                    class="text-xs px-1.5 py-0.5 rounded"
                    style="background:#451a03; color:#fbbf24; font-size:10px;">
                {{ store.datasetInfo.missing[col] }} null
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Data preview table -->
      <div class="card p-5">
        <h3 class="text-sm font-semibold mb-4 flex items-center gap-2" style="color:#94a3b8;">
          <span>👁️</span> Preview (first 10 rows)
        </h3>
        <div class="overflow-x-auto">
          <table class="w-full text-xs" style="border-collapse:separate; border-spacing:0;">
            <thead>
              <tr>
                <th v-for="col in store.datasetInfo.columns" :key="col"
                    class="text-left px-3 py-2 font-mono font-semibold whitespace-nowrap"
                    style="color:#2dd4bf; background:#0b1530; border-bottom:1px solid #162c5c; position:sticky; top:0;">
                  {{ col }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, i) in store.datasetInfo.sample" :key="i"
                  :style="i % 2 === 0 ? 'background:#102045' : 'background:#0b1530'">
                <td v-for="col in store.datasetInfo.columns" :key="col"
                    class="px-3 py-2 whitespace-nowrap"
                    style="color:#cbd5e1; border-bottom:1px solid #0f2044;">
                  {{ row[col] ?? '—' }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

    </div><!-- /datasetInfo -->

  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAppStore } from '../stores/appStore'

const store   = useAppStore()
const dragging = ref(false)
const fileInput = ref(null)

const stats = computed(() => {
  if (!store.datasetInfo) return []
  const missing = Object.values(store.datasetInfo.missing).reduce((a, b) => a + b, 0)
  const numCols = Object.values(store.datasetInfo.dtypes).filter(d => d.includes('int') || d.includes('float')).length
  return [
    { label: 'Total Rows',    value: store.datasetInfo.rows.toLocaleString() },
    { label: 'Total Columns', value: store.datasetInfo.cols },
    { label: 'Missing Values', value: missing },
    { label: 'Numeric Columns', value: numCols },
  ]
})

function dtypeStyle(dtype) {
  if (!dtype) return 'background:#162c5c;color:#94a3b8;'
  if (dtype.includes('int') || dtype.includes('float'))
    return 'background:#1e3a5f;color:#60a5fa;'
  if (dtype.includes('object'))
    return 'background:#2d1b4e;color:#c084fc;'
  return 'background:#162c5c;color:#94a3b8;'
}

function shortDtype(dtype) {
  if (!dtype) return '?'
  if (dtype.includes('int64') || dtype.includes('int32')) return 'int'
  if (dtype.includes('float')) return 'float'
  if (dtype.includes('object')) return 'str'
  if (dtype.includes('bool')) return 'bool'
  return dtype.slice(0, 6)
}

async function handleFile(file) {
  if (!file || !file.name.endsWith('.csv')) {
    alert('Please select a valid .csv file.')
    return
  }
  try {
    await store.uploadFile(file)
  } catch {}
}

function onDrop(e) {
  dragging.value = false
  handleFile(e.dataTransfer.files[0])
}

function onFileChange(e) {
  handleFile(e.target.files[0])
  e.target.value = ''
}

function replaceFile() {
  fileInput.value?.click()
}
</script>
