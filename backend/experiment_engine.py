"""Dataset handling and reproducible binary-classification experiments."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import time
from typing import Any

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

try:
    from .neural_network import NN
except ImportError:
    from neural_network import NN

BANKNOTE_COLUMNS = ["Variance", "Skewness", "Curtosis", "Entropy", "Class"]


@dataclass
class DatasetSplit:
    X_train: np.ndarray
    X_test: np.ndarray
    y_train: np.ndarray
    y_test: np.ndarray
    scaler: StandardScaler
    feature_names: list[str]
    target_name: str = "Class"
    class_names: list[str] | None = None
    random_state: int = 42


@dataclass
class DatasetData:
    """Raw validated data. A fresh split/scaler is created for each training run."""
    X: np.ndarray
    y: np.ndarray
    feature_names: list[str]
    target_name: str
    class_names: list[str]
    display_name: str

    def split(self, test_size: float = 0.2, random_state: int = 42) -> DatasetSplit:
        counts = np.bincount(self.y.astype(int), minlength=2)
        if np.min(counts) < 2:
            raise ValueError("Each target class needs at least two rows to create a stratified train/test split.")
        try:
            X_train, X_test, y_train, y_test = train_test_split(
                self.X, self.y.reshape(-1, 1), test_size=test_size,
                random_state=random_state, stratify=self.y
            )
        except ValueError as exc:
            raise ValueError(f"Could not split this dataset: {exc}") from exc
        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_test = scaler.transform(X_test)
        return DatasetSplit(
            X_train, X_test, y_train, y_test, scaler,
            self.feature_names.copy(), self.target_name, self.class_names.copy(), random_state
        )


def dataframe_to_dataset(
    frame: pd.DataFrame,
    target_name: str,
    feature_names: list[str] | None = None,
    display_name: str = "Uploaded CSV",
) -> DatasetData:
    if frame.empty or len(frame) < 10:
        raise ValueError("Please upload at least 10 data rows (excluding the header).")
    if frame.columns.duplicated().any():
        raise ValueError("Column names must be unique.")
    if target_name not in frame.columns:
        raise ValueError("Choose a valid target column.")

    if feature_names is None:
        feature_names = [c for c in frame.columns if c != target_name]
    feature_names = [str(c) for c in feature_names]
    if not feature_names or target_name in feature_names:
        raise ValueError("Choose at least one input feature, separate from the target column.")
    missing_columns = [c for c in feature_names if c not in frame.columns]
    if missing_columns:
        raise ValueError(f"Unknown feature columns: {missing_columns}")

    selected = frame[feature_names + [target_name]].copy()
    # Convert numeric-looking CSV strings; reject rather than silently dropping rows.
    for col in feature_names:
        selected[col] = pd.to_numeric(selected[col], errors="coerce")
    if selected[feature_names].isna().any().any():
        bad = [c for c in feature_names if selected[c].isna().any()]
        raise ValueError(f"Input features must be numeric and contain no blank/missing values. Check: {bad}")
    X = selected[feature_names].to_numpy(dtype=float)
    if not np.isfinite(X).all():
        raise ValueError("Input features contain infinite or invalid numeric values.")

    target = selected[target_name]
    if target.isna().any():
        raise ValueError("The target column contains blank/missing values.")
    labels = target.astype(str).str.strip()
    class_names = sorted(labels.unique().tolist())
    if len(class_names) != 2:
        raise ValueError(f"This version supports binary classification: the target must have exactly 2 classes. Found {len(class_names)}.")
    mapping = {name: index for index, name in enumerate(class_names)}
    y = labels.map(mapping).to_numpy(dtype=int)
    counts = np.bincount(y, minlength=2)
    if np.min(counts) < 2:
        raise ValueError("Each target class needs at least two rows.")

    return DatasetData(X, y, feature_names, target_name, class_names, display_name)


def load_banknote_dataset(file_path: str | Path) -> DatasetData:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Default dataset not found: {path}")
    frame = pd.read_csv(path, header=None, names=BANKNOTE_COLUMNS)
    return dataframe_to_dataset(frame, "Class", BANKNOTE_COLUMNS[:-1], "Banknote Authentication (default)")


def load_banknote_data(file_path: str | Path, test_size: float = 0.2, random_state: int = 42) -> DatasetSplit:
    """Backward-compatible helper used by earlier notebook experiments."""
    return load_banknote_dataset(file_path).split(test_size=test_size, random_state=random_state)


class ExperimentRunner:
    def __init__(self, X_train: np.ndarray, X_test: np.ndarray, y_train: np.ndarray, y_test: np.ndarray):
        self.X_train = np.asarray(X_train, dtype=float)
        self.X_test = np.asarray(X_test, dtype=float)
        self.y_train = np.asarray(y_train, dtype=float).reshape(-1, 1)
        self.y_test = np.asarray(y_test, dtype=float).reshape(-1, 1)
        self.results: list[dict[str, Any]] = []
        if self.X_train.ndim != 2 or self.X_test.ndim != 2:
            raise ValueError("Training and testing features must be two-dimensional.")
        if self.X_train.shape[1] != self.X_test.shape[1]:
            raise ValueError("Training and testing data must have the same number of features.")
        if len(self.X_train) != len(self.y_train) or len(self.X_test) != len(self.y_test):
            raise ValueError("Each feature row must have a corresponding target label.")

    def run(self, architecture: list[int], activation: str = "relu", epochs: int = 3000,
            learning_rate: float = 0.1, seed: int | None = 42, track_interval: int = 0) -> dict:
        if epochs < 1 or learning_rate <= 0:
            raise ValueError("epochs and learning_rate must be positive")
        if len(architecture) < 2 or any(int(n) < 1 for n in architecture):
            raise ValueError("Architecture must contain positive layer sizes.")
        if architecture[0] != self.X_train.shape[1] or architecture[-1] != 1:
            raise ValueError(f"Architecture must start with {self.X_train.shape[1]} inputs and end with 1 output")

        model = NN(architecture, activation=activation, seed=seed)
        loss_history: list[float] = []
        snapshots: list[dict] = []
        start = time.perf_counter()
        for epoch in range(epochs):
            loss_history.append(model.train(self.X_train, self.y_train, learning_rate))
            if track_interval and (epoch == 0 or (epoch + 1) % track_interval == 0 or epoch == epochs - 1):
                snapshots.append({"epoch": epoch + 1,
                                  "weights": [w.copy() for w in model.weights],
                                  "biases": [b.copy() for b in model.biases]})
        elapsed = time.perf_counter() - start
        train_pred = model.predict(self.X_train)
        test_pred = model.predict(self.X_test)
        cm = confusion_matrix(self.y_test, test_pred, labels=[0, 1])
        metrics = {
            "architecture": list(architecture), "activation": activation,
            "epochs": epochs, "learning_rate": learning_rate,
            "final_loss": float(loss_history[-1]),
            "training_accuracy": float(accuracy_score(self.y_train, train_pred) * 100),
            "testing_accuracy": float(accuracy_score(self.y_test, test_pred) * 100),
            "precision": float(precision_score(self.y_test, test_pred, zero_division=0)),
            "recall": float(recall_score(self.y_test, test_pred, zero_division=0)),
            "f1_score": float(f1_score(self.y_test, test_pred, zero_division=0)),
            "confusion_matrix": cm.tolist(),
            "training_time_seconds": float(elapsed),
        }
        self.results.append(metrics)
        return {"metrics": metrics, "loss_history": loss_history, "snapshots": snapshots, "model": model}

    def run_activation_comparison(self, architecture: list[int], activations: list[str],
                                  epochs: int = 3000, learning_rate: float = 0.1) -> pd.DataFrame:
        return pd.DataFrame([self.run(architecture, a, epochs, learning_rate)["metrics"] for a in activations])

    def run_architecture_comparison(self, architectures: list[list[int]], activation: str = "relu",
                                    epochs: int = 3000, learning_rate: float = 0.1) -> pd.DataFrame:
        return pd.DataFrame([self.run(a, activation, epochs, learning_rate)["metrics"] for a in architectures])
