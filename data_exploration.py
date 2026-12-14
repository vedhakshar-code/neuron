"""Reusable data preparation helpers (no work is performed on import)."""
from pathlib import Path
from backend.experiment_engine import DatasetSplit, load_banknote_data


def prepare_data(file_path: str | Path = "data/data_banknote_authentication.txt",
                 test_size: float = 0.2, random_state: int = 42) -> DatasetSplit:
    return load_banknote_data(file_path, test_size=test_size, random_state=random_state)
