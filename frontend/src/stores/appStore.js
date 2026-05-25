import { defineStore } from 'pinia'
import axios from 'axios'

const API = '/api'

export const useAppStore = defineStore('app', {
  state: () => ({
    // ── Dataset ───────────────────────────────────────────────
    fileName:    '',
    datasetInfo: null,   // { rows, cols, columns, dtypes, missing, sample }
    uploadError: '',

    // ── Preprocessing ─────────────────────────────────────────
    preprocessConfig: {
      targetColumn:   '',
      featureColumns: [],   // empty = all
      handleMissing:  'drop',
      testSize:       0.2,
    },
    preprocessResult: null,  // { train_size, test_size, target_classes, feature_info, ... }
    preprocessError:  '',
    isPreprocessing:  false,

    // ── Training ──────────────────────────────────────────────
    trainingConfig: {
      knnK:      5,
      svmKernel: 'rbf',
      annLayers: '100,50',
    },
    trainingResult: null,   // { results: { knn, svm, ann }, best_model, errors }
    trainingError:  '',
    isTraining:     false,

    // ── Prediction ────────────────────────────────────────────
    predInput:       {},    // { colName: value }
    predResult:      null,  // { KNN, SVM, ANN }
    predError:       '',
    isPredicting:    false,
  }),

  getters: {
    hasDataset:   (s) => !!s.datasetInfo,
    hasPreproc:   (s) => !!s.preprocessResult,
    hasTrained:   (s) => !!s.trainingResult,
    allColumns:   (s) => s.datasetInfo?.columns ?? [],
    featureInfo:  (s) => s.preprocessResult?.feature_info ?? {},
    targetClasses:(s) => s.preprocessResult?.target_classes ?? [],
  },

  actions: {
    // ── Upload CSV ───────────────────────────────────────────
    async uploadFile(file) {
      this.uploadError = ''
      const form = new FormData()
      form.append('file', file)
      try {
        const { data } = await axios.post(`${API}/upload`, form)
        if (data.error) throw new Error(data.error)
        this.fileName    = file.name
        this.datasetInfo = data
        // Reset downstream state when new file uploaded
        this.preprocessResult = null
        this.preprocessConfig.targetColumn   = ''
        this.preprocessConfig.featureColumns = []
        this.trainingResult  = null
        this.predResult      = null
        this.predInput       = {}
      } catch (e) {
        this.uploadError = e.response?.data?.error ?? e.message
        throw e
      }
    },

    // ── Remove file ──────────────────────────────────────────
    async removeFile() {
      await axios.post(`${API}/reset`).catch(() => {})
      this.$reset()
    },

    // ── Preprocess ───────────────────────────────────────────
    async runPreprocess() {
      this.preprocessError = ''
      this.isPreprocessing = true
      try {
        const payload = {
          target_column:   this.preprocessConfig.targetColumn,
          feature_columns: this.preprocessConfig.featureColumns,
          handle_missing:  this.preprocessConfig.handleMissing,
          test_size:       this.preprocessConfig.testSize,
        }
        const { data } = await axios.post(`${API}/preprocess`, payload)
        if (data.error) throw new Error(data.error)
        this.preprocessResult = data
        // Reset training when preprocessing changes
        this.trainingResult = null
        this.predResult     = null
        this.predInput      = {}
        // Seed prediction input with empty values
        if (data.feature_info) {
          const init = {}
          for (const [col, info] of Object.entries(data.feature_info)) {
            init[col] = info.type === 'categorical' ? (info.values[0] ?? '') : ''
          }
          this.predInput = init
        }
      } catch (e) {
        this.preprocessError = e.response?.data?.error ?? e.message
        throw e
      } finally {
        this.isPreprocessing = false
      }
    },

    // ── Train Models ─────────────────────────────────────────
    async trainModels() {
      this.trainingError = ''
      this.isTraining    = true
      this.trainingResult = null
      try {
        const layersArr = this.trainingConfig.annLayers
          .split(',')
          .map(s => parseInt(s.trim(), 10))
          .filter(n => !isNaN(n) && n > 0)

        const payload = {
          knn_k:      parseInt(this.trainingConfig.knnK, 10),
          svm_kernel: this.trainingConfig.svmKernel,
          ann_layers: layersArr,
        }
        const { data } = await axios.post(`${API}/train`, payload)
        if (data.error) throw new Error(data.error)
        this.trainingResult = data
      } catch (e) {
        this.trainingError = e.response?.data?.error ?? e.message
        throw e
      } finally {
        this.isTraining = false
      }
    },

    // ── Predict ──────────────────────────────────────────────
    async predict() {
      this.predError   = ''
      this.isPredicting = true
      try {
        const { data } = await axios.post(`${API}/predict`, { input: this.predInput })
        if (data.error) throw new Error(data.error)
        this.predResult = data.predictions
      } catch (e) {
        this.predError = e.response?.data?.error ?? e.message
        throw e
      } finally {
        this.isPredicting = false
      }
    },
  },
})
