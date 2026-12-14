"""FastAPI API for the beginner-friendly Neural Network Learning Lab."""
from __future__ import annotations

from pathlib import Path
import secrets

import numpy as np
import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .experiment_engine import (
    DatasetData, ExperimentRunner, dataframe_to_dataset, load_banknote_dataset,
)

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "data_banknote_authentication.txt"
MAX_UPLOAD_BYTES = 5 * 1024 * 1024

app = FastAPI(title="Neural Network Learning Lab API", version="1.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500", "http://localhost:5500",
        "http://127.0.0.1:5501", "http://localhost:5501",
        "http://127.0.0.1:5502", "http://localhost:5502",
        "http://127.0.0.1:5503", "http://localhost:5503", "https://neuron-frontend-ten.vercel.app",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

active_dataset: DatasetData | None = None
active_split = None
trained_model = None
pending_uploads: dict[str, pd.DataFrame] = {}


class ConfigureDatasetRequest(BaseModel):
    upload_id: str
    target_column: str
    feature_columns: list[str] = Field(min_length=1)


class TrainRequest(BaseModel):
    architecture: list[int] = Field(min_length=2)
    activation: str = "relu"
    epochs: int = Field(default=3000, ge=1, le=20000)
    learning_rate: float = Field(default=0.1, gt=0, le=1)
    # Omit random_state to get a fresh train/test split on every run.
    random_state: int | None = None
    # A separate seed controls initial weights. Omitted means fresh weights too.
    seed: int | None = None
    track_interval: int = Field(default=0, ge=0, le=5000)


class PredictRequest(BaseModel):
    features: list[list[float]]
    threshold: float = Field(default=0.5, gt=0, lt=1)


def dataset_summary(data: DatasetData) -> dict:
    return {
        "name": data.display_name,
        "rows": int(len(data.y)),
        "feature_count": len(data.feature_names),
        "feature_columns": data.feature_names,
        "target_column": data.target_name,
        "classes": data.class_names,
        "class_counts": {str(name): int((np.asarray(data.class_names)[data.y] == name).sum()) for name in data.class_names},
    }


@app.get("/")
def root():
    return {"message": "Neural Network Lab API is running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/dataset/default")
def choose_default_dataset():
    """Select the included banknote dataset as the active dataset."""
    global active_dataset, active_split, trained_model
    try:
        active_dataset = load_banknote_dataset(DATA_PATH)
        active_split = None
        trained_model = None
        return dataset_summary(active_dataset) | {"source": "default"}
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/dataset/upload")
async def upload_dataset(file: UploadFile = File(...)):
    """Upload a CSV and return a small preview; user configures target next."""
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please choose a .csv file.")
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="CSV files must be 5 MB or smaller.")
    if not content:
        raise HTTPException(status_code=400, detail="The selected CSV file is empty.")
    try:
        from io import BytesIO
        frame = pd.read_csv(BytesIO(content))
        if frame.empty:
            raise ValueError("The CSV contains no data rows.")
        if len(frame.columns) < 2:
            raise ValueError("Your CSV needs at least one feature column and one target column.")
        if frame.columns.duplicated().any():
            raise ValueError("Column names must be unique.")
        upload_id = secrets.token_urlsafe(12)
        pending_uploads[upload_id] = frame
        numeric_columns = [
            str(c) for c in frame.columns
            if pd.to_numeric(frame[c], errors="coerce").notna().all()
        ]
        return {
            "upload_id": upload_id,
            "filename": file.filename,
            "rows": int(len(frame)),
            "columns": [str(c) for c in frame.columns],
            "numeric_columns": numeric_columns,
            "preview": frame.head(6).replace({np.nan: None}).to_dict(orient="records"),
        }
    except (pd.errors.ParserError, UnicodeDecodeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=f"Could not read this CSV: {exc}") from exc
    finally:
        await file.close()


