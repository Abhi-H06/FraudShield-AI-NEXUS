
# 🛡️ FraudShield AI NEXUS

### AI-Powered Financial Fraud Detection & Cybersecurity Platform

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![AI](https://img.shields.io/badge/Artificial_Intelligence-8A2BE2)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite)

## 📌 Project Overview

FraudShield AI NEXUS is an educational financial
fraud detection and cybersecurity platform that
combines Artificial Intelligence, Machine Learning
and Full-Stack Development to explore digital
banking security.

## 🚀 Key Features

- Real-time transaction monitoring
- AI-powered fraud risk assessment
- Automated security response
- Interactive geographic threat map
- AI Copilot with Ollama
- Fraud network analysis
- Explainable AI using SHAP
- Role-based authentication
- Security audit logging
- Incident management

## 🏗️ System Architecture

![System Architecture](screenshots/architecture.png)

## 💻 Technology Stack

| Category | Technology |
|---|---|
| Frontend | React.js, JavaScript, CSS |
| Backend | Python, FastAPI |
| Machine Learning | XGBoost, Scikit-learn |
| Explainable AI | SHAP |
| Generative AI | Ollama, Llama 3.2 |
| Database | SQLite, SQLAlchemy |
| Communication | REST API, WebSocket |
| Security | PBKDF2-SHA256, RBAC |

## 📸 Project Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Fraud Detection
![Fraud Detection](screenshots/fraud-detection.png)

### Threat Intelligence Map
![Threat Map](screenshots/threat-map.png)

### AI Copilot
![AI Copilot](screenshots/ai-copilot.png)

### Security Response
![Security Response](screenshots/security-response.png)

## ⚙️ Installation

Requirements:
- Python 3.12
- Node.js
- Ollama (optional for local LLM)

Create a Python virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Build the frontend:

```powershell
cd frontend
npm install
npm run build
cd ..
```

Configure Ollama:

```powershell
ollama pull llama3.2
$env:OLLAMA_MODEL="llama3.2"
```

Start the application:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8017
```

Open http://127.0.0.1:8017

## 📚 Learning Outcomes

- Full-Stack Application Development
- Machine Learning and Fraud Detection
- Cybersecurity Fundamentals
- REST API Development
- Database Management
- Generative AI Integration
- Real-Time System Architecture

## 🔮 Future Scope

- Advanced Deep Learning Models
- Graph Neural Networks
- Multi-Factor Authentication
- Cloud Deployment
- Banking API Integration
- Advanced Financial Crime Intelligence

## ⚠️ Disclaimer

This project is an educational prototype using
simulated financial transactions. It is not a
production-ready banking application. Some
integrations require further testing.

## 👨‍💻 Developer

**Abhishek Hegde**

Interests: Artificial Intelligence, Cybersecurity,
FinTech and Software Development.

---

### Detect. Analyze. Protect.
