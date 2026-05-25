<template>
  <div class="min-h-screen flex" style="background:#060d1f; color:#e2e8f0;">

    <!-- ── Sidebar ─────────────────────────────────────────── -->
    <aside class="w-64 flex-shrink-0 flex flex-col"
           style="background:#0b1530; border-right:1px solid #162c5c; min-height:100vh;">

      <!-- Logo -->
      <div class="px-6 py-5 border-b" style="border-color:#162c5c;">
        <div class="flex items-center gap-2 mb-1">
          <span class="text-lg font-bold" style="color:#2dd4bf; font-family:IBM Plex Mono;">IS 108</span>
          <span class="text-xs px-2 py-0.5 rounded-full font-mono"
                style="background:#064e3b; color:#34d399;">BI App</span>
        </div>
        <p class="text-xs leading-relaxed" style="color:#475569;">
          Predictive Modeling<br>KNN · SVM · ANN
        </p>
      </div>

      <!-- File pill -->
      <div v-if="store.fileName" class="mx-4 mt-4 px-3 py-2 rounded-lg flex items-center gap-2"
           style="background:#0d9488; background:linear-gradient(135deg,#0d9488,#0891b2);">
        <svg class="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414A1 1 0 0119 9.414V19a2 2 0 01-2 2z"/>
        </svg>
        <span class="text-xs font-medium truncate">{{ store.fileName }}</span>
      </div>

      <!-- Nav tabs -->
      <nav class="flex-1 px-3 py-4 space-y-1">
        <button v-for="tab in tabs" :key="tab.id"
                @click="activeTab = tab.id"
                :disabled="tab.requires && !store[tab.requires]"
                class="w-full text-left flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm tab-btn"
                :class="[
                  activeTab === tab.id
                    ? 'active'
                    : 'text-slate-400 hover:bg-navy-800 hover:text-white',
                  tab.requires && !store[tab.requires]
                    ? 'opacity-40 cursor-not-allowed'
                    : 'cursor-pointer'
                ]">
          <span class="text-base">{{ tab.icon }}</span>
          <div class="flex-1 min-w-0">
            <div class="font-medium">{{ tab.label }}</div>
            <div class="text-xs opacity-60 truncate">{{ tab.hint }}</div>
          </div>
          <!-- Status dot -->
          <span v-if="tab.doneKey && store[tab.doneKey]"
                class="w-2 h-2 rounded-full flex-shrink-0"
                style="background:#34d399;"></span>
          <span v-else-if="tab.id !== 'dataset' && tab.requires && !store[tab.requires]"
                class="w-2 h-2 rounded-full flex-shrink-0"
                style="background:#475569;"></span>
        </button>
      </nav>

      <!-- Footer -->
      <div class="px-4 py-3 border-t text-xs" style="border-color:#162c5c; color:#334155;">
        Caraga State University<br>
        CCIS · SY 2025–2026
      </div>
    </aside>

    <!-- ── Main content ────────────────────────────────────── -->
    <main class="flex-1 overflow-auto" style="background:#060d1f;">

      <!-- All tabs are mounted but only one is visible (v-show preserves state) -->
      <div v-show="activeTab === 'dataset'"      class="fade-in"><DatasetTab /></div>
      <div v-show="activeTab === 'preprocess'"   class="fade-in"><PreprocessingTab /></div>
      <div v-show="activeTab === 'training'"     class="fade-in"><ModelTrainingTab /></div>
      <div v-show="activeTab === 'evaluation'"   class="fade-in"><EvaluationTab /></div>
      <div v-show="activeTab === 'prediction'"   class="fade-in"><PredictionTab /></div>
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAppStore } from './stores/appStore'
import DatasetTab       from './components/DatasetTab.vue'
import PreprocessingTab from './components/PreprocessingTab.vue'
import ModelTrainingTab from './components/ModelTrainingTab.vue'
import EvaluationTab    from './components/EvaluationTab.vue'
import PredictionTab    from './components/PredictionTab.vue'

const store     = useAppStore()
const activeTab = ref('dataset')

const tabs = [
  { id: 'dataset',    icon: '📂', label: 'Dataset',       hint: 'Upload CSV',            doneKey: 'datasetInfo'    },
  { id: 'preprocess', icon: '⚙️',  label: 'Preprocessing', hint: 'Clean & split data',    requires: 'hasDataset',   doneKey: 'hasPreproc' },
  { id: 'training',   icon: '🧠',  label: 'Model Training', hint: 'KNN · SVM · ANN',      requires: 'hasPreproc',   doneKey: 'hasTrained' },
  { id: 'evaluation', icon: '📊',  label: 'Evaluation',    hint: 'Metrics & comparison',  requires: 'hasTrained'    },
  { id: 'prediction', icon: '🔮',  label: 'Prediction',    hint: 'Live predictions',      requires: 'hasTrained'    },
]
</script>
