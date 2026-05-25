<template>
  <div class="p-8">

    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-2xl font-bold mb-1" style="color:#f1f5f9;">🔮 Prediction</h1>
      <p class="text-sm" style="color:#64748b;">Enter values and get a live prediction from all three trained models.</p>
    </div>

    <div v-if="!store.hasTrained"
         class="card p-10 text-center">
      <div class="text-4xl mb-3">🔮</div>
      <p style="color:#475569;">Train your models first to enable predictions.</p>
    </div>

    <div v-else class="grid grid-cols-1 lg:grid-cols-2 gap-8">

      <!-- ── Input form ──────────────────────────────────────── -->
      <div class="card p-6">
        <div class="flex items-center justify-between mb-5">
          <h2 class="text-sm font-semibold uppercase tracking-wider" style="color:#64748b;">
            📝 Input Values
          </h2>
          <button @click="resetForm" class="btn-secondary text-xs py-1 px-3">Reset</button>
        </div>

        <div class="space-y-3 max-h-[60vh] overflow-y-auto pr-2">
          <div v-for="(info, col) in store.featureInfo" :key="col">
            <label class="mb-1" style="color:#94a3b8; font-size:12px;">
              {{ col }}
              <span class="ml-1 font-mono text-xs px-1 rounded"
                    :style="info.type === 'numeric'
                      ? 'background:#1e3a5f;color:#60a5fa;'
                      : 'background:#2d1b4e;color:#c084fc;'">
                {{ info.type === 'numeric' ? 'num' : 'cat' }}
              </span>
              <span v-if="info.type === 'numeric'" class="ml-1 text-xs" style="color:#334155;">
                {{ info.min.toFixed(0) }}–{{ info.max.toFixed(0) }}
              </span>
            </label>

            <!-- Numeric input -->
            <input v-if="info.type === 'numeric'"
                   type="number"
                   v-model.number="store.predInput[col]"
                   :min="info.min"
                   :max="info.max"
                   :step="info.max - info.min > 100 ? 1 : 0.01"
                   class="input-field" />

            <!-- Categorical dropdown -->
            <select v-else
                    v-model="store.predInput[col]"
                    class="input-field">
              <option v-for="val in info.values" :key="val" :value="val">{{ val }}</option>
            </select>
          </div>
        </div>

        <button @click="predict"
                :disabled="store.isPredicting"
                class="btn-primary w-full mt-5 flex items-center justify-center gap-2">
          <span v-if="store.isPredicting" class="flex items-center gap-2">
            <span class="inline-block w-4 h-4 rounded-full border-2 border-white border-t-transparent animate-spin"></span>
            Predicting…
          </span>
          <span v-else>🔮 Predict Now</span>
        </button>

        <div v-if="store.predError"
             class="mt-3 px-4 py-3 rounded-lg text-sm"
             style="background:#4c0519; border:1px solid #dc2626; color:#f87171;">
          <strong>Error:</strong> {{ store.predError }}
        </div>
      </div>

      <!-- ── Prediction results ────────────────────────────── -->
      <div>
        <div v-if="!store.predResult"
             class="card p-10 text-center h-full flex items-center justify-center">
          <div>
            <div class="text-5xl mb-3">🎯</div>
            <p style="color:#475569;">Fill in the form and click Predict Now.</p>
          </div>
        </div>

        <div v-else class="space-y-4 fade-in">

          <!-- Agreement indicator -->
          <div class="card p-4">
            <p class="text-xs font-semibold uppercase tracking-wider mb-2" style="color:#64748b;">
              🤝 Model Agreement
            </p>
            <div v-if="agreementInfo">
              <p class="text-sm font-semibold mb-1"
                 :style="{ color: agreementInfo.agree ? '#34d399' : '#fbbf24' }">
                {{ agreementInfo.agree
                    ? `✅ All models agree: "${agreementInfo.prediction}"`
                    : '⚠️ Models disagree — review individual predictions' }}
              </p>
              <p class="text-xs" style="color:#475569;">{{ agreementInfo.detail }}</p>
            </div>
          </div>

          <!-- Per-model prediction -->
          <div v-for="model in modelDefs" :key="model.key" class="card p-5">
            <div v-if="store.predResult[model.label]?.error"
                 class="flex items-center gap-2 text-sm" style="color:#f87171;">
              <span>❌</span>
              <span>{{ store.predResult[model.label].error }}</span>
            </div>

            <div v-else class="flex items-center gap-4">
              <!-- Model badge -->
              <div class="w-12 h-12 rounded-xl flex items-center justify-center text-sm font-bold font-mono flex-shrink-0"
                   :style="model.style">{{ model.abbr }}</div>

              <!-- Prediction -->
              <div class="flex-1">
                <p class="text-xs font-semibold uppercase tracking-wider mb-1" style="color:#64748b;">
                  {{ model.name }}
                </p>
                <p class="text-2xl font-bold font-mono" :style="{ color: model.color }">
                  {{ store.predResult[model.label]?.prediction ?? '—' }}
                </p>
              </div>

              <!-- Confidence -->
              <div v-if="store.predResult[model.label]?.confidence !== null && store.predResult[model.label]?.confidence !== undefined"
                   class="text-right flex-shrink-0">
                <p class="text-xs font-semibold uppercase tracking-wider mb-1" style="color:#64748b;">Confidence</p>
                <div class="flex items-center gap-2">
                  <div class="w-20">
                    <div class="metric-bar">
                      <div class="metric-fill"
                           :style="{
                             width: (store.predResult[model.label].confidence * 100) + '%',
                             background: confidenceColor(store.predResult[model.label].confidence)
                           }"></div>
                    </div>
                  </div>
                  <span class="text-sm font-bold font-mono"
                        :style="{ color: confidenceColor(store.predResult[model.label].confidence) }">
                    {{ (store.predResult[model.label].confidence * 100).toFixed(0) }}%
                  </span>
                </div>
                <p class="text-xs mt-1" :style="{ color: confidenceColor(store.predResult[model.label].confidence) }">
                  {{ confidenceLabel(store.predResult[model.label].confidence) }}
                </p>
              </div>
            </div>
          </div>

          <!-- Recommendation -->
          <div class="card p-5" style="background:#0b1a3a; border-color:#1e3a8a;">
            <p class="text-xs font-semibold uppercase tracking-wider mb-2" style="color:#64748b;">
              💡 Recommendation
            </p>
            <p class="text-sm leading-relaxed" style="color:#94a3b8;">
              {{ recommendation }}
            </p>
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
  { key: 'knn', label: 'KNN', name: 'K-Nearest Neighbor',       abbr: 'K',  color: '#3b82f6', style: 'background:#1e3a5f;color:#60a5fa;' },
  { key: 'svm', label: 'SVM', name: 'Support Vector Machine',   abbr: 'SV', color: '#a855f7', style: 'background:#2d1b4e;color:#c084fc;' },
  { key: 'ann', label: 'ANN', name: 'Artificial Neural Network', abbr: 'NN', color: '#10b981', style: 'background:#064e3b;color:#34d399;' },
]

