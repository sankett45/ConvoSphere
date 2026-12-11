# 🎙️ ConvoSphere

**AI-powered conversation intelligence.** Upload a meeting or call recording and ConvoSphere transcribes it, indexes it for semantic search, and lets you summarize it, analyze sentiment, extract action items and ask questions, all from one dashboard.

🌐 **Live demo:** [convo-sphere-seven.vercel.app](https://convo-sphere-seven.vercel.app/)

> The backend runs on a free Render instance that sleeps when idle. The **first request after ~15 minutes can take 30–60 seconds** while it wakes up.

---

## 📸 Screenshots

### Main window
![Main window](mainwindow.png)

### Upload audio
![Audio upload](audio.png)

### Transcript and analysis results
![Audio result](audioresult.png)

---

## ✨ Features

| Feature | What it does |
|---|---|
| **Speech-to-text** | Transcribes MP3, WAV, M4A, FLAC and OGG files with Whisper large-v3-turbo (hosted on Groq). |
| **Semantic search (RAG)** | Splits transcripts into chunks, embeds them and stores them in FAISS for retrieval. |
| **Summarization** | Full summary, bullet points, or a business-focused contextual summary. |
| **Sentiment analysis** | Overall, per speaker, per topic, issue detection and satisfaction analysis. |
| **Action items** | Tasks, decisions only, deadlines only, or risks and blockers. |
| **Conversational Q&A** | Ask natural-language questions about a recording. |
| **Persistent workspace** | Your transcript and analysis stay on screen across tabs and reloads (browser local storage). |
| **Transcript tools** | Collapse or expand long transcripts, copy, and download as `.txt`. |

---

## 🛠️ Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite 5, Tailwind CSS 3, Axios, React Icons |
| Backend | Python 3.11, FastAPI, Uvicorn, Pydantic Settings |
| Speech-to-text | Groq API, `whisper-large-v3-turbo` |
| LLM | Groq API, `openai/gpt-oss-120b` |
| Embeddings | Google Gemini API, `gemini-embedding-001` (768 dimensions) |
| Vector database | FAISS (`IndexFlatL2`, persisted to disk) |
| Hosting | Vercel (frontend), Render (backend) |

No models run locally. Transcription, embeddings and LLM calls all go through hosted APIs, so the backend is small enough for a 512 MB free instance.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    U([User]) --> FE[React + Vite<br/>Vercel]
    FE -->|REST / JSON| API[FastAPI<br/>Render]

    subgraph Processing
        API --> T[Transcriber<br/>Groq Whisper]
        T --> C[Chunker<br/>sentence-based]
        C --> E[Embedder<br/>Gemini embeddings]
        E --> V[(FAISS index)]
    end

    subgraph Analysis
        API --> R[Retriever]
        R --> V
        API --> L[LLM client<br/>Groq gpt-oss-120b]
        R --> L
    end
```

**Pipeline for an uploaded recording**

1. The React app sends the audio file to `POST /process-audio-file`.
2. FastAPI saves it and Groq Whisper returns the transcript.
3. The transcript is chunked by sentences (≈500 characters, 100 overlap).
4. Gemini creates a 768-dimensional embedding for each chunk.
5. Vectors and metadata are stored in FAISS and saved to disk.
6. Summaries, sentiment and action items send the transcript to the LLM. Q&A either uses the transcript directly or retrieves the most relevant chunks from FAISS first.

---

## 🚀 Run it locally

### Prerequisites

- Python 3.11+
- Node.js 18+
- A free [Groq API key](https://console.groq.com)
- A free [Gemini API key](https://aistudio.google.com)

### 1. Clone

```bash
git clone https://github.com/<your-username>/convosphere.git
cd convosphere
```

### 2. Backend

```powershell
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env      # then add your API keys
$env:PYTHONPATH="."
python -m uvicorn src.api.main:app --port 8000 --reload
```

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env             # then add your API keys
PYTHONPATH=. python -m uvicorn src.api.main:app --port 8000 --reload
```

Open `http://localhost:8000/docs` for the interactive API docs and `http://localhost:8000/health` to check status.

### 3. Frontend

```bash
cd frontend
cp .env.example .env             # Windows: Copy-Item .env.example .env
npm install
npm run dev
```

Open `http://localhost:3000`.

---

## ⚙️ Configuration

### Backend (`.env`)

| Variable | Example | Purpose |
|---|---|---|
| `LLM_PROVIDER` | `groq` | LLM provider (`groq`, `openai` or `gemini`) |
| `GROQ_API_KEY` | `gsk_...` | Groq key (LLM and Whisper) |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Chat model |
| `GROQ_WHISPER_MODEL` | `whisper-large-v3-turbo` | Speech-to-text model |
| `GEMINI_API_KEY` | `AIza...` | Gemini key (embeddings) |
| `EMBEDDING_MODEL` | `gemini-embedding-001` | Embedding model |
| `EMBEDDING_DIMENSION` | `768` | Vector size |
| `CORS_ORIGINS` | `http://localhost:3000` | Comma-separated allowed frontend origins (no trailing slash) |
| `MAX_UPLOAD_MB` | `25` | Maximum audio upload size |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | `500` / `100` | Chunking settings |
| `RETRIEVAL_TOP_K` | `5` | Chunks retrieved per query |
| `SIMILARITY_THRESHOLD` | `0.4` | Minimum similarity for retrieved chunks |
| `DEBUG`, `API_RELOAD` | `False` in production | Development helpers |

### Frontend (`frontend/.env`)

| Variable | Example | Purpose |
|---|---|---|
| `VITE_API_URL` | `http://localhost:8000` | Backend base URL, no trailing slash. It is baked in at build time, so redeploy after changing it. |

---

## 🔌 API reference

Interactive docs are available at `/docs` on the backend.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check and provider info |
| POST | `/upload` | Upload an audio file |
| POST | `/transcribe` | Transcribe an uploaded file by path |
| POST | `/process-audio-file` | Upload, transcribe, chunk, embed and index in one call |
| POST | `/process-conversation` | Same pipeline for a file already on the server |
| POST | `/retrieve` | Semantic search over indexed chunks |
| POST | `/summarize` | `full`, `bullet_points` or `contextual` |
| POST | `/sentiment` | `overall`, `by_speaker`, `by_topic`, `issues`, `satisfaction` |
| POST | `/action-items` | `full`, `decisions_only`, `deadlines_only`, `risks_only` |
| POST | `/qa` | Answer a question (optionally with supplied context) |
| POST | `/search-explain` | Search and explain results |
| POST | `/analyze` | Summary, sentiment, actions, themes and risks in one call |
| GET | `/vector-store/stats` | Index statistics |
| POST | `/vector-store/clear` | Clear the index |

**Example**

```bash
curl -X POST "http://localhost:8000/summarize" \
  -H "Content-Type: application/json" \
  -d '{"text": "Customer: My order has not arrived. Agent: I will check tracking and update you by Friday.", "type": "bullet_points"}'
```

---

## ☁️ Deployment (free tier)

### Backend on Render

| Setting | Value |
|---|---|
| Runtime | Python 3 |
| Build command | `pip install -r requirements.txt` |
| Start command | `uvicorn src.api.main:app --host 0.0.0.0 --port $PORT` |
| Instance type | Free |

Environment variables: `PYTHON_VERSION`, `LLM_PROVIDER=groq`, `GROQ_API_KEY`, `GROQ_MODEL=openai/gpt-oss-120b`, `GEMINI_API_KEY`, `DEBUG=False`, `API_RELOAD=False`, `ENVIRONMENT=production`, and `CORS_ORIGINS=https://convo-sphere-seven.vercel.app`.

### Frontend on Vercel

| Setting | Value |
|---|---|
| Root directory | `frontend` |
| Framework preset | Vite |
| Build command | `npm run build` |
| Output directory | `dist` |
| Environment variable | `VITE_API_URL` = your Render URL |

### Free-tier limits to know about

- **Cold starts:** the Render instance sleeps after about 15 minutes without traffic.
- **Ephemeral storage:** uploads and the FAISS index are wiped when the instance restarts. The Transcribe page still works because it sends the transcript with each request, but RAG search on the standalone Q&A page needs the recording re-indexed.
- **Audio size:** 25 MB per file on Groq's free tier.
- **Token limits:** Groq's free tier caps tokens per minute, so very long transcripts can return a `413` or `429`. Try a shorter recording or a higher plan.
- Free-tier limits and model availability change. Check the provider dashboards before relying on them.

---

## 📁 Project structure

```
convosphere/
├── config.py                  # Settings (pydantic-settings, reads .env)
├── requirements.txt           # Backend dependencies
├── .env.example               # Environment template
├── mainwindow.png             # Screenshots used in this README
├── audio.png
├── audioresult.png
├── src/
│   ├── api/
│   │   ├── main.py            # FastAPI app and endpoints
│   │   └── models.py          # Request and response schemas
│   ├── core/
│   │   ├── transcriber.py     # Groq Whisper transcription
│   │   ├── chunker.py         # Text chunking
│   │   └── embedder.py        # Gemini embeddings
│   ├── rag/
│   │   ├── vector_store.py    # FAISS index and metadata
│   │   └── retriever.py       # Retrieval, formatting, MMR reranking
│   └── analysis/
│       ├── llm_client.py      # Groq / OpenAI / Gemini client
│       ├── summarizer.py
│       ├── sentiment.py
│       ├── action_items.py
│       └── qa.py
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       ├── components/        # Header, Sidebar, StatusCard
│       ├── pages/             # Dashboard, Transcriber, Summarizer,
│       │                      # SentimentAnalyzer, ActionItems, QA, Settings
│       └── services/api.js    # Axios API client
└── examples/demo.py
```

---

## 🧰 Troubleshooting

| Problem | Fix |
|---|---|
| First request is very slow | The free Render instance is waking up. Wait about a minute and retry. |
| `404 model_not_found` from Groq | The model was retired. Pick a current one from the Groq console and update `GROQ_MODEL`. |
| `GEMINI_API_KEY is required` | Add the key to `.env` (or Render), then fully restart the server. Editing `.env` does not trigger `--reload`. |
| `Missing credentials` error | `GROQ_API_KEY` is missing or `LLM_PROVIDER` is not `groq`. |
| `413 File too large` | Audio is over `MAX_UPLOAD_MB` (25 MB on the free Groq tier). |
| CORS error in the browser | Set `CORS_ORIGINS` on the backend to your exact frontend URL, with no trailing slash. |
| Frontend still calls `localhost` | Set `VITE_API_URL` in Vercel and redeploy. |
| Q&A finds nothing after a while | The index was reset by a restart. Re-upload and index the recording. |

---

## 🔐 Security notes

- Never commit `.env`. API keys belong in environment variables or your host's secrets panel.
- Restrict `CORS_ORIGINS` to your frontend URL in production.
- Rotate any key that has ever been committed or shared.

---

## 🗺️ Roadmap

- Durable vector storage so the index survives restarts
- Speaker diarization
- Authentication and per-user workspaces
- Streaming and long-audio chunking beyond the 25 MB limit

---

## 📄 License

Provided as-is for educational use. Add a `LICENSE` file if you want to specify terms.

---

<p align="center">Built with FastAPI, React, Groq and Gemini.</p>
