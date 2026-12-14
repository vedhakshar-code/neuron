"""Matplotlib visualisations for notebook/offline experiment results."""
import matplotlib.pyplot as plt
import pandas as pd


def plot_activation_comparison(results: pd.DataFrame) -> None:
    required = {"activation", "final_loss", "training_time_seconds", "training_accuracy", "testing_accuracy"}
    missing = required.difference(results.columns)
    if missing:
        raise ValueError(f"Missing result columns: {sorted(missing)}")

    plots = [
        ("activation", "final_loss", "Activation vs Final Loss", "Final loss"),
        ("activation", "training_time_seconds", "Activation vs Training Time", "Seconds"),
    ]
    for x, y, title, ylabel in plots:
        ax = results.plot(x=x, y=y, kind="bar", legend=False, figsize=(8, 4))
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        ax.set_xlabel("Activation")
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.show()

    ax = results.plot(x="activation", y=["training_accuracy", "testing_accuracy"],
                      kind="bar", figsize=(8, 4))
    ax.set_title("Training vs Testing Accuracy")
    ax.set_ylabel("Accuracy (%)")
    ax.set_ylim(0, 105)
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.show()


def plot_loss_history(loss_history: list[float]) -> None:
    plt.figure(figsize=(8, 4))
    plt.plot(loss_history)
    plt.title("Training Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Mean Squared Error")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
