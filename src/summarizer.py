#Summarizer - structured paper summary using parallel LangGraph nodes (Feature B)

from typing import TypedDict, Annotated

from src.config import ask_llm
from src.pdf_rag import get_retriever, format_context

# Importing Libraries
from langgraph.graph import StateGraph, START, END


# ---------- Step 1: State ----------
def merge_dicts(old: dict, new: dict) -> dict:
    return {**old, **new}


class SummaryState(TypedDict):
    title : str
    retriever : object
    sections : Annotated[dict, merge_dicts]
    tldr : str


# ---------- Step 2: Nodes ----------
def extract_section(state: SummaryState, name: str, query: str, instruction: str) -> dict:
    docs = state["retriever"].invoke(query)
    prompt = (
        f"You are reading the research paper '{state['title']}'.\n"
        f"{instruction}\n\n"
        f"Context from the paper:\n{format_context(docs)}\n\n"
        "Use only this context. If the paper does not say, write 'Not stated in the paper.' "
        "Answer in 3-5 short bullet points."
    )
    return {"sections": {name: ask_llm(prompt)}}


def methodology_node(state: SummaryState) -> dict:
    return extract_section(state, "methodology", "proposed method approach model architecture algorithm",
                           "Explain the methodology: the proposed approach, model or algorithm and how it works.")


def datasets_node(state: SummaryState) -> dict:
    return extract_section(state, "datasets", "dataset benchmark data corpus training evaluation split",
                           "List the datasets and benchmarks used and how the experiments were set up.")


def findings_node(state: SummaryState) -> dict:
    return extract_section(state, "findings", "results accuracy performance improvement outperforms conclusion",
                           "Summarize the main findings and results, with numbers when they are given.")


def limitations_node(state: SummaryState) -> dict:
    return extract_section(state, "limitations", "limitations future work weakness failure cases drawback",
                           "List the limitations, weaknesses and future work mentioned or implied by the authors.")


def tldr_node(state: SummaryState) -> dict:
    notes = "\n\n".join(f"{name.title()}:\n{text}" for name, text in state["sections"].items())
    prompt = (
        f"Paper: {state['title']}\n\n{notes}\n\n"
        "Write a TL;DR of this paper in 3 sentences for a busy student. Give a clear, friendly, and precise answer."
    )
    return {"tldr": ask_llm(prompt)}


# ---------- Step 3: Graph ----------
builder = StateGraph(SummaryState)

builder.add_node("methodology", methodology_node)
builder.add_node("datasets", datasets_node)
builder.add_node("findings", findings_node)
builder.add_node("limitations", limitations_node)
builder.add_node("tldr", tldr_node)

builder.add_edge(START, "methodology")
builder.add_edge(START, "datasets")
builder.add_edge(START, "findings")
builder.add_edge(START, "limitations")

builder.add_edge("methodology", "tldr")
builder.add_edge("datasets", "tldr")
builder.add_edge("findings", "tldr")
builder.add_edge("limitations", "tldr")
builder.add_edge("tldr", END)

app = builder.compile()


def summarize_paper(paper_id: str, title: str) -> dict:
    result = app.invoke({"title": title, "retriever": get_retriever(paper_id, k=6), "sections": {}, "tldr": ""})
    return {"tldr": result["tldr"], **result["sections"]}
