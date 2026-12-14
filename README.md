# neuron. — Neural Network Learning & Experimentation Lab

**Big ideas. One neuron at a time.**

neuron. is an interactive learning and experimentation platform designed to help beginners understand neural networks through visual explanations, network building, and hands-on machine learning experiments.

Instead of treating neural networks as black boxes, neuron. helps users explore how neurons connect, how layers work together, and how a network learns from data.

🌐 **Live application:** https://neuron-frontend-ten.vercel.app  
⚙️ **Backend API:** https://neuron-backend-bpdg.onrender.com  
📖 **API documentation:** https://neuron-backend-bpdg.onrender.com/docs

---

## ✨ Features

### 1. Learn — Understand the fundamentals

A beginner-friendly learning section covering the foundations of neural networks through four lessons:

- What is a neural network?
- Meet a neuron.
- How do layers work together?
- How does a neural network learn?

The objective is to build conceptual understanding before moving into experimentation.

### 2. Build — Visualize a neural network

Explore and configure a neural network architecture.

- Configure the network's hidden layers.
- Adjust the number of neurons in each hidden layer.
- Visualize the network architecture.
- See how the structure changes as the configuration is modified.
- Input neurons are determined by the selected dataset's feature count.

### 3. Experiment — Train and evaluate models

Train a neural network using real datasets and explore how different configurations affect its performance.

**Default dataset**

The application comes with the Banknote Authentication dataset.

- 1,372 observations.
- 4 input features: Variance, Skewness, Curtosis, and Entropy.
- Binary classification target: Class.

**Custom dataset support**

Upload your own CSV dataset and configure the target and input features through the interface.

**Experiment controls include:**

- Network architecture.
- Activation function.
- Number of training epochs.
- Learning rate.

**Supported activation functions:**

- Sigmoid
- ReLU
- Tanh
- Leaky ReLU

**Performance evaluation includes:**

- Training accuracy.
- Testing accuracy.
- Precision.
- Recall.
- F1-score.
- Confusion matrix.
- Training loss and learning curve.
- Training time.

The application uses a train/test split to evaluate how well the trained model performs on data it has not seen during training.

---

## 🧠 How It Works

The neural network engine is implemented using **Python and NumPy**, with the main operations built from scratch.

The training process follows these fundamental steps:

1. **Initialization:** Weights and biases are initialized for the network.
2. **Forward propagation:** Input data passes through the network layer by layer.
3. **Prediction:** The output layer produces the model's prediction.
4. **Loss calculation:** Mean Squared Error (MSE) measures the difference between predictions and actual targets.
5. **Backpropagation:** Gradients are calculated to determine how weights and biases should change.
6. **Gradient descent:** Parameters are updated to reduce the loss.
7. **Evaluation:** The trained model is evaluated using the test dataset.

The project uses NumPy for neural network computations. Pandas and scikit-learn support data handling, splitting, and preprocessing.

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| Neural network engine | NumPy |
| Data handling | Pandas |
| Data preprocessing and evaluation | scikit-learn |
| API communication | REST API |
| Frontend deployment | Vercel |
| Backend deployment | Render |
| Development environment | VS Code, Jupyter Notebook |

---

## 📂 Project Structure

```text
neuron/
│
├── notebook/
│   └── Neural_Network_Lab.ipynb
│
├── backend/
│   ├── __init__.py
│   ├── neural_network.py
│   ├── experiment_engine.py
│   └── main.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   └── README.md
│
├── data/
│   └── data_banknote_authentication.txt
│
├── data_exploration.py
├── experiment_runner.py
├── experiment_visualizer.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

### Important files

| File | Purpose |
|---|---|
| `neural_network.py` | Implements the neural network and its learning operations. |
| `experiment_engine.py` | Handles dataset preparation, training, and model evaluation. |
| `main.py` | Defines the FastAPI backend and API endpoints. |
| `index.html` | Provides the frontend structure. |
| `style.css` | Handles the application's styling and responsive layout. |
| `script.js` | Manages frontend interactions and communication with the backend. |
| `Neural_Network_Lab.ipynb` | Notebook used for learning and prototyping. |

---

## 🚀 Run Locally

### Prerequisites

Make sure you have the following installed:

- Python 3.10 or later.
- Git.
- Visual Studio Code (recommended).

### 1. Clone the repository

```bash
git clone https://github.com/vedhakshar-code/neuron.git
```

Move into the project directory:

```bash
cd neuron
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the backend

From the project root, run:

```bash
uvicorn backend.main:app --reload
```

The FastAPI backend will be available at:

```text
http://127.0.0.1:8000
```

Explore the API documentation at:

```text
http://127.0.0.1:8000/docs
```

### 5. Start the frontend

Open the `frontend` folder in VS Code.

Run `index.html` using the **Live Server** extension.

The frontend will usually be available at:

```text
http://127.0.0.1:5500
```

For local development, make sure the API base URL in `frontend/script.js` points to:

```text
http://127.0.0.1:8000
```

---

## 🔌 API Endpoints

The FastAPI backend exposes the following endpoints:

| Endpoint | Purpose |
|---|---|
| `/` | Backend welcome endpoint. |
| `/health` | Health check. |
| `/api/dataset/default` | Loads the default dataset. |
| `/api/dataset/upload` | Uploads a custom CSV dataset. |
| `/api/dataset/configure` | Configures the selected dataset. |
| `/api/dataset/current` | Retrieves the current dataset information. |
| `/api/train` | Trains the neural network. |
| `/api/predict` | Generates predictions. |
| `/api/experiments/activations` | Runs activation-function experiments. |

For interactive API exploration, visit the hosted Swagger documentation:

https://neuron-backend-bpdg.onrender.com/docs

---

## 🎯 Project Objective

The goal of neuron. is to make neural networks easier to understand by connecting theory with implementation.

It brings together three important stages of learning:

**Learn → Build → Experiment**

Users can first understand the fundamentals, then visualize network architectures, and finally train models using real datasets.

The project emphasizes understanding the process behind machine learning rather than simply using pre-built training functions.

---

## 🔮 Future Scope

Possible directions for extending the platform include:

- More learning modules and interactive visualizations.
- Additional datasets and classification problems.
- More optimization algorithms.
- Further neural network architectures.
- Improved experiment comparison and result tracking.

---

## 👨‍💻 Author

**Vedhakshar G.**

B.Tech — Electrical and Electronics Engineering  
National Institute of Technology Andhra Pradesh

GitHub: [@vedhakshar-code](https://github.com/vedhakshar-code)

---

## 📜 License

This project is intended for educational and learning purposes.