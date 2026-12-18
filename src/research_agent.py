#Research Agent - topic -> search -> select -> read -> cited report (Feature D)

import operator
from typing import TypedDict, Annotated

from src.config import ask_llm, parse_json
from src.arxiv_search import search_papers, download_pdf
from src.exporter import format_reference

# Importing Libraries
from langchain_community.document_loaders import PyPDFLoader
from langgraph.graph import StateGraph, START, END


# ---------- Step 1: State ----------
class AgentState(TypedDict):
    topic : str
    max_papers : int
    queries : list
    candidates : list
    selected : list
    notes : list
    report : str
    log : Annotated[list, operator.add]


# ---------- Step 2: Nodes ----------
def plan_node(state: AgentState) -> dict:
    prompt = (
        f"Research topic: {state['topic']}\n"
        "Write 2 short arXiv search queries (2-5 keywords each) that cover this topic from different angles. "
        "Return ONLY a JSON list of strings."
    )
    extra = [q for q in parse_json(ask_llm(prompt), []) if isinstance(q, str)][:2]
    queries = [state["topic"]] + extra
    return {"queries": queries, "log": [f"🧭 Planned {len(queries)} searches: " + " | ".join(queries)]}


def search_node(state: AgentState) -> dict:
    seen, candidates, log = set(), [], []
    for query in state["queries"]:
        try:
            results = search_papers(query, max_results=8)
        except Exception as error:
            log.append(f"⚠️ Search failed for '{query}': {error}")
            continue
        for paper in results:
            if paper["id"] not in seen:
                seen.add(paper["id"])
                candidates.append(paper)
    log.append(f"🔎 Found {len(candidates)} candidate papers")
    return {"candidates": candidates, "log": log}


def select_node(state: AgentState) -> dict:
    candidates, wanted = state["candidates"], state["max_papers"]
    if not candidates:
        return {"selected": [], "log": ["⚠️ No papers found for this topic"]}

    listing = "\n".join(f"{i}. {p['title']} ({p['year']}) - {p['abstract'][:300]}" for i, p in enumerate(candidates))
    prompt = (
        f"Research topic: {state['topic']}\n\nCandidate papers:\n{listing}\n\n"
        f"Pick the {wanted} papers that are most relevant and complementary for a literature review. "
        "Return ONLY a JSON list of paper numbers, for example [0, 3, 5]."
    )
    picks = [i for i in parse_json(ask_llm(prompt), []) if isinstance(i, int) and 0 <= i < len(candidates)]
    picks = list(dict.fromkeys(picks))[:wanted] or list(range(min(wanted, len(candidates))))
    selected = [candidates[i] for i in picks]
    return {"selected": selected, "log": [f"✅ Selected {len(selected)} papers"]}


def read_node(state: AgentState) -> dict:
    notes, log = [], []
    for number, paper in enumerate(state["selected"], start=1):
        text, source = paper["abstract"], "abstract only"
        try:
            pages = PyPDFLoader(download_pdf(paper)).load()[:4]
            text = "\n".join(page.page_content for page in pages)[:7000]
            source = "first pages of the PDF"
        except Exception:
            pass

        prompt = (
            f"Paper: {paper['title']}\n\nText:\n{text}\n\n"
            "Write a research note of 4-5 sentences covering the problem, the method, the main results "
            "(with numbers if given) and one limitation. Use only this text."
        )
        notes.append({"number": number, "title": paper["title"], "note": ask_llm(prompt)})
        log.append(f"📖 Read [{number}] {paper['title']} ({source})")
    return {"notes": notes, "log": log}


def write_node(state: AgentState) -> dict:
    if not state["notes"]:
        report = f"# Research Report: {state['topic']}\n\nNo relevant papers were found. Try a broader topic."
        return {"report": report, "log": ["⚠️ Nothing to write about"]}

    notes = "\n\n".join(f"[{n['number']}] {n['title']}\n{n['note']}" for n in state["notes"])
    prompt = (
        f"You are writing a short literature review on: {state['topic']}\n\n"
        f"Research notes (cite them as [1], [2], ...):\n{notes}\n\n"
        "Write a consolidated report in Markdown with these sections: ## Overview, ## Key Findings, "
        "## Methods Compared, ## Limitations and Open Problems, ## Conclusion. "
        "Cite sources inline with the bracket numbers, never invent a source or a number, "
        "and do not write a reference list (it is added automatically). "
        "Give a clear, friendly, and precise report."
    )
    references = "\n\n".join(format_reference(n, p) for n, p in enumerate(state["selected"], start=1))
    report = f"# Research Report: {state['topic']}\n\n{ask_llm(prompt)}\n\n## References\n\n{references}\n"
    return {"report": report, "log": ["✍️ Report written"]}


# ---------- Step 3: Graph ----------
builder = StateGraph(AgentState)

builder.add_node("plan", plan_node)
builder.add_node("search", search_node)
builder.add_node("select", select_node)
builder.add_node("read", read_node)
builder.add_node("write", write_node)

builder.add_edge(START, "plan")
builder.add_edge("plan", "search")
builder.add_edge("search", "select")
builder.add_edge("select", "read")
builder.add_edge("read", "write")
builder.add_edge("write", END)

app = builder.compile()

AGENT_STEPS = [
    ("plan", "Planning searches"),
    ("search", "Searching arXiv"),
    ("select", "Selecting papers"),
    ("read", "Reading papers"),
    ("write", "Writing the report"),
]


def stream_research(topic: str, max_papers: int = 5):
    initial_state = {"topic": topic, "max_papers": max_papers, "queries": [], "candidates": [],
                     "selected": [], "notes": [], "report": "", "log": []}
    for update in app.stream(initial_state, stream_mode="updates"):
        for node, values in update.items():
            yield node, values
