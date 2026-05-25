<template>
  <div class="p-8">

    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-2xl font-bold mb-1" style="color:#f1f5f9;">⚙️ Preprocessing</h1>
      <p class="text-sm" style="color:#64748b;">Configure how your data will be cleaned and split for training.</p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">

      <!-- ── Config panel ─────────────────────────────────── -->
      <div class="lg:col-span-1 space-y-5">

        <!-- Target column -->
        <div class="card p-5">
          <h3 class="text-xs font-semibold uppercase tracking-wider mb-4" style="color:#64748b;">
            🎯 Target Column
          </h3>
          <label>Column to predict</label>
          <select v-model="store.preprocessConfig.targetColumn" class="input-field mt-1">
            <option value="">— select —</option>
            <option v-for="col in store.allColumns" :key="col" :value="col">{{ col }}</option>
          </select>
          <p v-if="store.preprocessConfig.targetColumn" class="text-xs mt-2" style="color:#64748b;">
            Unique values will be detected as classes
          </p>
        </div>

        <!-- Feature columns -->
        <div class="card p-5">
          <h3 class="text-xs font-semibold uppercase tracking-wider mb-4" style="color:#64748b;">
            🔢 Feature Columns
          </h3>
          <p class="text-xs mb-3" style="color:#64748b;">Leave all unchecked to use all columns (except target).</p>
          <div class="space-y-1 max-h-48 overflow-y-auto pr-1">
            <label v-for="col in availableFeatureCols" :key="col"
                   class="flex items-center gap-2 cursor-pointer py-1"
                   style="color:#94a3b8; margin-bottom:0;">
              <input type="checkbox"
                     :value="col"
                     v-model="store.preprocessConfig.featureColumns"
                     class="rounded"
                     style="accent-color:#0d9488; width:14px; height:14px;" />
              <span class="text-sm font-mono truncate">{{ col }}</span>
            </label>
          </div>
          <p v-if="store.preprocessConfig.featureColumns.length" class="text-xs mt-2" style="color:#2dd4bf;">
            {{ store.preprocessConfig.featureColumns.length }} column(s) selected
          </p>
          <p v-else class="text-xs mt-2" style="color:#64748b;">
            Using all {{ availableFeatureCols.length }} available columns
          </p>
        </div>

        <!-- Missing + split -->
        <div class="card p-5 space-y-4">
          <h3 class="text-xs font-semibold uppercase tracking-wider mb-2" style="color:#64748b;">
            🛠️ Options
          </h3>

          <div>
            <label>Handle missing values</label>
            <select v-model="store.preprocessConfig.handleMissing" class="input-field mt-1">
              <option value="drop">Drop rows with null values</option>
              <option value="mean">Fill numeric → mean, text → mode</option>
              <option value="mode">Fill all → mode</option>
            </select>
          </div>

          <div>
            <label>Test set size — {{ Math.round(store.preprocessConfig.testSize * 100) }}%</label>
            <input type="range" min="0.1" max="0.4" step="0.05"
                   v-model.number="store.preprocessConfig.testSize"
                   class="w-full mt-1" style="accent-color:#0d9488;" />
            <div class="flex justify-between text-xs mt-1" style="color:#475569;">
              <span>Train: {{ Math.round((1 - store.preprocessConfig.testSize) * 100) }}%</span>
              <span>Test: {{ Math.round(store.preprocessConfig.testSize * 100) }}%</span>
            </div>
          </div>
        </div>

        <!-- Run button -->
        <button @click="runPreprocess"
                :disabled="!canPreprocess || store.isPreprocessing"
                class="btn-primary w-full flex items-center justify-center gap-2">
          <span v-if="store.isPreprocessing">⏳ Processing…</span>
          <span v-else>▶ Run Preprocessing</span>
        </button>

        <!-- Error -->
        <div v-if="store.preprocessError"
             class="px-4 py-3 rounded-lg text-sm"
             style="background:#4c0519; border:1px solid #dc2626; color:#f87171;">
          <strong>Error:</strong> {{ store.preprocessError }}
        </div>
      </div>

      <!-- ── Results panel ─────────────────────────────────── -->
      <div class="lg:col-span-2">
        <div v-if="!store.preprocessResult" class="card p-10 text-center h-full flex items-center justify-center">
          <div>
            <div class="text-4xl mb-3">⚙️</div>
            <p style="color:#475569;">Configure options and run preprocessing to see results.</p>
          </div>
        </div>

        <div v-else class="space-y-5 fade-in">

          <!-- Split summary -->
          <div class="card p-5">
            <h3 class="text-sm font-semibold mb-4 flex items-center gap-2" style="color:#94a3b8;">
              ✅ Preprocessing Complete
            </h3>
            <div class="grid grid-cols-2 md:grid-cols-4 gap-3 mb-5">
              <div v-for="s in resultStats" :key="s.label" class="card-inner p-3 text-center">
                <div class="text-xl font-bold font-mono" style="color:#2dd4bf;">{{ s.value }}</div>
                <div class="text-xs mt-1" style="color:#64748b;">{{ s.label }}</div>
              </div>
            </div>

            <!-- Train / test bar -->
            <div class="mb-4">
              <div class="flex justify-between text-xs mb-1" style="color:#64748b;">
                <span>Training set ({{ store.preprocessResult.train_size }} rows)</span>
                <span>Test set ({{ store.preprocessResult.test_size }} rows)</span>
              </div>
              <div class="flex rounded-full overflow-hidden h-3">
                <div :style="{ width: trainPct + '%', background: '#0d9488' }" class="transition-all"></div>
                <div :style="{ width: (100 - trainPct) + '%', background: '#162c5c' }" class="transition-all"></div>
              </div>
            </div>
          </div>

          <!-- Target classes -->
          <div class="card p-5">
            <h3 class="text-xs font-semibold uppercase tracking-wider mb-3" style="color:#64748b;">
              🏷️ Target Classes ({{ store.preprocessResult.target_classes?.length }})
            </h3>
            <div class="flex flex-wrap gap-2">
              <span v-for="cls in store.preprocessResult.target_classes" :key="cls"
                    class="px-3 py-1 rounded-full text-sm font-mono"
                    style="background:#064e3b; color:#34d399; border:1px solid #059669;">
                {{ cls }}
              </span>
            </div>
          </div>

          <!-- Feature details -->
          <div class="card p-5">
            <h3 class="text-xs font-semibold uppercase tracking-wider mb-3" style="color:#64748b;">
              📐 Feature Summary ({{ store.preprocessResult.features?.length }} features)
            </h3>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-2 max-h-64 overflow-y-auto pr-1">
              <div v-for="(info, col) in store.preprocessResult.feature_info" :key="col"
                   class="card-inner px-3 py-2 flex items-center justify-between">
                <span class="text-sm font-mono truncate" style="color:#e2e8f0; max-width:140px;">{{ col }}</span>
                <div class="flex items-center gap-2">
                  <span class="text-xs px-2 py-0.5 rounded font-mono"
                        :style="info.type === 'numeric'
                          ? 'background:#1e3a5f;color:#60a5fa;'
                          : 'background:#2d1b4e;color:#c084fc;'">
                    {{ info.type === 'numeric' ? 'num' : 'cat' }}
                  </span>
                  <span v-if="info.type === 'numeric'" class="text-xs" style="color:#475569;">
                    {{ info.min.toFixed(1) }}–{{ info.max.toFixed(1) }}
                  </span>
                  <span v-else class="text-xs" style="color:#475569;">
                    {{ info.values?.length }} vals
                  </span>
                </div>
              </div>
            </div>

            <div v-if="store.preprocessResult.categorical_encoded?.length" class="mt-3 text-xs flex items-center gap-2" style="color:#64748b;">
              <span>🔢</span>
              <span>Encoded: {{ store.preprocessResult.categorical_encoded.join(', ') }}</span>
            </div>
            <div v-if="store.preprocessResult.rows_dropped > 0" class="mt-2 text-xs flex items-center gap-2" style="color:#fbbf24;">
              <span>⚠️</span>
              <span>{{ store.preprocessResult.rows_dropped }} rows removed (missing values)</span>
            </div>
          </div>

        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useAppStore } from '../stores/appStore'

const store = useAppStore()

const availableFeatureCols = computed(() =>
  store.allColumns.filter(c => c !== store.preprocessConfig.targetColumn)
)

const canPreprocess = computed(() =>
  !!store.preprocessConfig.targetColumn
)

const trainPct = computed(() => {
  const r = store.preprocessResult
  if (!r) return 80
  const total = r.train_size + r.test_size
  return total ? Math.round((r.train_size / total) * 100) : 80
})

const resultStats = computed(() => {
  const r = store.preprocessResult
  if (!r) return []
  return [
    { label: 'Train rows',      value: r.train_size },
    { label: 'Test rows',       value: r.test_size },
    { label: 'Features',        value: r.features?.length ?? 0 },
    { label: 'Target classes',  value: r.target_classes?.length ?? 0 },
  ]
})

async function runPreprocess() {
  if (!canPreprocess.value) return
  try {
    await store.runPreprocess()
  } catch {}
}
</script>
