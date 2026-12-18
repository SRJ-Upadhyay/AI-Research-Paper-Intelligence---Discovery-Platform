#Comparison - compare two or more papers side by side (Feature C)

from typing import TypedDict, Annotated

from src.config import ask_llm
from src.pdf_rag import get_retriever, format_context

# Importing Libraries
from langgraph.graph import StateGraph, START, END


# ---------- Step 1: State ----------
def merge_dicts(old: dict, new: dict) -> dict:
    return {**old, **new}


class CompareState(TypedDict):
    papers : list
    retrievers : dict
    sections : Annotated[dict, merge_dicts]
    report : str


# ---------- Step 2: Nodes ----------
def papers_context(state: CompareState, query: str) -> str:
    blocks = []
    for number, paper in enumerate(state["papers"], start=1):
        docs = state["retrievers"][paper["id"]].invoke(query)
        blocks.append(f"### Paper {number}: {paper['title']}\n{format_context(docs)}")
    return "\n\n".join(blocks)


def compare_aspect(state: CompareState, name: str, query: str, instruction: str) -> dict:
    prompt = (
        f"You are comparing {len(state['papers'])} research papers.\n"
        f"{instruction}\n\n"
        f"{papers_context(state, query)}\n\n"
        "Use only the context above and call the papers Paper 1, Paper 2 and so on. "
        "Use short bullet points and write 'not stated' when the context does not cover something. "
        "Give a clear, friendly, and precise answer."
    )
    return {"sections": {name: ask_llm(prompt)}}


def methodology_node(state: CompareState) -> dict:
    return compare_aspect(state, "methodology", "proposed method approach model architecture algorithm",
                          "Identify the differences in methodology: approach, model design, training and assumptions.")


def results_node(state: CompareState) -> dict:
    return compare_aspect(state, "results", "experimental results accuracy metrics benchmark performance table",
                          "Compare the experimental results: datasets, metrics and numbers. "
                          "Start with a small Markdown table (one row per paper), then add bullet points.")


def limitations_node(state: CompareState) -> dict:
    return compare_aspect(state, "limitations", "limitations future work weakness drawback improvement",
                          "Identify the limitations of each paper and suggest potential improvements, "
                          "including ideas that combine strengths from different papers.")


def report_node(state: CompareState) -> dict:
    papers = "\n".join(f"- **Paper {n}:** {p['title']}" for n, p in enumerate(state["papers"], start=1))
    sections = state["sections"]
    report = (
        f"# Paper Comparison\n\n{papers}\n\n"
        f"## Methodology Differences\n\n{sections['methodology']}\n\n"
        f"## Experimental Results\n\n{sections['results']}\n\n"
        f"## Limitations and Potential Improvements\n\n{sections['limitations']}\n"
    )
    return {"report": report}


# ---------- Step 3: Graph ----------
builder = StateGraph(CompareState)

builder.add_node("methodology", methodology_node)
builder.add_node("results", results_node)
builder.add_node("limitations", limitations_node)
builder.add_node("report", report_node)

builder.add_edge(START, "methodology")
builder.add_edge(START, "results")
builder.add_edge(START, "limitations")

builder.add_edge("methodology", "report")
builder.add_edge("results", "report")
builder.add_edge("limitations", "report")
builder.add_edge("report", END)

app = builder.compile()


def compare_papers(papers: list) -> str:
    if len(papers) < 2:
        raise ValueError("Pick at least two papers to compare.")
    retrievers = {paper["id"]: get_retriever(paper["id"]) for paper in papers}
    result = app.invoke({"papers": papers, "retrievers": retrievers, "sections": {}, "report": ""})
    return result["report"]
