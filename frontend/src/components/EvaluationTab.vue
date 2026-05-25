<template>
  <div class="p-8">

    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-2xl font-bold mb-1" style="color:#f1f5f9;">📊 Evaluation</h1>
      <p class="text-sm" style="color:#64748b;">Performance metrics, confusion matrices, and model verdicts.</p>
    </div>

    <div v-if="!store.trainingResult"
         class="card p-10 text-center">
      <div class="text-4xl mb-3">📊</div>
      <p style="color:#475569;">Train your models first to see evaluation results.</p>
    </div>

    <div v-else class="space-y-8 fade-in">

      <!-- ── Comparison bar chart ─────────────────────────── -->
      <div class="card p-6">
        <h2 class="text-sm font-semibold uppercase tracking-wider mb-6" style="color:#64748b;">
          📈 Model Comparison
        </h2>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr>
                <th class="text-left text-xs uppercase tracking-wider pb-3 pr-4"
                    style="color:#475569; font-weight:500; width:140px;">Model</th>
                <th v-for="m in metrics" :key="m.key"
                    class="text-center text-xs uppercase tracking-wider pb-3 px-2"
                    style="color:#475569; font-weight:500; width:120px;">{{ m.label }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="model in modelDefs" :key="model.key"
                  v-if="getResult(model.key)">
                <td class="pr-4 pb-4">
                  <div class="flex items-center gap-2">
                    <div class="w-8 h-8 rounded-lg flex items-center justify-center text-xs font-bold font-mono"
                         :style="model.style">{{ model.abbr }}</div>
                    <span class="text-sm font-semibold" style="color:#e2e8f0;">{{ model.abbr }}</span>
                    <span v-if="store.trainingResult.best_model === model.key"
                          class="text-xs px-1.5 py-0.5 rounded"
                          style="background:#064e3b; color:#34d399;">★</span>
                  </div>
                </td>
                <td v-for="m in metrics" :key="m.key" class="pb-4 px-2">
                  <div class="text-center">
                    <div class="text-sm font-mono font-bold mb-1"
                         :style="{ color: model.color }">
                      {{ (getResult(model.key)[m.key] * 100).toFixed(1) }}%
                    </div>
                    <div class="metric-bar mx-auto" style="max-width:80px;">
                      <div class="metric-fill"
                           :style="{ width: (getResult(model.key)[m.key] * 100) + '%', background: model.color }">
                      </div>
                    </div>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- ── Per-model detailed evaluation ──────────────────── -->
      <div v-for="model in modelDefs" :key="model.key">
        <div v-if="getResult(model.key)" class="card p-6">

          <!-- Model header -->
          <div class="flex items-start justify-between mb-6">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 rounded-xl flex items-center justify-center text-sm font-bold font-mono"
                   :style="model.style">{{ model.abbr }}</div>
              <div>
                <p class="font-bold text-lg" style="color:#f1f5f9;">{{ model.name }}</p>
                <p class="text-xs" style="color:#64748b;">{{ model.description }}</p>
              </div>
            </div>
            <div class="flex items-center gap-3">
              <span class="px-4 py-1.5 rounded-full text-sm font-bold"
                    :class="verdictClass(getResult(model.key).accuracy)">
                {{ verdictLabel(getResult(model.key).accuracy) }}
              </span>
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">

            <!-- Metrics -->
            <div>
              <h3 class="text-xs font-semibold uppercase tracking-wider mb-4" style="color:#64748b;">
                Performance Metrics
              </h3>
              <div class="space-y-4">
                <div v-for="m in metrics" :key="m.key">
                  <div class="flex justify-between items-center mb-1">
                    <div>
                      <span class="text-sm font-medium" style="color:#e2e8f0;">{{ m.label }}</span>
                      <span class="text-xs ml-2" style="color:#475569;">{{ m.desc }}</span>
                    </div>
                    <span class="text-base font-bold font-mono" :style="{ color: model.color }">
                      {{ (getResult(model.key)[m.key] * 100).toFixed(2) }}%
                    </span>
                  </div>
                  <div class="metric-bar">
                    <div class="metric-fill"
                         :style="{ width: (getResult(model.key)[m.key] * 100) + '%', background: model.color }">
                    </div>
                  </div>
                </div>
              </div>

              <!-- Verdict reason box -->
              <div class="mt-4 p-4 rounded-lg" style="background:#060d1f; border:1px solid #162c5c;">
                <p class="text-xs font-semibold uppercase tracking-wider mb-2" style="color:#64748b;">
                  📋 Verdict Reasoning
                </p>
                <p class="text-sm leading-relaxed" style="color:#94a3b8;">
                  {{ verdictReason(model.key, getResult(model.key)) }}
                </p>
              </div>
            </div>

            <!-- Confusion Matrix -->
            <div>
              <h3 class="text-xs font-semibold uppercase tracking-wider mb-4" style="color:#64748b;">
                Confusion Matrix
              </h3>
              <ConfusionMatrix
                :matrix="getResult(model.key).confusion_matrix"
                :labels="getResult(model.key).cm_labels"
                :color="model.color" />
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

// Inline confusion matrix component
const ConfusionMatrix = {
  name: 'ConfusionMatrix',
  props: { matrix: Array, labels: Array, color: String },
  template: `
    <div>
      <div class="flex gap-1 mb-1" style="padding-left:60px;">
        <div v-for="(l,i) in labels" :key="i"
             class="text-xs text-center font-mono truncate"
             style="width:52px; color:#64748b;">
          {{ l }}
        </div>
      </div>
      <div v-for="(row,ri) in matrix" :key="ri" class="flex items-center gap-1 mb-1">
        <div class="text-xs font-mono text-right pr-2 flex-shrink-0"
             style="width:56px; color:#64748b; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
          {{ labels[ri] }}
        </div>
        <div v-for="(val,ci) in row" :key="ci"
             class="flex items-center justify-center rounded text-xs font-bold font-mono"
             style="width:52px; height:40px;"
             :style="{
               background: ri === ci
                 ? colorWithOpacity(color, Math.min(0.8, val / maxVal + 0.3))
                 : val > 0 ? 'rgba(220,38,38,' + Math.min(0.6, val / maxVal * 0.8) + ')' : 'rgba(22,44,92,0.4)',
               color: ri === ci ? '#fff' : val > 0 ? '#fca5a5' : '#334155',
             }">
          {{ val }}
        </div>
      </div>
      <div class="mt-3 flex items-center gap-4 text-xs" style="color:#475569;">
        <div class="flex items-center gap-1">
          <div class="w-3 h-3 rounded" :style="{ background: color }"></div>
          <span>Correct</span>
        </div>
        <div class="flex items-center gap-1">
          <div class="w-3 h-3 rounded" style="background:rgba(220,38,38,0.5)"></div>
          <span>Wrong</span>
        </div>
      </div>
    </div>
  `,
  setup(props) {
    const maxVal = computed(() => {
      if (!props.matrix) return 1
      return Math.max(...props.matrix.flat(), 1)
    })
    function colorWithOpacity(hex, alpha) {
      if (!hex) return `rgba(13,148,136,${alpha})`
      const r = parseInt(hex.slice(1,3), 16)
      const g = parseInt(hex.slice(3,5), 16)
      const b = parseInt(hex.slice(5,7), 16)
      return `rgba(${r},${g},${b},${alpha})`
    }
    return { maxVal, colorWithOpacity }
  }
}

const modelDefs = [
  { key: 'knn', name: 'K-Nearest Neighbor',      abbr: 'KNN', color: '#3b82f6', style: 'background:#1e3a5f;color:#60a5fa;',
    description: 'Instance-based learning — classifies by majority vote of k nearest training samples' },
  { key: 'svm', name: 'Support Vector Machine',  abbr: 'SVM', color: '#a855f7', style: 'background:#2d1b4e;color:#c084fc;',
    description: 'Finds a maximum-margin hyperplane to separate classes in feature space' },
  { key: 'ann', name: 'Artificial Neural Network', abbr: 'ANN', color: '#10b981', style: 'background:#064e3b;color:#34d399;',
    description: 'Multi-layer perceptron that learns non-linear patterns through backpropagation' },
]

const metrics = [
  { key: 'accuracy',  label: 'Accuracy',  desc: '— overall correct' },
  { key: 'precision', label: 'Precision', desc: '— exactness' },
  { key: 'recall',    label: 'Recall',    desc: '— completeness' },
  { key: 'f1',        label: 'F1-Score',  desc: '— harmonic mean' },
]

function getResult(key) {
  return store.trainingResult?.results?.[key]
}

function verdictLabel(acc) {
  if (acc >= 0.90) return '🏆 Excellent'
  if (acc >= 0.80) return '✅ Good'
  if (acc >= 0.70) return '⚠️ Fair'
  return '❌ Needs Improvement'
}

function verdictClass(acc) {
  if (acc >= 0.90) return 'badge-excellent'
  if (acc >= 0.80) return 'badge-good'
  if (acc >= 0.70) return 'badge-fair'
  return 'badge-poor'
}

function verdictReason(key, r) {
  const acc  = (r.accuracy * 100).toFixed(1)
  const f1   = (r.f1 * 100).toFixed(1)
  const prec = (r.precision * 100).toFixed(1)
  const rec  = (r.recall * 100).toFixed(1)
  const cfg  = store.trainingConfig

  const quality = r.accuracy >= 0.90 ? 'excellent' : r.accuracy >= 0.80 ? 'good' : r.accuracy >= 0.70 ? 'fair' : 'poor'

  const base = `Achieved ${acc}% accuracy with F1=${f1}%, Precision=${prec}%, Recall=${rec}% — a ${quality} result. `

  if (key === 'knn') {
    if (quality === 'poor')
      return base + `The current k=${cfg.knnK} may be too low (overfitting) or too high (underfitting). Try k=7 or k=11. KNN also struggles with high-dimensional data; consider reducing features in Preprocessing.`
    if (quality === 'fair')
      return base + `Decent performance with k=${cfg.knnK}. Experiment with different k values (try odd numbers between 3–15) to improve the decision boundary.`
    return base + `KNN is performing well with k=${cfg.knnK}. The local neighborhood structure in this dataset suits KNN's distance-based approach.`
  }
  if (key === 'svm') {
    const kern = cfg.svmKernel
    if (quality === 'poor')
      return base + `The "${kern}" kernel may not fit this dataset's distribution. Try switching to "rbf" for non-linear data or "linear" for linearly separable data. Ensure feature scaling is applied (handled automatically).`
    if (quality === 'fair')
      return base + `The "${kern}" kernel shows moderate fit. If data has complex patterns, try "rbf" or "poly". SVM performance also improves with more balanced class distributions.`
    return base + `SVM with "${kern}" kernel achieved strong class separation. The maximum-margin hyperplane is well-positioned for this dataset.`
  }
  if (key === 'ann') {
    const layers = cfg.annLayers
    if (quality === 'poor')
      return base + `The network architecture (${layers}) may be too shallow or too deep for this dataset. Try "64,32" for simpler data or "128,64,32" for complex patterns. Also consider running more training epochs by reducing early stopping patience.`
    if (quality === 'fair')
      return base + `The ANN is learning patterns but not converging optimally. Try "128,64" for a wider first layer, or "100,50,25" for a deeper hierarchy. The network may benefit from more training data.`
    return base + `The ANN architecture (${layers}) is learning effective feature representations. The multi-layer structure successfully captures non-linear relationships in the data.`
  }
  return base
}
</script>
