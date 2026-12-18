#PDF RAG - load papers, build FAISS indexes and answer questions (Feature B)

import os
import json
import hashlib

from src.config import UPLOAD_DIR, INDEX_DIR, embeddings, ask_llm, parse_json

# Importing Libraries
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
_cache = {}


# ---------- Step 1: Index helpers ----------
def index_path(paper_id: str) -> str:
    return os.path.join(INDEX_DIR, paper_id)


def has_index(paper_id: str) -> bool:
    return os.path.exists(os.path.join(index_path(paper_id), "index.faiss"))


def has_full_index(paper_id: str) -> bool:
    return os.path.exists(os.path.join(index_path(paper_id), "full.flag"))


def load_pdf_chunks(pdf_path: str, paper: dict) -> list:
    pages = PyPDFLoader(pdf_path).load()
    chunks = splitter.split_documents(pages)
    for chunk in chunks:
        chunk.metadata = {"paper_id": paper["id"], "title": paper["title"], "page": chunk.metadata.get("page", 0) + 1}
    return chunks


def build_index(paper: dict, pdf_path: str | None = None) -> None:
    if pdf_path:
        docs = load_pdf_chunks(pdf_path, paper)
    else:
        text = f"{paper['title']}\n\n{paper.get('abstract', '')}"
        docs = [Document(page_content=text, metadata={"paper_id": paper["id"], "title": paper["title"], "page": 1})]

    if not docs:
        raise ValueError("No readable text found in this PDF (it may be a scanned image).")

    db = FAISS.from_documents(docs, embeddings)
    db.save_local(index_path(paper["id"]))
    if pdf_path:
        with open(os.path.join(index_path(paper["id"]), "full.flag"), "w") as f:
            f.write("full")
    _cache.pop(paper["id"], None)


def load_db(paper_id: str):
    if paper_id not in _cache:
        _cache[paper_id] = FAISS.load_local(index_path(paper_id), embeddings, allow_dangerous_deserialization=True)
    return _cache[paper_id]


def get_retriever(paper_id: str, k: int = 4):
    return load_db(paper_id).as_retriever(search_kwargs={"k": k})


def format_context(docs: list) -> str:
    return "\n\n".join(
        f"[{doc.metadata.get('title', 'Paper')} | p.{doc.metadata.get('page', '?')}]\n{doc.page_content}"
        for doc in docs
    )


# ---------- Step 2: Uploaded PDFs ----------
def extract_metadata(pdf_path: str, fallback_title: str) -> dict:
    data = {}
    try:
        first_page = PyPDFLoader(pdf_path).load()[0].page_content[:3000]
        prompt = (
            "Read the first page of this research paper and return ONLY a JSON object with the keys "
            "title (string), authors (list of strings), year (integer or null) and abstract (string).\n\n"
            f"First page:\n{first_page}"
        )
        data = parse_json(ask_llm(prompt), {})
    except Exception:
        pass

    authors = data.get("authors") if isinstance(data.get("authors"), list) else []
    year = data.get("year") if isinstance(data.get("year"), int) else None
    return {
        "title" : data.get("title") or fallback_title,
        "authors" : [str(a) for a in authors],
        "year" : year,
        "abstract" : data.get("abstract") or "",
    }


def prepare_upload(file_name: str, file_bytes: bytes) -> dict:
    paper_id = "upload-" + hashlib.sha1(file_bytes).hexdigest()[:10]
    pdf_path = os.path.join(UPLOAD_DIR, f"{paper_id}.pdf")
    meta_path = os.path.join(index_path(paper_id), "meta.json")

    if has_full_index(paper_id) and os.path.exists(meta_path):
        with open(meta_path, encoding="utf-8") as f:
            return json.load(f)

    with open(pdf_path, "wb") as f:
        f.write(file_bytes)

    meta = extract_metadata(pdf_path, os.path.splitext(file_name)[0])
    paper = {
        "id" : paper_id, "arxiv_id" : "", "title" : meta["title"], "authors" : meta["authors"],
        "abstract" : meta["abstract"], "published" : "", "year" : meta["year"], "category" : "",
        "url" : "", "pdf_url" : "", "source" : "upload",
    }
    build_index(paper, pdf_path)
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(paper, f)
    return paper


# ---------- Step 3: Question answering ----------
def answer_question(docs: list, question: str, scope: str, history: list | None = None) -> str:
    past = "\n".join(f"{role}: {text}" for role, text in (history or [])[-6:])
    prompt = (
        f"You are a careful research assistant answering questions about {scope}.\n"
        "Use only the context below. If the answer is not in the context, say that it is not covered.\n\n"
        f"Conversation so far:\n{past or 'None'}\n\n"
        f"Context:\n{format_context(docs)}\n\n"
        f"Question: {question}\n\n"
        "Mention the paper title and page like (Title, p. 4) when you use the context. "
        "Give a clear, friendly, and precise answer."
    )
    return ask_llm(prompt)


def ask_paper(paper_id: str, title: str, question: str, history: list | None = None) -> dict:
    docs = get_retriever(paper_id).invoke(question)
    answer = answer_question(docs, question, f"the paper '{title}'", history)
    return {"answer": answer, "pages": sorted({doc.metadata.get("page") for doc in docs})}
