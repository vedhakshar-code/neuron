# Neural Network Learning & Experimentation Lab

## Backend setup

From the project root:

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

Place `data_banknote_authentication.txt` in the `data/` folder.

Start the API from the project root:

```bash
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to test the API.

## Initial endpoints

- `GET /health` — API health check.
- `POST /api/train` — train a configurable binary classifier.
- `POST /api/predict` — predict using the latest trained model. Supply the original, unscaled four banknote features; the API applies the training scaler.
- `POST /api/experiments/activations` — compare sigmoid, ReLU, tanh and leaky ReLU.

The notebook remains the experimentation workspace. The FastAPI backend is the service the future HTML/CSS/JavaScript website will call.
