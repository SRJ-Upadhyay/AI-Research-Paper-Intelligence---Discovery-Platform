#Library - personal paper library with semantic search (Feature E)

import os
import json
import shutil
from datetime import datetime

from src.config import LIBRARY_FILE, UPLOAD_DIR, embeddings
from src.arxiv_search import download_pdf
from src.pdf_rag import build_index, has_index, has_full_index, index_path, load_db, answer_question


# ---------- Step 1: Library file ----------
def load_library() -> list:
    if not os.path.exists(LIBRARY_FILE):
        return []
    try:
        with open(LIBRARY_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def write_library(papers: list) -> None:
    with open(LIBRARY_FILE, "w", encoding="utf-8") as f:
        json.dump(papers, f, indent=2, ensure_ascii=False)


def save_paper(paper: dict) -> str:
    papers = load_library()
    if any(p["id"] == paper["id"] for p in papers):
        return "Already in your library."

    if not has_index(paper["id"]):
        build_index(paper)

    papers.append({**paper, "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M")})
    write_library(papers)
    return "Saved to your library."


def remove_paper(paper_id: str) -> None:
    write_library([p for p in load_library() if p["id"] != paper_id])
    shutil.rmtree(index_path(paper_id), ignore_errors=True)
    pdf_path = os.path.join(UPLOAD_DIR, f"{paper_id}.pdf")
    if os.path.exists(pdf_path):
        os.remove(pdf_path)


def ensure_full_index(paper: dict) -> None:
    if has_full_index(paper["id"]):
        return
    build_index(paper, download_pdf(paper))


# ---------- Step 2: Semantic search ----------
def search_chunks(query: str, per_paper: int = 3) -> list:
    vector = embeddings.embed_query(query)
    hits = []
    for paper in load_library():
        if has_index(paper["id"]):
            hits += load_db(paper["id"]).similarity_search_with_score_by_vector(vector, k=per_paper)
    return sorted(hits, key=lambda hit: hit[1])


def semantic_search(query: str, k: int = 8) -> list:
    best = {}
    for doc, score in search_chunks(query):
        best.setdefault(doc.metadata["paper_id"], {
            "paper_id" : doc.metadata["paper_id"], "title" : doc.metadata["title"],
            "page" : doc.metadata["page"], "text" : doc.page_content, "score" : float(score),
        })
    return list(best.values())[:k]


def ask_library(question: str, k: int = 6) -> dict:
    docs = [doc for doc, score in search_chunks(question)[:k]]
    answer = answer_question(docs, question, "the user's saved research papers")
    return {"answer": answer, "papers": sorted({doc.metadata["title"] for doc in docs})}
