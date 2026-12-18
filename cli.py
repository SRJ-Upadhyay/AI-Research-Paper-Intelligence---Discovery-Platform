#Console version - try every feature without the Streamlit UI

from src.config import ask_llm

# Importing Libraries
import os
from rich import print
from rich.markdown import Markdown
from rich.console import Console

from src.arxiv_search import search_papers
from src.pdf_rag import prepare_upload, ask_paper
from src.summarizer import summarize_paper
from src.research_agent import stream_research
from src.library import load_library, save_paper, semantic_search, ensure_full_index
from src.comparison import compare_papers
from src.exporter import make_bibtex

console = Console()

# 🧭Menu
menu_map = {
    "1" : "Search arXiv and save a paper",
    "2" : "Summarize a local PDF and ask questions",
    "3" : "Run the research agent",
    "4" : "Search my library",
    "5" : "Compare two saved papers",
}

print("[bold]📄 Research Paper Intelligence[/bold]")
for number, name in menu_map.items():
    print(f"  {number}. {name}")
print("Type 'exit' to quit.\n")

while True:
    choice = input("Choose an option: ").strip().lower()
    if choice in ["exit", "quit"]:
        break
    if choice not in menu_map:
        continue

    try:
        # [Branch 1] arXiv search
        if choice == "1":
            topic = input("Keywords: ").strip()
            papers = search_papers(topic, max_results=5)
            for i, paper in enumerate(papers, start=1):
                print(f"[bold]{i}. {paper['title']}[/bold] ({paper['published']})")
            pick = input("Save which paper? (number, Enter to skip): ").strip()
            if pick.isdigit() and 1 <= int(pick) <= len(papers):
                print(save_paper(papers[int(pick) - 1]))
                print(make_bibtex(papers[int(pick) - 1]))

        # [Branch 2] PDF summary + Q&A
        elif choice == "2":
            path = input("PDF path: ").strip().strip('"')
            with open(path, "rb") as f:
                paper = prepare_upload(os.path.basename(path), f.read())
            summary = summarize_paper(paper["id"], paper["title"])
            console.print(Markdown(f"# {paper['title']}\n\n**TL;DR:** {summary['tldr']}"))
            for section in ["methodology", "datasets", "findings", "limitations"]:
                console.print(Markdown(f"## {section.title()}\n\n{summary[section]}"))

            history = []
            while True:
                question = input("\nAsk the paper (or 'back'): ").strip()
                if question.lower() in ["back", "exit", ""]:
                    break
                answer = ask_paper(paper["id"], paper["title"], question, history)["answer"]
                history += [("user", question), ("assistant", answer)]
                console.print(Markdown(answer))

        # [Branch 3] Research agent
        elif choice == "3":
            topic = input("Research topic: ").strip()
            final = {}
            for node, values in stream_research(topic, max_papers=4):
                final.update(values)
                for line in values.get("log", []):
                    print(line)
            console.print(Markdown(final.get("report", "")))

        # [Branch 4] Library search
        elif choice == "4":
            for hit in semantic_search(input("Search my library: ").strip()):
                print(f"[bold]{hit['title']}[/bold] (p. {hit['page']})")
                print(hit["text"][:200] + "...\n")

        # [Branch 5] Compare
        elif choice == "5":
            library = load_library()
            for i, paper in enumerate(library, start=1):
                print(f"{i}. {paper['title']}")
            first, second = input("Two numbers (e.g. 1 2): ").split()
            pair = [library[int(first) - 1], library[int(second) - 1]]
            for paper in pair:
                ensure_full_index(paper)
            report = compare_papers(pair)
            console.print(Markdown(report))

    except Exception as error:
        print(f"[red]⚠️ Something went wrong: {error}[/red]")
