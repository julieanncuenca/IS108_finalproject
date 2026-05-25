"""
IS 108 – Business Intelligence Predictive Modeling App
Flask REST API Backend
Implements: KNN, SVM, ANN via scikit-learn
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix
)
import io
import traceback

app = Flask(__name__)
CORS(app)

# ──────────────────────────────────────────────────────────────
# In-memory store (resets only when /api/reset is called or
# a new file is uploaded)
# ──────────────────────────────────────────────────────────────
store = {}


# ──────────────────────────────────────────────────────────────
# Helper: make any numpy/pandas value JSON-safe
# ──────────────────────────────────────────────────────────────
def safe(v):
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    if isinstance(v, np.ndarray):
        return v.tolist()
    return v


# ──────────────────────────────────────────────────────────────
# Helper: compute all metrics for one model
# ──────────────────────────────────────────────────────────────
def evaluate(y_test, y_pred, label):
    cm = confusion_matrix(y_test, y_pred)
    labels = sorted(set(list(y_test) + list(y_pred)))
    return {
        "model":     label,
        "accuracy":  float(accuracy_score(y_test, y_pred)),
        "precision": float(precision_score(y_test, y_pred, average="weighted", zero_division=0)),
        "recall":    float(recall_score(y_test, y_pred, average="weighted", zero_division=0)),
        "f1":        float(f1_score(y_test, y_pred, average="weighted", zero_division=0)),
        "confusion_matrix": cm.tolist(),
        "cm_labels": [str(l) for l in labels],
    }


# ──────────────────────────────────────────────────────────────
# POST /api/upload  — parse & store the CSV
# ──────────────────────────────────────────────────────────────
@app.route("/api/upload", methods=["POST"])
def upload():
    try:
        f = request.files.get("file")
        if not f:
            return jsonify({"error": "No file received."}), 400

        raw = f.read().decode("utf-8", errors="replace")
        df  = pd.read_csv(io.StringIO(raw))

        # Persist raw records
        store.clear()
        store["raw_records"] = df.to_dict(orient="records")
        store["columns"]     = df.columns.tolist()
        store["dtypes"]      = df.dtypes.astype(str).to_dict()

        missing = df.isnull().sum().to_dict()
        missing = {k: int(v) for k, v in missing.items()}

        return jsonify({
            "success":      True,
            "rows":         int(df.shape[0]),
            "cols":         int(df.shape[1]),
            "columns":      df.columns.tolist(),
            "dtypes":       df.dtypes.astype(str).to_dict(),
            "missing":      missing,
            "sample":       df.head(10).fillna("").astype(str).to_dict(orient="records"),
        })

    except Exception as e:
        return jsonify({"error": str(e), "detail": traceback.format_exc()}), 500


# ──────────────────────────────────────────────────────────────
# POST /api/preprocess
# Body: { target_column, feature_columns[], handle_missing,
#         test_size }
# ──────────────────────────────────────────────────────────────
@app.route("/api/preprocess", methods=["POST"])
def preprocess():
    try:
        if "raw_records" not in store:
            return jsonify({"error": "No dataset loaded. Upload a CSV first."}), 400

        body            = request.json or {}
        target_col      = body.get("target_column", "")
        feat_cols       = body.get("feature_columns", [])
        handle_missing  = body.get("handle_missing", "drop")   # drop | mean | mode
        test_size       = float(body.get("test_size", 0.2))

        if not target_col:
            return jsonify({"error": "target_column is required."}), 400

        df = pd.DataFrame(store["raw_records"])

        # Default: all columns except target
        if not feat_cols:
            feat_cols = [c for c in df.columns if c != target_col]

        X = df[feat_cols].copy()
        y = df[target_col].copy()

        # ── missing values ───────────────────────────────────
        original_rows = len(X)
        if handle_missing == "drop":
            mask = X.notna().all(axis=1) & y.notna()
            X, y = X[mask].reset_index(drop=True), y[mask].reset_index(drop=True)
        elif handle_missing == "mean":
            for col in X.select_dtypes(include=[np.number]).columns:
                X[col].fillna(X[col].mean(), inplace=True)
            for col in X.select_dtypes(include=["object"]).columns:
                X[col].fillna(X[col].mode()[0] if not X[col].mode().empty else "Unknown", inplace=True)
            y.fillna(y.mode()[0] if not y.mode().empty else 0, inplace=True)
        elif handle_missing == "mode":
            X.fillna(X.mode().iloc[0], inplace=True)
            y.fillna(y.mode()[0] if not y.mode().empty else 0, inplace=True)

        rows_dropped = original_rows - len(X)

        # ── encode categorical features ───────────────────────
        encoders    = {}
        feature_info = {}
        for col in feat_cols:
            if X[col].dtype == "object" or str(X[col].dtype) in ("category", "bool"):
                le = LabelEncoder()
                X[col] = le.fit_transform(X[col].astype(str))
                classes = le.classes_.tolist()
                encoders[col]     = {"classes": classes, "le": le}
                feature_info[col] = {"type": "categorical", "values": classes}
            else:
                mn = float(X[col].min()) if not X[col].isna().all() else 0.0
                mx = float(X[col].max()) if not X[col].isna().all() else 1.0
                feature_info[col] = {"type": "numeric", "min": mn, "max": mx}

        # ── encode target ─────────────────────────────────────
        target_classes = []
        target_le      = None
        if y.dtype == "object" or str(y.dtype) in ("category", "bool"):
            target_le = LabelEncoder()
            y         = pd.Series(target_le.fit_transform(y.astype(str)))
            target_classes = target_le.classes_.tolist()
        else:
            target_classes = sorted(y.unique().tolist())
            target_classes = [str(c) for c in target_classes]

        # ── scale ──────────────────────────────────────────────
        scaler  = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # ── split ──────────────────────────────────────────────
        X_tr, X_te, y_tr, y_te = train_test_split(
            X_scaled, y.values, test_size=test_size, random_state=42, stratify=y.values
        )

        # ── persist ───────────────────────────────────────────
        store["X_train"]       = X_tr
        store["X_test"]        = X_te
        store["y_train"]       = y_tr
        store["y_test"]        = y_te
        store["scaler"]        = scaler
        store["encoders"]      = encoders
        store["feature_cols"]  = feat_cols
        store["target_col"]    = target_col
        store["target_le"]     = target_le
        store["target_classes"]= target_classes
        store["feature_info"]  = feature_info

        # Remove any previous models
        for k in ["knn_model", "svm_model", "ann_model"]:
            store.pop(k, None)

        return jsonify({
            "success":             True,
            "train_size":          int(len(X_tr)),
            "test_size":           int(len(X_te)),
            "features":            feat_cols,
            "target":              target_col,
            "target_classes":      target_classes,
            "categorical_encoded": [c for c in encoders],
            "rows_dropped":        int(rows_dropped),
            "feature_info":        feature_info,
        })

    except Exception as e:
        return jsonify({"error": str(e), "detail": traceback.format_exc()}), 500


# ──────────────────────────────────────────────────────────────
# POST /api/train
# Body: { knn_k, svm_kernel, ann_layers[] }
# ──────────────────────────────────────────────────────────────
@app.route("/api/train", methods=["POST"])
def train():
    try:
        if "X_train" not in store:
            return jsonify({"error": "Data not preprocessed. Complete the Preprocessing step first."}), 400

        body        = request.json or {}
        knn_k       = int(body.get("knn_k", 5))
        svm_kernel  = body.get("svm_kernel", "rbf")
        ann_layers  = tuple(int(x) for x in body.get("ann_layers", [100, 50]))

        X_tr = store["X_train"]
        X_te = store["X_test"]
        y_tr = store["y_train"]
        y_te = store["y_test"]

        results = {}
        errors  = {}

        # ── KNN ───────────────────────────────────────────────
        try:
            knn = KNeighborsClassifier(n_neighbors=knn_k)
            knn.fit(X_tr, y_tr)
            knn_pred = knn.predict(X_te)
            results["knn"]   = evaluate(y_te, knn_pred, "KNN")
            store["knn_model"] = knn
        except Exception as e:
            errors["knn"] = f"KNN training failed: {str(e)}"

        # ── SVM ───────────────────────────────────────────────
        try:
            svm = SVC(kernel=svm_kernel, probability=True, random_state=42)
            svm.fit(X_tr, y_tr)
            svm_pred = svm.predict(X_te)
            results["svm"]   = evaluate(y_te, svm_pred, "SVM")
            store["svm_model"] = svm
        except Exception as e:
            errors["svm"] = f"SVM training failed: {str(e)}"

        # ── ANN ───────────────────────────────────────────────
        try:
            ann = MLPClassifier(
                hidden_layer_sizes=ann_layers,
                max_iter=500,
                random_state=42,
                early_stopping=True,
                n_iter_no_change=15,
            )
            ann.fit(X_tr, y_tr)
            ann_pred = ann.predict(X_te)
            results["ann"]   = evaluate(y_te, ann_pred, "ANN")
            store["ann_model"] = ann
        except Exception as e:
            errors["ann"] = f"ANN training failed: {str(e)}"

        if not results:
            return jsonify({"error": "All models failed to train.", "errors": errors}), 500

        # Best model by accuracy
        best = max(results, key=lambda k: results[k]["accuracy"])

        return jsonify({
            "success":    True,
            "results":    results,
            "errors":     errors,
            "best_model": best,
        })

    except Exception as e:
        return jsonify({"error": str(e), "detail": traceback.format_exc()}), 500


# ──────────────────────────────────────────────────────────────
# POST /api/predict
# Body: { input: { col: value, ... } }
# ──────────────────────────────────────────────────────────────
@app.route("/api/predict", methods=["POST"])
def predict():
    try:
        if "knn_model" not in store and "svm_model" not in store and "ann_model" not in store:
            return jsonify({"error": "No trained models found. Train the models first."}), 400

        body      = request.json or {}
        raw_input = body.get("input", {})

        feat_cols   = store["feature_cols"]
        encoders    = store["encoders"]
        scaler      = store["scaler"]
        target_le   = store.get("target_le")
        target_classes = store.get("target_classes", [])

        # Build numeric row
        row = []
        for col in feat_cols:
            val = raw_input.get(col, 0)
            if col in encoders:
                classes = encoders[col]["classes"]
                val = classes.index(str(val)) if str(val) in classes else 0
            try:
                row.append(float(val))
            except (ValueError, TypeError):
                row.append(0.0)

        X_in = scaler.transform([row])

        predictions = {}
        for label, key in [("KNN", "knn_model"), ("SVM", "svm_model"), ("ANN", "ann_model")]:
            if key not in store:
                predictions[label] = {"error": f"{label} model not available."}
                continue
            model     = store[key]
            raw_pred  = model.predict(X_in)[0]

            # Decode
            if target_le is not None:
                pred_label = str(target_le.inverse_transform([int(raw_pred)])[0])
            elif target_classes:
                idx = int(raw_pred)
                pred_label = target_classes[idx] if idx < len(target_classes) else str(raw_pred)
            else:
                pred_label = str(raw_pred)

            proba = None
            confidence = None
            if hasattr(model, "predict_proba"):
                proba      = model.predict_proba(X_in)[0]
                confidence = float(max(proba))

            predictions[label] = {
                "prediction": pred_label,
                "confidence": confidence,
            }

        return jsonify({"success": True, "predictions": predictions})

    except Exception as e:
        return jsonify({"error": str(e), "detail": traceback.format_exc()}), 500


# ──────────────────────────────────────────────────────────────
# POST /api/reset  — clear all stored data
# ──────────────────────────────────────────────────────────────
@app.route("/api/reset", methods=["POST"])
def reset():
    store.clear()
    return jsonify({"success": True})


# ──────────────────────────────────────────────────────────────
# GET /api/status  — check what's ready
# ──────────────────────────────────────────────────────────────
@app.route("/api/status", methods=["GET"])
def status():
    return jsonify({
        "dataset_loaded":    "raw_records" in store,
        "preprocessed":      "X_train" in store,
        "models_trained":    "knn_model" in store or "svm_model" in store,
        "target_classes":    store.get("target_classes", []),
        "feature_info":      store.get("feature_info", {}),
        "feature_cols":      store.get("feature_cols", []),
    })


if __name__ == "__main__":
    print("🚀  BI Predictive Modeling API running at http://localhost:5000")
    app.run(debug=True, port=5000)
