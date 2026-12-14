# Neuron — beginner-first frontend

This is the redesigned HTML/CSS/JavaScript frontend for Neural Network Learning & Experimentation Lab.

## Run locally
1. Keep the FastAPI backend running from the project root: `uvicorn backend.main:app --reload`
2. Open this folder in VS Code and launch `index.html` with Live Server.
3. The experiment page sends training requests to `http://127.0.0.1:8000`.

## Main experience
- Home: three clear paths — Learn, Build, Experiment.
- Learn: four short beginner lessons.
- Build: a live architecture visualiser with simple layer/neuron controls.
- Experiment: guided model training with optional advanced settings and a loss curve.

The frontend is intentionally beginner-first. Technical metrics are hidden unless needed; the experiment page focuses on test accuracy and loss.
