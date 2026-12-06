# ANSAR 6 · Week 6 Adaptation Lab

A dependency-free, local web app for the Week 6 training project. Learners can:

- Compare prompt-only and RAG workflows on the same fictional help-desk cases.
- Inspect local lexical retrieval and validate whether cited source IDs were retrieved.
- Prepare instruction/response examples and export them as JSONL for a separate PEFT run.
- Estimate LoRA trainable parameters using an explicitly approximate projection-layer formula.
- Record human-scored quality, evidence, format, latency, cost, and safety results across test cases.
- Export the comparison report for the Week 6 project write-up.

## Run locally

Requires Python 3.15 or newer and `uv`:

```powershell
uv run ansar-6
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765) in a browser. Stop the server with `Ctrl+C`.

The app binds to localhost by default. Change the port if needed:

```powershell
uv run ansar-6 --port 9000
```

## Publish a public demo with Render

The repository includes a Render Blueprint in `render.yaml`. To publish it:

1. Push this project to a GitHub repository you control. The current workspace has no Git remote configured.
2. In Render, choose **New → Blueprint**, connect that repository, and select `render.yaml`.
3. Review the service settings and choose **Apply**. Render will build the Python app and provide its public `*.onrender.com` URL.
4. Open the Render service's **Logs** if the build fails. The Blueprint selects Python 3.15.2 to match `.python-version` and `pyproject.toml`.

The service binds to Render's `PORT` on `0.0.0.0`; local runs continue to bind to `127.0.0.1`. The browser progress remains in each learner's local browser, not in a shared database.

**Public-demo limitations:** this is a teaching demo, not a production service. Anyone with the URL can use its stateless endpoints, and it has no login, abuse controls, or server-side user isolation. Do not enter private data, secrets, or real account information. Do not deploy it for sensitive or business-critical use without adding appropriate authentication, rate limiting, monitoring, and a production-grade server.

## Important scope

This is an **offline training sandbox**, not an LLM runtime. It does not generate model responses, download models, train or load LoRA adapters, or call external APIs. Paste outputs from your authorized model/notebook runs into the evaluation worksheet. The RAG example performs simple token-overlap retrieval over the included fictional documents; it is not an embedding-based production retriever. The LoRA parameter figure is an estimate, not a model-specific count.

Experiment state is saved in this browser's local storage. Do not enter real passwords, secrets, or personal data. The included policies and examples are fictional.

## Tests

Run the standard-library tests with Python 3.15:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

The HTTP API also exposes `/api/health`, `/api/lab-data`, `/api/retrieve`, `/api/prompt`, `/api/estimate`, and `/api/export-sft` for the local UI.