"""A small NumPy neural network for binary classification."""
from __future__ import annotations

from typing import Callable
import numpy as np


class NN:
    """Fully-connected network with configurable hidden layers and activation.

    The output layer uses sigmoid and is intended for binary classification
    with targets shaped (samples, 1) and values 0 or 1.
    """

    SUPPORTED_ACTIVATIONS = {"sigmoid", "relu", "tanh", "leaky_relu"}

    def __init__(self, layer_sizes: list[int] | tuple[int, ...], activation: str = "relu", seed: int | None = 42):
        if len(layer_sizes) < 2:
            raise ValueError("layer_sizes must contain an input and an output layer")
        if any(not isinstance(n, (int, np.integer)) or n <= 0 for n in layer_sizes):
            raise ValueError("Every layer size must be a positive integer")
        if layer_sizes[-1] != 1:
            raise ValueError("This version supports one sigmoid output for binary classification")
        if activation not in self.SUPPORTED_ACTIVATIONS:
            raise ValueError(f"Unsupported activation. Choose from {sorted(self.SUPPORTED_ACTIVATIONS)}")

        self.layer_sizes = list(layer_sizes)
        self.activation = activation
        rng = np.random.default_rng(seed)
        self.weights: list[np.ndarray] = []
        self.biases: list[np.ndarray] = []
        for fan_in, fan_out in zip(self.layer_sizes[:-1], self.layer_sizes[1:]):
            # He initialization for ReLU-family; Xavier-style otherwise.
            scale = np.sqrt(2.0 / fan_in) if activation in {"relu", "leaky_relu"} else np.sqrt(1.0 / fan_in)
            self.weights.append(rng.standard_normal((fan_in, fan_out)) * scale)
            self.biases.append(np.zeros((1, fan_out), dtype=float))

    @staticmethod
    def sigmoid(x: np.ndarray) -> np.ndarray:
        x = np.clip(x, -500, 500)
        return 1.0 / (1.0 + np.exp(-x))

    @staticmethod
    def relu(x: np.ndarray) -> np.ndarray:
        return np.maximum(0.0, x)

    @staticmethod
    def tanh(x: np.ndarray) -> np.ndarray:
        return np.tanh(x)

    @staticmethod
    def leaky_relu(x: np.ndarray) -> np.ndarray:
        return np.where(x > 0, x, 0.01 * x)

    def _hidden_activation(self, z: np.ndarray) -> np.ndarray:
        functions: dict[str, Callable[[np.ndarray], np.ndarray]] = {
            "sigmoid": self.sigmoid,
            "relu": self.relu,
            "tanh": self.tanh,
            "leaky_relu": self.leaky_relu,
        }
        return functions[self.activation](z)

    def activation_derivative(self, z: np.ndarray) -> np.ndarray:
        if self.activation == "sigmoid":
            a = self.sigmoid(z)
            return a * (1.0 - a)
        if self.activation == "relu":
            return (z > 0).astype(float)
        if self.activation == "tanh":
            a = np.tanh(z)
            return 1.0 - a**2
        return np.where(z > 0, 1.0, 0.01)

    def _validate_X(self, X: np.ndarray) -> np.ndarray:
        X = np.asarray(X, dtype=float)
        if X.ndim != 2:
            raise ValueError("X must be a 2D array: (samples, features)")
        if X.shape[1] != self.layer_sizes[0]:
            raise ValueError(f"Expected {self.layer_sizes[0]} input features, received {X.shape[1]}")
        if not np.isfinite(X).all():
            raise ValueError("X contains NaN or infinite values")
        return X

    def forward(self, X: np.ndarray) -> np.ndarray:
        A = self._validate_X(X)
        for i, (W, b) in enumerate(zip(self.weights, self.biases)):
            Z = A @ W + b
            A = self.sigmoid(Z) if i == len(self.weights) - 1 else self._hidden_activation(Z)
        return A

    @staticmethod
    def mse(Y_true: np.ndarray, Y_pred: np.ndarray) -> float:
        return float(np.mean((Y_true - Y_pred) ** 2))

    def backpropagation(self, X: np.ndarray, Y: np.ndarray) -> tuple[list[np.ndarray], list[np.ndarray]]:
        X = self._validate_X(X)
        Y = np.asarray(Y, dtype=float).reshape(-1, 1)
        if len(Y) != len(X):
            raise ValueError("X and Y must contain the same number of samples")
        if not np.isin(Y, [0.0, 1.0]).all():
            raise ValueError("Binary targets must contain only 0 and 1")

        activations = [X]
        z_values = []
        A = X
        for i, (W, b) in enumerate(zip(self.weights, self.biases)):
            Z = A @ W + b
            z_values.append(Z)
            A = self.sigmoid(Z) if i == len(self.weights) - 1 else self._hidden_activation(Z)
            activations.append(A)

        m = X.shape[0]
        dW = [None] * len(self.weights)
        dB = [None] * len(self.biases)
        dA = (2.0 / m) * (activations[-1] - Y)

        for i in reversed(range(len(self.weights))):
            if i == len(self.weights) - 1:
                output = activations[-1]
                dZ = dA * output * (1.0 - output)
            else:
                dZ = dA * self.activation_derivative(z_values[i])
            dW[i] = activations[i].T @ dZ
            dB[i] = np.sum(dZ, axis=0, keepdims=True)
            if i > 0:
                dA = dZ @ self.weights[i].T
        return dW, dB

    def train(self, X: np.ndarray, Y: np.ndarray, learning_rate: float = 0.1) -> float:
        if learning_rate <= 0:
            raise ValueError("learning_rate must be positive")
        X = self._validate_X(X)
        Y = np.asarray(Y, dtype=float).reshape(-1, 1)
        prediction = self.forward(X)
        loss = self.mse(Y, prediction)
        dW, dB = self.backpropagation(X, Y)
        for i in range(len(self.weights)):
            self.weights[i] -= learning_rate * dW[i]
            self.biases[i] -= learning_rate * dB[i]
        return loss

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        if not 0 < threshold < 1:
            raise ValueError("threshold must be between 0 and 1")
        return (self.forward(X) >= threshold).astype(int)

    def get_parameters(self) -> dict:
        return {
            "layer_sizes": self.layer_sizes.copy(),
            "activation": self.activation,
            "weights": [w.tolist() for w in self.weights],
            "biases": [b.tolist() for b in self.biases],
        }

    def set_parameters(self, parameters: dict) -> None:
        if parameters["layer_sizes"] != self.layer_sizes or parameters["activation"] != self.activation:
            raise ValueError("Saved model architecture/activation does not match this network")
        weights = [np.asarray(w, dtype=float) for w in parameters["weights"]]
        biases = [np.asarray(b, dtype=float) for b in parameters["biases"]]
        if len(weights) != len(self.weights) or len(biases) != len(self.biases):
            raise ValueError("Invalid parameter count")
        for i, (w, b) in enumerate(zip(weights, biases)):
            if w.shape != self.weights[i].shape or b.shape != self.biases[i].shape:
                raise ValueError("Saved parameter shape does not match network architecture")
        self.weights, self.biases = weights, biases

    def show_architecture(self) -> None:
        print("Network architecture:", " -> ".join(map(str, self.layer_sizes)))
        print("Activation:", self.activation, "| Output: sigmoid")
        for i, (w, b) in enumerate(zip(self.weights, self.biases), start=1):
            print(f"Layer {i}: weights {w.shape}, biases {b.shape}")
