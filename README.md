# AI Research Paper Intelligence & Discovery Platform

Search arXiv, upload PDFs, get structured summaries, chat with papers (RAG), compare papers, and let an AI agent write a cited literature review.

**Stack:** Python, Streamlit, LangChain, LangGraph, Gemini, FAISS, arXiv API, ReportLab

## Features
| Feature | Where it lives |
|---|---|
| A. Paper discovery (keywords, category, date filters, abstracts, authors) | `src/arxiv_search.py` |
| B. PDF analysis (summary, methodology, datasets, findings, limitations, RAG Q&A) | `src/pdf_rag.py`, `src/summarizer.py` |
| C. Research comparison (methods, results, limitations, improvements) | `src/comparison.py` |
| D. AI research agent (topic -> search -> select -> read -> cited report) | `src/research_agent.py` |
| E. Library, semantic search, BibTeX, PDF export | `src/library.py`, `src/exporter.py` |

## Setup (uv, Windows)
```powershell
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt
copy .env.example .env      # then paste your Gemini API key into .env
streamlit run app.py
```
Console version (no UI): `python cli.py`

## Project structure
```
app.py              Streamlit UI (5 pages)
cli.py              Console menu to test every feature
src/config.py       LLM, embeddings, folders, helpers
src/*.py            One module per feature
data/               Created at runtime: PDFs, FAISS indexes, library.json
```

## Notes
- Models: `gemini-3.5-flash-lite` (chat) and `gemini-embedding-001` (embeddings). Change them in `src/config.py`.
- Free Gemini keys have rate limits. If indexing a long PDF hits them, set `EMBEDDING_BACKEND=local` (see `.env.example`) to use MiniLM embeddings. Delete `data/indexes` when you switch backends.
- arXiv allows about one request every 3 seconds, so searches take a moment.
- PDF export uses built-in fonts, so symbols like Greek letters show as `?`.

## Deploy (public link)
Push to GitHub, create a Render web service from the repo (it reads `render.yaml`), and add `GOOGLE_API_KEY` as an environment variable. Render's free tier has temporary disk, so the library resets when the service restarts.
