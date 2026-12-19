# RecallAI – Intelligent Customer Support Agent

**Tagline:** Every conversation remembered. Every solution smarter.

## 🚀 Overview

RecallAI is an AI-powered customer support platform that uses long-term memory to deliver personalized, continuous support.

Unlike traditional chatbots, RecallAI remembers relevant customer preferences, previous issues, troubleshooting attempts, and confirmed resolutions using Hindsight memory.

## 🎯 Problem

Traditional customer support systems often:
- Forget previous conversations.
- Ask customers to repeat information.
- Provide repeated troubleshooting steps.
- Lack continuity between support sessions.

## 💡 Solution

RecallAI combines AI-powered responses with persistent customer memory to provide more contextual and consistent support.

## ✨ Key Features

- Customer registration and authentication.
- AI-powered customer support chat.
- Persistent memory using Hindsight.
- Context-aware responses using Groq.
- Customer conversation history.
- Automated ticket creation and tracking.
- Ticket priority and category management.
- Admin dashboard and analytics.
- Customer feedback and ratings.
- Customer-specific memory isolation.

## 🧠 Hindsight Integration

RecallAI uses three important memory operations:

1. **Retain:** Stores useful information from customer interactions.
2. **Recall:** Retrieves relevant memories during future conversations.
3. **Reflect:** Generates higher-level insights from accumulated memories.

Each customer has an isolated memory bank.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Backend | Python, Flask |
| AI Model | Groq API |
| Memory | Hindsight |
| Database | SQLite |
| Authentication | Flask-Login |
| Analytics | Chart.js |

## 🏗️ Architecture

Customer → Flask Application → Hindsight Recall → Groq AI → Customer Response

SQLite stores structured application data, including users, tickets, messages, and feedback.

Hindsight stores relevant long-term customer context.

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd RecallAI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
FLASK_SECRET_KEY=your_secret_key
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_BASE_URL=https://api.hindsight.ai
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Never publish your API keys.

### 5. Start the application

```bash
python app.py
```

Open:

http://127.0.0.1:5000

## 🔐 Security

- Password hashing.
- CSRF protection.
- Role-based access control.
- Customer-specific memory isolation.
- Ticket ownership verification.
- Request rate limiting.
- Environment-based API credentials.

## 🌍 Impact

RecallAI aims to reduce repetitive customer support interactions and improve continuity, personalization, and customer experience.

## 📌 Project Status

Hackathon prototype under development.

## 👩‍💻 Contributors

Add your team members and their GitHub profiles here.

## 📄 License

Choose and add an appropriate open-source license before public distribution.
