# ANSAR RAG

A local-first RAG application with document ingestion, hybrid retrieval,
tenant metadata, source citations, insufficient-evidence handling, and an
optional OpenAI-compatible language model.

## Run

```powershell
C:\ANSAR\.venv\Scripts\streamlit.exe run C:\ANSAR\src\ansar\app.py
```

Open `http://localhost:8501`.

Optional environment variables:

- `OPENAI_API_KEY`: Enables answer generation through OpenAI.
- `OPENAI_MODEL`: Defaults to `gpt-4o-mini`.
- `OPENAI_BASE_URL`: Optional OpenAI-compatible API endpoint.

Without an API key, ANSAR returns a traceable extractive answer assembled
from retrieved evidence.