const agreementInfo = computed(() => {
  const r = store.predResult
  if (!r) return null
  const preds = modelDefs
    .map(m => r[m.label]?.prediction)
    .filter(p => p !== undefined && p !== null)
  if (!preds.length) return null
  const unique = [...new Set(preds)]
  if (unique.length === 1) {
    return {
      agree: true,
      prediction: unique[0],
      detail: `All ${preds.length} models agree on this prediction. High reliability.`,
    }
  }
  const counts = {}
  preds.forEach(p => { counts[p] = (counts[p] || 0) + 1 })
  const majority = Object.entries(counts).sort((a, b) => b[1] - a[1])[0]
  return {
    agree: false,
    prediction: majority[0],
    detail: `Majority (${majority[1]}/${preds.length} models) predict "${majority[0]}". Consider using the best-performing model's result.`,
  }
})

const recommendation = computed(() => {
  const r = store.predResult
  if (!r) return ''
  const bestKey = store.trainingResult?.best_model
  const bestModel = modelDefs.find(m => m.key === bestKey)
  const bestPred = bestModel ? r[bestModel.label]?.prediction : null
  const conf = bestModel ? r[bestModel.label]?.confidence : null
  const confPct = conf !== null ? Math.round(conf * 100) : null

  if (!bestPred) return 'Check model results above.'
  const confStr = confPct ? ` with ${confPct}% confidence` : ''
  const agree = agreementInfo.value?.agree

  if (agree) {
    return `All models unanimously predict "${bestPred}"${confStr}. This is a high-confidence result — the model ensemble strongly supports this classification.`
  }
  return `The best-performing model (${bestModel?.name}) predicts "${bestPred}"${confStr}. Since models disagree, consider reviewing the input values or collecting more training data for borderline cases.`
})

function confidenceColor(c) {
  if (c >= 0.80) return '#34d399'
  if (c >= 0.60) return '#60a5fa'
  if (c >= 0.40) return '#fbbf24'
  return '#f87171'
}

function confidenceLabel(c) {
  if (c >= 0.80) return 'High confidence'
  if (c >= 0.60) return 'Moderate confidence'
  if (c >= 0.40) return 'Low confidence'
  return 'Very uncertain'
}

function resetForm() {
  const fi = store.featureInfo
  const init = {}
  for (const [col, info] of Object.entries(fi)) {
    init[col] = info.type === 'categorical' ? (info.values[0] ?? '') : ''
  }
  store.predInput = init
  store.predResult = null
}

async function predict() {
  try {
    await store.predict()
  } catch {}
}
</script>
