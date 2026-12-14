# AI Prompts & Development Workflow — neuron.

## AI Tool Used

**ChatGPT by OpenAI**

ChatGPT was used as the primary AI-assisted development and learning tool throughout the development of neuron.

The interaction was iterative: ideas were discussed, concepts were learned, implementation guidance was requested, errors were investigated, and deployment issues were resolved.

The prompts below represent the major stages of that workflow. They are representative prompts reconstructed from the development process rather than exact copies of every conversation.

---

## 1. Project Ideation and Planning

**Objective:** Define the project concept, identify its purpose, and organize its major components.

**Representative prompt:**

> I want to build a beginner-friendly neural network learning and experimentation platform. Help me develop a clear project idea that combines theoretical learning, neural network architecture visualization, and hands-on model experimentation. Suggest a practical feature structure and technology stack suitable for a student project.

**How AI assisted:**
- Refined the project concept.
- Organized the platform into Learn, Build, and Experiment sections.
- Helped identify suitable technologies.
- Broke the project into manageable development stages.

---

## 2. Understanding Neural Networks

**Objective:** Learn the fundamentals before implementing a neural network.

**Representative prompt:**

> Teach me neural networks from scratch. Assume I am a beginner. Explain neurons, weights, biases, activation functions, forward propagation, loss functions, backpropagation, and gradient descent with simple examples. Help me understand the mathematics and NumPy implementation.

**How AI assisted:**
- Explained neural network fundamentals.
- Clarified matrix dimensions and operations.
- Helped understand activation functions and loss calculations.
- Explained backpropagation and gradient updates.
- Assisted in debugging the NumPy implementation.

---

## 3. Neural Network Implementation

**Objective:** Develop a neural network engine using NumPy.

**Representative prompt:**

> Help me implement a fully connected neural network using NumPy without relying on a pre-built neural network training framework. I want configurable layers, weights, biases, activation functions, forward propagation, backpropagation, and gradient descent. Explain each component so I can understand and modify the implementation.

**How AI assisted:**
- Guided implementation of the neural network.
- Helped identify shape mismatches.
- Explained weight and bias dimensions.
- Assisted with forward and backward propagation.
- Helped investigate training behaviour and prediction results.

---

## 4. Backend Development

**Objective:** Connect the neural network engine to a web application.

**Representative prompt:**

> Help me create a FastAPI backend for my NumPy neural network project. I need endpoints for loading the default dataset, uploading custom CSV files, configuring features and target columns, training the network, generating predictions, and comparing activation functions. Keep the API structure organized and explain how the frontend will communicate with it.

**How AI assisted:**
- Guided FastAPI application structure.
- Helped organize backend responsibilities.
- Assisted with API endpoint implementation.
- Explained frontend-backend communication.
- Helped troubleshoot dependency and API errors.

---

## 5. Frontend Development and User Experience

**Objective:** Build a clean and beginner-friendly interface.

**Representative prompt:**

> Help me develop a modern educational website for my neural network project using HTML, CSS, and JavaScript. The application should have Learn, Build, and Experiment sections. Use a clean dark interface, readable typography, responsive layouts, and interactive elements. The design should feel like a polished learning platform rather than a basic college project.

**How AI assisted:**
- Helped structure the frontend.
- Suggested UI organization and visual improvements.
- Assisted with CSS and JavaScript implementation.
- Helped connect frontend interactions to backend APIs.
- Supported responsive design refinements.

---

## 6. Dataset Handling and Model Evaluation

**Objective:** Enable experimentation using real and user-provided datasets.

**Representative prompt:**

> Help me integrate a classification dataset into my neural network application. I need support for a default dataset and custom CSV uploads, feature and target selection, training and testing splits, preprocessing, and performance evaluation. Explain how to avoid data leakage and display useful model metrics.

**How AI assisted:**
- Explained dataset preparation.
- Guided feature and target configuration.
- Helped with training/testing separation.
- Explained preprocessing and data leakage.
- Helped integrate evaluation metrics and experiment results.

---

## 7. Debugging and Error Resolution

**Objective:** Diagnose issues during development instead of blindly changing code.

**Representative prompt:**

> I am getting the following error in my project. Explain what is causing it, identify the relevant part of the code, and guide me through the smallest necessary correction. Avoid changing unrelated functionality.

**How AI assisted:**
- Investigated Python and NumPy errors.
- Helped diagnose API request failures.
- Assisted with JavaScript and frontend integration issues.
- Helped identify CORS configuration problems.
- Guided resolution of incorrect Google Fonts URLs.
- Helped verify fixes through local and deployed testing.

---

## 8. Deployment

**Objective:** Make the application accessible online.

**Representative prompt:**

> Guide me through deploying my HTML, CSS, and JavaScript frontend on Vercel and my FastAPI backend on Render. Explain the required repository settings, build and start commands, API URL configuration, CORS setup, and how to verify that the deployed application works.

**How AI assisted:**
- Guided GitHub repository setup.
- Assisted with Render backend deployment.
- Assisted with Vercel frontend deployment.
- Helped configure the production API URL.
- Diagnosed deployment-related CORS errors.
- Guided final frontend and backend verification.

---

## 9. Documentation

**Objective:** Prepare clear project documentation.

**Representative prompt:**

> Help me write professional GitHub documentation for my neural network learning platform. Explain its purpose, features, architecture, technology stack, project structure, local setup instructions, API endpoints, and deployment links. Keep the documentation aligned with the actual implementation.

**How AI assisted:**
- Helped organize the README.
- Prepared setup and execution instructions.
- Documented the technology stack and API endpoints.
- Structured the AI-assisted development workflow.

---

## Development Approach

The project followed an iterative AI-assisted development process:

**Understand → Plan → Implement → Test → Debug → Improve → Deploy**

ChatGPT was used as a learning and development assistant, while the project was assembled, configured, tested, and deployed through the developer's development environment and accounts.

The objective was not simply to generate code, but to understand the underlying concepts and build a working application.

---

## Acknowledgement

ChatGPT by OpenAI was used throughout the development of neuron. for conceptual explanations, implementation guidance, debugging assistance, deployment troubleshooting, and documentation support.

The project was developed through iterative human–AI collaboration.