@app.post("/api/dataset/configure")
def configure_uploaded_dataset(request: ConfigureDatasetRequest):
    global active_dataset, active_split, trained_model
    frame = pending_uploads.pop(request.upload_id, None)
    if frame is None:
        raise HTTPException(status_code=404, detail="Upload session expired. Please upload the CSV again.")
    try:
        active_dataset = dataframe_to_dataset(
            frame, request.target_column, request.feature_columns, "Your uploaded dataset"
        )
        active_split = None
        trained_model = None
        return dataset_summary(active_dataset) | {"source": "upload", "ready": True}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/dataset/current")
def current_dataset():
    if active_dataset is None:
        return {"ready": False}
    return dataset_summary(active_dataset) | {"ready": True}


@app.post("/api/train")
def train_model(request: TrainRequest):
    global active_dataset, active_split, trained_model
    if active_dataset is None:
        try:
            active_dataset = load_banknote_dataset(DATA_PATH)
        except (ValueError, FileNotFoundError) as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc
    try:
        # A new random_state is generated for every run unless one is explicitly supplied.
        random_state = request.random_state if request.random_state is not None else secrets.randbelow(2**32 - 1)
        model_seed = request.seed if request.seed is not None else secrets.randbelow(2**32 - 1)
        active_split = active_dataset.split(test_size=0.2, random_state=random_state)
        expected_inputs = len(active_dataset.feature_names)
        architecture = list(request.architecture)
        if len(architecture) < 2 or architecture[0] != expected_inputs or architecture[-1] != 1:
            raise ValueError(f"Architecture must start with {expected_inputs} input neurons and end with 1 output neuron.")
        runner = ExperimentRunner(
            active_split.X_train, active_split.X_test,
            active_split.y_train, active_split.y_test,
        )
        result = runner.run(
            architecture, request.activation, request.epochs,
            request.learning_rate, model_seed, request.track_interval,
        )
        trained_model = result["model"]
        metrics = result["metrics"] | {
            "random_state": random_state,
            "initialization_seed": model_seed,
            "dataset_name": active_dataset.display_name,
            "dataset_rows": len(active_dataset.y),
            "feature_count": expected_inputs,
            "target_column": active_dataset.target_name,
            "class_names": active_dataset.class_names,
            "train_rows": len(active_split.y_train),
            "test_rows": len(active_split.y_test),
        }
        return {
            "metrics": metrics,
            "loss_history": result["loss_history"],
            "snapshots": [
                {"epoch": s["epoch"], "weights": [w.tolist() for w in s["weights"]],
                 "biases": [b.tolist() for b in s["biases"]]}
                for s in result["snapshots"]
            ],
        }
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/predict")
def predict(request: PredictRequest):
    if trained_model is None or active_split is None or active_dataset is None:
        raise HTTPException(status_code=409, detail="Train a model before requesting predictions.")
    try:
        raw = np.asarray(request.features, dtype=float)
        if raw.ndim != 2 or raw.shape[1] != len(active_dataset.feature_names):
            raise ValueError(f"Each sample must contain {len(active_dataset.feature_names)} features, in this order: {active_dataset.feature_names}")
        if not np.isfinite(raw).all():
            raise ValueError("Prediction features must be finite numbers.")
        scaled = active_split.scaler.transform(raw)
        probabilities = trained_model.forward(scaled).reshape(-1)
        encoded = (probabilities >= request.threshold).astype(int)
        labels = [active_dataset.class_names[int(v)] for v in encoded]
        return {"probabilities": probabilities.tolist(), "predictions": encoded.tolist(), "predicted_labels": labels}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/experiments/activations")
def compare_activations(request: TrainRequest):
    if active_dataset is None:
        choose_default_dataset()
    try:
        random_state = request.random_state if request.random_state is not None else secrets.randbelow(2**32 - 1)
        split = active_dataset.split(random_state=random_state)
        runner = ExperimentRunner(split.X_train, split.X_test, split.y_train, split.y_test)
        frame = runner.run_activation_comparison(
            request.architecture, ["sigmoid", "relu", "tanh", "leaky_relu"],
            request.epochs, request.learning_rate,
        )
        return {"random_state": random_state, "results": frame.to_dict(orient="records")}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
