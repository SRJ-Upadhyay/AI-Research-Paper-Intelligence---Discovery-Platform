#arXiv search - paper discovery and PDF download (Feature A)

import os
import re
import arxiv
import requests
from datetime import date

from src.config import UPLOAD_DIR

# 📚Filters shown in the UI
CATEGORIES = {
    "All categories" : None,
    "Artificial Intelligence (cs.AI)" : "cs.AI",
    "Machine Learning (cs.LG)" : "cs.LG",
    "Computation and Language (cs.CL)" : "cs.CL",
    "Computer Vision (cs.CV)" : "cs.CV",
    "Information Retrieval (cs.IR)" : "cs.IR",
    "Robotics (cs.RO)" : "cs.RO",
    "Neural and Evolutionary (cs.NE)" : "cs.NE",
    "Statistics - Machine Learning (stat.ML)" : "stat.ML",
}

SORTS = {
    "Relevance" : arxiv.SortCriterion.Relevance,
    "Newest first" : arxiv.SortCriterion.SubmittedDate,
    "Recently updated" : arxiv.SortCriterion.LastUpdatedDate,
}

client = arxiv.Client(page_size=25, delay_seconds=3.0, num_retries=3)


def build_query(topic: str, category: str | None = None, start: date | None = None, end: date | None = None) -> str:
    parts = [f"all:{word}" for word in topic.replace('"', " ").split()]
    if category:
        parts.append(f"cat:{category}")
    if start and end:
        parts.append(f"submittedDate:[{start:%Y%m%d}0000 TO {end:%Y%m%d}2359]")
    return " AND ".join(parts)


def to_paper(result) -> dict:
    arxiv_id = re.sub(r"v\d+$", "", result.get_short_id())
    return {
        "id" : arxiv_id.replace("/", "_"),
        "arxiv_id" : arxiv_id,
        "title" : " ".join(result.title.split()),
        "authors" : [author.name for author in result.authors],
        "abstract" : " ".join(result.summary.split()),
        "published" : result.published.strftime("%Y-%m-%d"),
        "year" : result.published.year,
        "category" : result.primary_category,
        "url" : f"https://arxiv.org/abs/{arxiv_id}",
        "pdf_url" : f"https://arxiv.org/pdf/{arxiv_id}.pdf",
        "source" : "arxiv",
    }


def search_papers(topic: str, max_results: int = 10, category: str | None = None,
                  start: date | None = None, end: date | None = None, sort: str = "Relevance") -> list:
    search = arxiv.Search(
        query=build_query(topic, category, start, end),
        max_results=max_results,
        sort_by=SORTS[sort],
        sort_order=arxiv.SortOrder.Descending,
    )
    return [to_paper(result) for result in client.results(search)]


def download_pdf(paper: dict) -> str:
    path = os.path.join(UPLOAD_DIR, f"{paper['id']}.pdf")
    if os.path.exists(path):
        return path

    response = requests.get(paper["pdf_url"], timeout=90, headers={"User-Agent": "research-paper-platform/1.0"})
    response.raise_for_status()
    if not response.content.startswith(b"%PDF"):
        raise ValueError("arXiv did not return a PDF for this paper.")

    with open(path, "wb") as f:
        f.write(response.content)
    return path
