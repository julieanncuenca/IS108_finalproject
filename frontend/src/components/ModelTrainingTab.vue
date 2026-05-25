<template>
  <div class="p-8">

    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-2xl font-bold mb-1" style="color:#f1f5f9;">🧠 Model Training</h1>
      <p class="text-sm" style="color:#64748b;">Configure hyperparameters and train all three models at once.</p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">

      <!-- ── Hyperparameter cards ──────────────────────────── -->
      <div class="space-y-5">

        <!-- KNN config -->
        <div class="card p-5">
          <div class="flex items-center gap-3 mb-4">
            <div class="w-9 h-9 rounded-lg flex items-center justify-center font-bold text-sm"
                 style="background:#1e3a5f; color:#60a5fa; font-family:IBM Plex Mono;">K</div>
            <div>
              <p class="font-semibold" style="color:#e2e8f0;">K-Nearest Neighbor</p>
              <p class="text-xs" style="color:#64748b;">Classifies by majority vote of k neighbors</p>
            </div>
          </div>
          <label>Number of neighbors (k)</label>
          <div class="flex items-center gap-3 mt-1">
            <input type="range" min="1" max="21" step="2"
                   v-model.number="store.trainingConfig.knnK"
                   class="flex-1" style="accent-color:#3b82f6;" />
            <span class="font-mono font-bold text-lg w-8 text-right" style="color:#60a5fa;">
              {{ store.trainingConfig.knnK }}
            </span>
          </div>
          <p class="text-xs mt-2" style="color:#475569;">
            💡 Odd values reduce ties. Try k=5 for a baseline.
          </p>
        </div>

        <!-- SVM config -->
        <div class="card p-5">
          <div class="flex items-center gap-3 mb-4">
            <div class="w-9 h-9 rounded-lg flex items-center justify-center font-bold text-sm"
                 style="background:#2d1b4e; color:#c084fc; font-family:IBM Plex Mono;">SV</div>
            <div>
              <p class="font-semibold" style="color:#e2e8f0;">Support Vector Machine</p>
              <p class="text-xs" style="color:#64748b;">Finds optimal hyperplane separating classes</p>
            </div>
          </div>
          <label>Kernel function</label>
          <select v-model="store.trainingConfig.svmKernel" class="input-field mt-1">
            <option value="rbf">RBF (Radial Basis) — recommended</option>
            <option value="linear">Linear — fast, interpretable</option>
            <option value="poly">Polynomial — complex boundaries</option>
            <option value="sigmoid">Sigmoid — like neural net</option>
          </select>
          <p class="text-xs mt-2" style="color:#475569;">
            💡 RBF works well for most business datasets.
          </p>
        </div>

        <!-- ANN config -->
        <div class="card p-5">
          <div class="flex items-center gap-3 mb-4">
            <div class="w-9 h-9 rounded-lg flex items-center justify-center font-bold text-sm"
                 style="background:#064e3b; color:#34d399; font-family:IBM Plex Mono;">NN</div>
            <div>
              <p class="font-semibold" style="color:#e2e8f0;">Artificial Neural Network</p>
              <p class="text-xs" style="color:#64748b;">Multi-layer perceptron (sklearn MLPClassifier)</p>
            </div>
          </div>
          <label>Hidden layers (comma-separated neuron counts)</label>
          <input type="text" v-model="store.trainingConfig.annLayers"
                 placeholder="e.g. 100,50" class="input-field mt-1" />
          <p class="text-xs mt-2" style="color:#475569;">
            💡 "100,50" = 2 hidden layers with 100 and 50 neurons.
          </p>
          <div v-if="annLayerPreview.length" class="mt-3 flex items-center gap-1">
            <div class="w-4 h-6 rounded flex items-center justify-center text-xs"
                 style="background:#102045; border:1px solid #162c5c; color:#475569;">in</div>
            <span style="color:#162c5c;">→</span>
            <div v-for="(n, i) in annLayerPreview" :key="i"
                 class="px-2 h-6 rounded flex items-center text-xs font-mono"
                 style="background:#064e3b; color:#34d399; border:1px solid #059669;">
              {{ n }}
            </div>
            <span style="color:#162c5c;">→</span>
            <div class="w-8 h-6 rounded flex items-center justify-center text-xs"
                 style="background:#102045; border:1px solid #162c5c; color:#475569;">out</div>
          </div>
        </div>

        <!-- Train button -->
        <button @click="train"
                :disabled="store.isTraining"
                class="btn-primary w-full flex items-center justify-center gap-2">
          <span v-if="store.isTraining" class="flex items-center gap-2">
            <span class="inline-block w-4 h-4 rounded-full border-2 border-white border-t-transparent animate-spin"></span>
            Training all models…
          </span>
          <span v-else>🚀 Train All Models</span>
        </button>

        <!-- Error -->
        <div v-if="store.trainingError"
             class="px-4 py-3 rounded-lg text-sm"
             style="background:#4c0519; border:1px solid #dc2626; color:#f87171;">
          <strong>Error:</strong> {{ store.trainingError }}
        </div>
      </div>

      <!-- ── Training results ────────────────────────────────── -->
      <div class="lg:col-span-2">

        <!-- Idle -->
        <div v-if="!store.trainingResult && !store.isTraining"
             class="card p-10 text-center h-full flex items-center justify-center">
          <div>
            <div class="text-5xl mb-3">🧠</div>
            <p class="mb-2" style="color:#475569;">Click "Train All Models" to start training.</p>
            <p class="text-sm" style="color:#334155;">All 3 models will train using your preprocessed data.</p>
          </div>
        </div>

        <!-- Training in progress -->
        <div v-else-if="store.isTraining" class="space-y-4 fade-in">
          <div v-for="m in modelDefs" :key="m.key" class="card p-5">
            <div class="flex items-center gap-3 mb-3">
              <div class="w-8 h-8 rounded-lg flex items-center justify-center text-sm font-bold"
                   :style="m.style">{{ m.abbr }}</div>
              <span class="font-semibold" style="color:#e2e8f0;">{{ m.name }}</span>
              <span class="ml-auto text-xs font-mono" style="color:#475569;">Training…</span>
            </div>
            <div class="h-2 rounded-full overflow-hidden" style="background:#162c5c;">
              <div class="h-full rounded-full animate-pulse" :style="{ background: m.color, width: '60%' }"></div>
            </div>
          </div>
        </div>

        <!-- Results -->
        <div v-else-if="store.trainingResult" class="space-y-4 fade-in">

          <!-- Best model banner -->
          <div class="card p-4 flex items-center gap-4"
               style="background:linear-gradient(135deg,#064e3b,#065f46); border-color:#059669;">
            <div class="text-3xl">🏆</div>
            <div>
              <p class="text-xs font-semibold uppercase tracking-wider mb-0.5" style="color:#6ee7b7;">Best Performing Model</p>
              <p class="text-xl font-bold font-mono" style="color:#34d399;">
                {{ modelLabel(store.trainingResult.best_model) }}
              </p>
            </div>
            <div class="ml-auto text-right">
              <p class="text-2xl font-bold font-mono" style="color:#34d399;">
                {{ (getResult(store.trainingResult.best_model)?.accuracy * 100).toFixed(1) }}%
              </p>
              <p class="text-xs" style="color:#6ee7b7;">Accuracy</p>
            </div>
          </div>

          <!-- Per-model cards -->
          <div v-for="m in modelDefs" :key="m.key">

            <!-- Training error for this model -->
            <div v-if="store.trainingResult.errors?.[m.key]"
                 class="card p-4 flex items-start gap-3"
                 style="border-color:#dc2626;">
              <span>❌</span>
              <div>
                <p class="font-semibold text-sm mb-1" style="color:#f87171;">{{ m.name }} — Training Failed</p>
                <p class="text-xs" style="color:#f87171;">{{ store.trainingResult.errors[m.key] }}</p>
                <p class="text-xs mt-1" style="color:#64748b;">
                  Reason: This can happen with insufficient data, class imbalance, or invalid hyperparameters.
                  Try adjusting the settings above and re-train.
                </p>
              </div>
            </div>

            <!-- Success card -->
            <div v-else-if="getResult(m.key)" class="card p-5">
              <div class="flex items-center gap-3 mb-4">
                <div class="w-9 h-9 rounded-lg flex items-center justify-center text-sm font-bold font-mono"
                     :style="m.style">{{ m.abbr }}</div>
                <div class="flex-1">
                  <div class="flex items-center gap-2">
                    <p class="font-semibold" style="color:#e2e8f0;">{{ m.name }}</p>
                    <span v-if="store.trainingResult.best_model === m.key"
                          class="text-xs px-2 py-0.5 rounded-full"
                          style="background:#064e3b; color:#34d399;">Best</span>
                  </div>
                </div>
                <!-- Verdict badge -->
                <span class="px-3 py-1 rounded-full text-xs font-semibold"
                      :class="verdictClass(getResult(m.key).accuracy)">
                  {{ verdictLabel(getResult(m.key).accuracy) }}
                </span>
              </div>

              <!-- Metric bars -->
              <div class="space-y-2">
                <div v-for="metric in ['accuracy','precision','recall','f1']" :key="metric">
                  <div class="flex justify-between text-xs mb-1">
                    <span class="capitalize" style="color:#64748b;">{{ metric }}</span>
                    <span class="font-mono font-semibold" :style="{ color: m.color }">
                      {{ (getResult(m.key)[metric] * 100).toFixed(1) }}%
                    </span>
                  </div>
                  <div class="metric-bar">
                    <div class="metric-fill"
                         :style="{ width: (getResult(m.key)[metric] * 100) + '%', background: m.color }">
                    </div>
                  </div>
                </div>
              </div>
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

