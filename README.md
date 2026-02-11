# Polyglot-RAG Assistant 🤖📚

A privacy-first, local-first RAG assistant for **Python**, **Java**, and **JavaScript** documentation.
Built with **LangGraph**, **ChromaDB**, **FastAPI**, and **Streamlit**.

## ✨ Features
- **Smart Routing**: Automatically detects query language (Python vs Java vs JS).
- **Self-Refining Agent**: Drafts, critiques, and refines answers for accuracy.
- **Local Vectors**: Uses `ChromaDB` with local embeddings (no external vector API costs).
- **Streaming UI**: Real-time progress updates ("Thinking...", "Searching...", "Refining").
- **Observability**: Full tracing support via LangSmith.

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (Recommended) or pip
- OpenRouter API Key (for LLM)

### 2. Installation
```bash
# Clone the repository
git clone https://github.com/yourusername/polyglot-rag.git
cd polyglot-rag

# Create virtual environment & install dependencies
uv venv
uv pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root directory:
```env
OPENROUTER_API_KEY=sk-or-your-key-here
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your-langsmith-key  # Optional
```

### 4. Ingest Data (Mandatory)
Since the vector database is not committed to Git (to save space), you must build it locally:
1.  Ensure your documentation files are in `data/sources/{python,java,javascript}`.
2.  Run the ingestion script:
    ```bash
    uv run scripts/ingest_files.py
    ```
*Note: This generates embeddings locally (using CPU) and stores them in `data/chromadb`. It may take 5-10 minutes.*

### 5. Run the Application
Start the backend and frontend in separate terminals:

**Backend (API):**
```bash
uv run uvicorn backend.main:app --reload --port 8000
```

**Frontend (UI):**
```bash
uv run streamlit run frontend/app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

## 📂 Project Structure
```
├── backend/
│   ├── agent_logic.py    # LangGraph agent & tools
│   ├── main.py           # FastAPI entrypoint
│   ├── vector_store.py   # ChromaDB wrapper
│   ├── prompts/          # POML prompt templates
├── frontend/
│   ├── app.py            # Streamlit UI
├── data/
│   ├── sources/          # Raw PDF/TXT files
│   ├── chromadb/         # Local vector database (Git-ignored)
├── scripts/
│   ├── ingest_files.py   # Ingestion script
└── requirements.txt
```

## 🛠️ Tech Stack
- **LLM**: Claude 3.5 Sonnet (via OpenRouter)
- **Agent Framework**: LangGraph
- **Vector DB**: ChromaDB (Local)
- **Backend**: FastAPI
- **Frontend**: Streamlit
