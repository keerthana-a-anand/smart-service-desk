# Smart Service Desk — RAG-Based Agentic AI Smart Service Desk

A full-stack AI-powered customer support portal with automated ticket classification, department-based routing, agent workload management, and a RAG chatbot backed by a private knowledge base.

---

## Features

### AI Layer

* **Automatic ticket classification** — LLaMA 3 (70B) assigns priority (low / medium / high) based on natural language understanding. Queue (IT / HR / Finance / Facilities) is assigned instantly via keyword rules with LLM fallback
* **Document summarisation** — uploaded attachments are summarised by LLaMA 3.1-8B so agents see key points without opening the file
* **RAG chatbot** — semantic search over a private knowledge base using SentenceTransformers embeddings + ChromaDB vector store + Groq LLM for grounded answer generation
* **Conversation memory** — chatbot retains the last 10 exchanges for context-aware multi-turn responses
* **Ticket suggestion** — when no KB match is found, the chatbot prompts the user to raise a support ticket instead of hallucinating

### Ticketing System

* Three user roles: **Customer**, **Agent**, **Admin**
* Department-based agent routing — IT tickets go to IT agents, HR tickets to HR agents, etc.
* Workload balancing — agents capped at 30 active tickets, overflow redistributed automatically
* Ticket ownership — agents can only view and respond to tickets assigned to them
* Full conversation thread per ticket with file attachment support

### Admin Panel

* Manage agents (create, edit, reset password, assign department)
* Manage customers (view, edit, toggle active)
* Knowledge base document management (upload, index, delete)
* FAQ management
* Analytics dashboard with ticket volume, priority distribution, queue breakdown, and per-agent performance

---

## Tech Stack

| Layer         | Technology                                                     |
| ------------- | -------------------------------------------------------------- |
| Backend       | FastAPI, SQLAlchemy (async), SQLite, Alembic, Pydantic v2      |
| Frontend      | React 18, React Router v6, Axios, Recharts, Lucide React, Vite |
| Auth          | JWT (python-jose), bcrypt                                      |
| LLM Inference | Groq API — LLaMA 3 70B + LLaMA 3.1 8B Instant                  |
| Embeddings    | SentenceTransformers (all-MiniLM-L6-v2) — runs locally         |
| Vector Store  | ChromaDB (local persistent)                                    |
| Logging       | structlog                                                      |



### Prerequisites

* Python 3.11+
* Node.js 18+
* Groq API key — free at https://console.groq.com

### Backend Setup

```bash
git clone https://github.com/YOUR_USERNAME/smart-service-desk.git
cd smart-service-desk/support-portal

python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Add GROQ_API_KEY

alembic upgrade head
python seed.py

uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd support-portal-frontend
npm install
npm run dev
```

---

## Environment Variables

```env
APP_ENV=development
DEBUG=false
DATABASE_URL=sqlite+aiosqlite:///./support.db
JWT_SECRET_KEY=your-secret-key
ADMIN_EMAIL=admin@support.com
ADMIN_PASSWORD=Admin@123
GROQ_API_KEY=your_key_here
CORS_ORIGINS=http://localhost:5173
```

---
## AI Pipeline

### Ticket Classification
```
Subject + Description
        ↓
Queue: keyword rules (IT / HR / Finance / Facilities) — instant, no API call
        ↓
Priority: Groq llama3-70b, temperature=0 → {"priority": "high"}
        ↓
Fallback: keyword rules if API unavailable
```

### RAG Chatbot
```
User question
     ↓
SentenceTransformers → 384-dim vector
     ↓
ChromaDB similarity search → top 4 chunks
     ↓
Filter: distance < 0.8 threshold
     ↓
Found? → Groq llama-3.1-8b + conversation history → grounded answer
No match? → Suggest raising a support ticket
```

---

## Key Design Decisions

- **RAG over fine-tuning** — new documents indexed in seconds, no GPU or retraining required
- **Groq over OpenAI** — LPU hardware for speed, open-source LLaMA models, free tier
- **Local embeddings** — SentenceTransformers runs on CPU, zero API cost, no internet dependency after first download
- **ChromaDB over Pinecone** — local persistence, zero cost, sufficient for demo scale
- **Two LLM models** — 70B for accurate classification, 8B-instant for low-latency chatbot responses
- **Async FastAPI** — non-blocking I/O handles concurrent LLM API calls without blocking
- **Background task with own session** — KB indexing never blocks the HTTP response; uses independent DB session to avoid lifecycle conflicts

---