const modelDefs = [
  { key: 'knn', name: 'K-Nearest Neighbor', abbr: 'K',  color: '#3b82f6', style: 'background:#1e3a5f;color:#60a5fa;' },
  { key: 'svm', name: 'Support Vector Machine', abbr: 'SV', color: '#a855f7', style: 'background:#2d1b4e;color:#c084fc;' },
  { key: 'ann', name: 'Artificial Neural Network', abbr: 'NN', color: '#10b981', style: 'background:#064e3b;color:#34d399;' },
]

const annLayerPreview = computed(() => {
  return store.trainingConfig.annLayers
    .split(',')
    .map(s => parseInt(s.trim(), 10))
    .filter(n => !isNaN(n) && n > 0)
    .slice(0, 6)
})

function getResult(key) {
  return store.trainingResult?.results?.[key]
}

function modelLabel(key) {
  const m = modelDefs.find(m => m.key === key)
  return m?.name ?? key
}

function verdictLabel(acc) {
  if (acc >= 0.90) return '🏆 Excellent'
  if (acc >= 0.80) return '✅ Good'
  if (acc >= 0.70) return '⚠️ Fair'
  return '❌ Needs Work'
}

function verdictClass(acc) {
  if (acc >= 0.90) return 'badge-excellent'
  if (acc >= 0.80) return 'badge-good'
  if (acc >= 0.70) return 'badge-fair'
  return 'badge-poor'
}

async function train() {
  try {
    await store.trainModels()
  } catch {}
}
</script>
