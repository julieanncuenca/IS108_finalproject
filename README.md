# IS 108 – Business Intelligence Predictive Modeling App
### Customer Churn Prediction | KNN · SVM · ANN

---

## 📥 Dataset

**Telco Customer Churn Dataset**

> Direct CSV Download (no login required):
> ```
> https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv
> ```

**Target column:** `Churn`  
**Rows:** ~7,043 customers | **Columns:** 21 features  
Save the file as `Telco-Customer-Churn.csv` and upload it in the app.

> ✅ The app also accepts **any other CSV** for classification tasks — just upload, pick your target column, and train.

---

## 🏗️ Project Structure

```
IS108-BI-App/
├── README.md
├── backend/
│   ├── app.py               # Flask REST API
│   └── requirements.txt     # Python dependencies
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── main.js
        ├── App.vue            # Root + tab layout
        ├── stores/
        │   └── appStore.js    # Pinia global state
        └── components/
            ├── DatasetTab.vue
            ├── PreprocessingTab.vue
            ├── ModelTrainingTab.vue
            ├── EvaluationTab.vue
            └── PredictionTab.vue
```

---

## ⚙️ Setup & Installation

### Prerequisites
| Tool | Minimum Version |
|------|----------------|
| Python | 3.8+ |
| Node.js | 18+ |
| npm | 8+ |

---

### 1 — Backend (Flask)

```bash
# Navigate to backend folder
cd IS108-BI-App/backend

# (Recommended) Create a virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
```

✅ Backend runs at **http://localhost:5000**

---

### 2 — Frontend (Vue 3 + Vite)

```bash
# Open a NEW terminal tab/window
cd IS108-BI-App/frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

✅ Frontend runs at **http://localhost:5173**

---

## 🚀 How to Use

| Step | Tab | Action |
|------|-----|--------|
| 1 | **Dataset** | Upload the CSV — view table & dataset info |
| 2 | **Preprocessing** | Select target column, configure options, run preprocessing |
| 3 | **Model Training** | Tune hyperparameters, click Train All Models |
| 4 | **Evaluation** | View accuracy/F1/confusion matrix + verdict per model |
| 5 | **Prediction** | Fill input form → get live prediction from all 3 models |

> 💡 **State is preserved** when switching tabs. Data only resets when you upload a new file or remove the current one.

---

## 📊 Algorithms

| Model | Library | Key Hyperparameter |
|-------|---------|-------------------|
| **KNN** | scikit-learn `KNeighborsClassifier` | k (neighbors) |
| **SVM** | scikit-learn `SVC` | kernel (rbf/linear/poly) |
| **ANN** | scikit-learn `MLPClassifier` | hidden layer sizes |

---

## 🧪 Evaluation Metrics

- **Accuracy** – overall correct predictions
- **Precision** – exactness (weighted avg)
- **Recall** – completeness (weighted avg)
- **F1-Score** – harmonic mean of precision & recall
- **Confusion Matrix** – visual breakdown of predictions

---

## 👥 Team Members
_(Fill in your names here)_
1. _______________
2. _______________
3. _______________
