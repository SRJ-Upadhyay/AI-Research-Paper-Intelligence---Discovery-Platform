#Research Paper Intelligence & Discovery Platform - Streamlit UI

from dotenv import load_dotenv
load_dotenv()

import os
import html
import datetime
import streamlit as st

st.set_page_config(page_title="Research Paper Intelligence", page_icon="📄", layout="wide")

# 🌗Theme
LIGHT = {
    "bg": "#F6F7F5", "panel": "#E9EEEC", "border": "#C9D3D0", "text": "#14201F", "muted": "#5B6B68",
    "accent": "#0F4C5C", "highlight": "#FFE66D", "highlight_text": "#14201F", "quote": "#2B3836",
}
DARK = {
    "bg": "#0F1716", "panel": "#1A2624", "border": "#34463F", "text": "#E6EFEC", "muted": "#9AAFAA",
    "accent": "#5FC4C9", "highlight": "#E9C94B", "highlight_text": "#0F1716", "quote": "#C9D8D4",
}


def inject_theme(colors: dict) -> None:
    st.markdown(
        f"""
        <style>
        :root {{
            --bg: {colors['bg']}; --panel: {colors['panel']}; --border: {colors['border']};
            --text: {colors['text']}; --muted: {colors['muted']}; --accent: {colors['accent']};
            --highlight: {colors['highlight']}; --highlight-text: {colors['highlight_text']};
            --quote: {colors['quote']};
        }}

        /* Page, top header and sidebar */
        .stApp, [data-testid="stHeader"], [data-testid="stBottom"] > div {{ background: var(--bg) !important; }}
        [data-testid="stHeader"] *, [data-testid="stToolbar"] * {{ color: var(--text) !important; }}
        [data-testid="stSidebar"] {{ background: var(--panel) !important; }}
        [data-testid="stSidebar"] * {{ color: var(--text); }}

        /* Text */
        .stApp, .stApp p, .stApp li, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
            color: var(--text);
        }}
        [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {{ color: var(--muted) !important; }}

        /* Text inputs, date and select fields */
        .stApp input:not([type="checkbox"]):not([type="radio"]), .stApp textarea,
        [data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div,
        [data-testid="stTextInputRootElement"], [data-testid="stDateInputField"],
        [data-testid="stChatInput"], [data-testid="stChatInput"] > div {{
            background-color: var(--panel) !important; color: var(--text) !important;
            border-color: var(--border) !important;
        }}
        .stApp input::placeholder, .stApp textarea::placeholder {{ color: var(--muted) !important; opacity: 1; }}
        [data-testid="stTextInputRootElement"] div, [data-testid="stDateInputField"] div,
        [data-baseweb="select"] div, [data-testid="stSelectbox"] div, [data-testid="stMultiSelect"] div,
        [data-testid="stChatInput"] div {{
            background-color: var(--panel) !important;
        }}
        [data-baseweb="select"] span, [data-baseweb="select"] svg {{
            color: var(--text) !important; fill: var(--text) !important;
        }}
        [data-testid="stSelectbox"] svg, [data-testid="stMultiSelect"] svg, [data-testid="stDateInput"] svg,
        [data-testid="stTextInputRootElement"] svg {{ fill: var(--text) !important; color: var(--text) !important; }}

        /* Buttons (secondary, form submit, popover, download) */
        [data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"],
        [data-testid="stBaseButton-minimal"], [data-testid="stPopover"] button,
        [data-testid="stDownloadButton"] button {{
            background: var(--panel) !important; border: 1px solid var(--border) !important;
        }}
        [data-testid="stBaseButton-secondary"] *, [data-testid="stBaseButton-secondaryFormSubmit"] *,
        [data-testid="stBaseButton-minimal"] *, [data-testid="stPopover"] button *,
        [data-testid="stDownloadButton"] button * {{ color: var(--text) !important; }}
        [data-testid="stBaseButton-secondary"]:hover, [data-testid="stBaseButton-secondaryFormSubmit"]:hover,
        [data-testid="stPopover"] button:hover, [data-testid="stDownloadButton"] button:hover {{
            border-color: var(--accent) !important;
        }}
        [data-testid="stBaseButton-secondary"]:hover *, [data-testid="stBaseButton-secondaryFormSubmit"]:hover *,
        [data-testid="stPopover"] button:hover *, [data-testid="stDownloadButton"] button:hover * {{
            color: var(--accent) !important;
        }}
        [data-testid="stBaseButton-primary"] {{ background: var(--accent) !important; border: none !important; }}
        [data-testid="stBaseButton-primary"] * {{ color: var(--bg) !important; }}

        /* Containers, expanders, forms, uploader, alerts, code */
        [data-testid="stForm"], [data-testid="stExpander"], [data-testid="stExpander"] summary {{
            background: var(--panel) !important; border-color: var(--border) !important;
        }}
        [data-testid="stFileUploaderDropzone"] {{
            background: var(--panel) !important; border-color: var(--border) !important;
        }}
        [data-testid="stFileUploaderDropzone"] *, [data-testid="stFileUploaderDropzone"] button * {{
            color: var(--text) !important;
        }}
        [data-testid="stAlertContainer"], [data-testid="stAlertContainer"] * {{
            color: var(--text) !important;
        }}
        [data-testid="stAlertContainer"] {{ background: var(--panel) !important; }}
        pre, code, [data-testid="stCodeBlock"] {{ background: var(--panel) !important; color: var(--text) !important; }}

        /* Dropdown menus, popovers and tooltips */
        [data-baseweb="popover"] > div, [data-baseweb="popover"] ul, [data-baseweb="menu"],
        [data-testid="stTooltipContent"], [data-testid="stToast"] {{
            background: var(--panel) !important; color: var(--text) !important;
        }}
        [data-baseweb="menu"] li, [data-baseweb="menu"] li *, [data-testid="stTooltipContent"] *,
        [data-testid="stToast"] * {{ color: var(--text) !important; }}

        /* Brand typography and custom blocks */
        h1, h2, h3 {{ font-family: Georgia, "Times New Roman", serif; letter-spacing: -0.01em; }}
        .abstract {{ border-left: 4px solid var(--highlight); padding-left: 0.9rem;
                    color: var(--quote); line-height: 1.55; }}
        .chip {{ background: var(--highlight); color: var(--highlight-text);
                padding: 1px 8px; border-radius: 3px; font-size: 0.8rem; }}
        a, a:visited {{ color: var(--accent) !important; }}
        </style>
        """,
        unsafe_allow_html=True,
    )

# 🌗Theme state (sun/moon button)
if "dark_mode" not in st.session_state:
    st.session_state["dark_mode"] = False

# 🔑Key check
if not (os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")):
    st.error("GOOGLE_API_KEY is missing. Add it to your .env file (or the host's environment variables) and restart the app.")
    st.stop()

# Importing Libraries
from src.arxiv_search import search_papers, CATEGORIES, SORTS
from src.pdf_rag import prepare_upload, has_full_index, ask_paper
from src.summarizer import summarize_paper
from src.comparison import compare_papers
from src.research_agent import stream_research, AGENT_STEPS
from src.library import load_library, save_paper, remove_paper, ensure_full_index, semantic_search, ask_library
from src.exporter import make_bibtex, make_bibtex_file, report_to_pdf


# ---------- Step 1: Session state ----------
defaults = {"page": "Discover", "results": [], "analysis_paper": None, "summaries": {},
            "chats": {}, "agent_result": None, "compare_report": None}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

PAGES = ["Discover", "Analyze PDF", "Compare", "Research Agent", "Library"]


# ---------- Step 2: Helpers ----------
def paper_line(paper: dict) -> str:
    authors = ", ".join(paper["authors"][:4]) + (" et al." if len(paper["authors"]) > 4 else "")
    parts = [authors, paper.get("published") or str(paper.get("year") or ""), paper.get("category", "")]
    return "  |  ".join(part for part in parts if part)


def open_in_analyzer(paper: dict) -> None:
    st.session_state["analysis_paper"] = paper
    st.session_state["page"] = "Analyze PDF"


def save_with_message(paper: dict) -> None:
    try:
        with st.spinner("Saving and indexing..."):
            st.toast(save_paper(paper))
    except Exception as error:
        st.error(f"Could not save this paper: {error}")


def show_paper_card(paper: dict, prefix: str) -> None:
    title = f"[{paper['title']}]({paper['url']})" if paper.get("url") else paper["title"]
    st.markdown(f"**{title}**")
    st.caption(paper_line(paper))
    if paper.get("abstract"):
        with st.expander("Abstract"):
            st.markdown(f"<div class='abstract'>{html.escape(paper['abstract'])}</div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1, 1])
    if col1.button("Save to library", key=f"{prefix}-save-{paper['id']}"):
        save_with_message(paper)
    col2.button("Analyze PDF", key=f"{prefix}-analyze-{paper['id']}", on_click=open_in_analyzer, args=(paper,))
    with col3.popover("BibTeX"):
        st.code(make_bibtex(paper), language="bibtex")


# ---------- Step 3: Sidebar ----------
st.sidebar.title("Research Paper Intelligence")

icon = "☀️" if st.session_state["dark_mode"] else "🌙"
label = "Light mode" if st.session_state["dark_mode"] else "Dark mode"
if st.sidebar.button(f"{icon}  {label}", key="theme-toggle", help="Switch between light and dark mode"):
    st.session_state["dark_mode"] = not st.session_state["dark_mode"]

inject_theme(DARK if st.session_state["dark_mode"] else LIGHT)

st.sidebar.radio("Go to", PAGES, key="page")
st.sidebar.caption(f"{len(load_library())} papers in your library")

page = st.session_state["page"]


# ---------- Step 4: Discover ----------
if page == "Discover":
    st.title("Discover papers")
    st.write("Search arXiv by keywords, filter by category and date, and send any paper straight to the analyzer.")

    with st.form("search-form"):
        topic = st.text_input("Keywords", placeholder="e.g. retrieval augmented generation")
        col1, col2, col3 = st.columns(3)
        category_label = col1.selectbox("Category", list(CATEGORIES))
        sort = col2.selectbox("Sort by", list(SORTS))
        max_results = col3.slider("Results", 5, 30, 10)

        use_dates = st.checkbox("Only papers submitted between these dates")
        date1, date2 = st.columns(2)
        start = date1.date_input("From", value=datetime.date(2023, 1, 1))
        end = date2.date_input("To", value=datetime.date.today())
        submitted = st.form_submit_button("Search arXiv")

    if submitted:
        if not topic.strip() and not CATEGORIES[category_label]:
            st.warning("Enter some keywords or pick a category.")
        else:
            try:
                with st.spinner("Searching arXiv..."):
                    st.session_state["results"] = search_papers(
                        topic, max_results, CATEGORIES[category_label],
                        start if use_dates else None, end if use_dates else None, sort,
                    )
            except Exception as error:
                st.error(f"arXiv search failed: {error}")

    results = st.session_state["results"]
    if results:
        st.subheader(f"{len(results)} papers")
    for paper in results:
        show_paper_card(paper, "discover")
        st.divider()


# ---------- Step 5: Analyze PDF ----------
elif page == "Analyze PDF":
    st.title("Analyze a paper")
    uploaded = st.file_uploader("Upload a research paper (PDF)", type="pdf")

    paper = None
    try:
        if uploaded is not None:
            with st.spinner("Reading and indexing the paper..."):
                paper = prepare_upload(uploaded.name, uploaded.getvalue())
        elif st.session_state["analysis_paper"]:
            candidate = st.session_state["analysis_paper"]
            if not has_full_index(candidate["id"]):
                with st.spinner("Downloading the PDF from arXiv and indexing it..."):
                    ensure_full_index(candidate)
            paper = candidate
    except Exception as error:
        st.error(f"Could not prepare this paper: {error}")

    if paper is None:
        st.info("Upload a PDF above, or press 'Analyze PDF' on any paper in Discover or Library.")
    else:
        st.subheader(paper["title"])
        st.caption(paper_line(paper))

        col1, col2 = st.columns([1, 1])
        if col1.button("Generate structured summary"):
            with st.spinner("Extracting methodology, datasets, findings and limitations..."):
                try:
                    st.session_state["summaries"][paper["id"]] = summarize_paper(paper["id"], paper["title"])
                except Exception as error:
                    st.error(f"Summary failed: {error}")
        if col2.button("Save to library"):
            save_with_message(paper)

        summary = st.session_state["summaries"].get(paper["id"])
        if summary:
            st.markdown(f"<div class='abstract'>{html.escape(summary['tldr'])}</div>", unsafe_allow_html=True)
            left, right = st.columns(2)
            left.markdown("#### Methodology")
            left.markdown(summary["methodology"])
            left.markdown("#### Datasets")
            left.markdown(summary["datasets"])
            right.markdown("#### Findings")
            right.markdown(summary["findings"])
            right.markdown("#### Limitations")
            right.markdown(summary["limitations"])

        st.divider()
        st.subheader("Ask this paper")
        history = st.session_state["chats"].setdefault(paper["id"], [])
        for role, text in history:
            with st.chat_message(role):
                st.markdown(text)

        question = st.chat_input("Ask a question about this paper")
        if question:
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                try:
                    with st.spinner("Searching the paper..."):
                        result = ask_paper(paper["id"], paper["title"], question, history)
                    reply = result["answer"] + "\n\n*Pages used: " + ", ".join(str(p) for p in result["pages"]) + "*"
                except Exception as error:
                    reply = f"Something went wrong: {error}"
                st.markdown(reply)
            history.append(("user", question))
            history.append(("assistant", reply))


# ---------- Step 6: Compare ----------
elif page == "Compare":
    st.title("Compare papers")
    library = load_library()

    if len(library) < 2:
        st.info("Save at least two papers to your library, then pick them here.")
    else:
        titles = {paper["id"]: paper["title"] for paper in library}
        chosen = st.multiselect("Choose 2 to 4 papers", list(titles), format_func=lambda pid: titles[pid], max_selections=4)

        if st.button("Compare papers", disabled=len(chosen) < 2):
            papers = [next(p for p in library if p["id"] == pid) for pid in chosen]
            try:
                with st.status("Comparing papers...", expanded=True) as status:
                    for paper in papers:
                        if not has_full_index(paper["id"]):
                            st.write(f"Downloading and indexing: {paper['title']}")
                            ensure_full_index(paper)
                    st.write("Comparing methodology, results and limitations...")
                    st.session_state["compare_report"] = compare_papers(papers)
                    status.update(label="Comparison ready", state="complete")
            except Exception as error:
                st.error(f"Comparison failed: {error}")

        report = st.session_state["compare_report"]
        if report:
            st.markdown(report)
            col1, col2 = st.columns(2)
            col1.download_button("Download as PDF", report_to_pdf(report, "Paper Comparison"), "comparison.pdf", "application/pdf")
            col2.download_button("Download as Markdown", report, "comparison.md", "text/markdown")


# ---------- Step 7: Research Agent ----------
elif page == "Research Agent":
    st.title("AI research agent")
    st.write("Give it a topic. It plans searches, picks the best papers, reads them and writes a cited report.")

    topic = st.text_input("Research topic", placeholder="e.g. evaluating retrieval augmented generation systems")
    max_papers = st.slider("Papers to read", 3, 8, 5)

    if st.button("Run research agent", disabled=not topic.strip()):
        state = {}
        step_names = [name for name, label in AGENT_STEPS]
        try:
            with st.status("Starting the agent...", expanded=True) as status:
                for node, values in stream_research(topic.strip(), max_papers):
                    state.update({key: value for key, value in values.items() if key != "log"})
                    for line in values.get("log", []):
                        st.write(line)
                    position = step_names.index(node) + 1
                    if position < len(AGENT_STEPS):
                        status.update(label=AGENT_STEPS[position][1] + "...")
                status.update(label="Report ready", state="complete")
            st.session_state["agent_result"] = {"topic": topic.strip(), "report": state.get("report", ""),
                                                "papers": state.get("selected", [])}
        except Exception as error:
            st.error(f"The agent stopped: {error}")

    result = st.session_state["agent_result"]
    if result and result["report"]:
        st.divider()
        st.markdown(result["report"])

        col1, col2, col3 = st.columns(3)
        col1.download_button("Download as PDF", report_to_pdf(result["report"], result["topic"]), "research-report.pdf", "application/pdf")
        if result["papers"]:
            col2.download_button("Download BibTeX", make_bibtex_file(result["papers"]), "references.bib", "text/plain")
            if col3.button("Save these papers to library"):
                for paper in result["papers"]:
                    save_with_message(paper)


# ---------- Step 8: Library ----------
elif page == "Library":
    st.title("My library")
    library = load_library()

    if not library:
        st.info("Nothing saved yet. Save papers from Discover, Analyze PDF or the research agent.")
    else:
        mode = st.radio("Search mode", ["Find papers", "Ask a question"], horizontal=True)
        query = st.text_input("Search across your saved papers", placeholder="e.g. which papers use contrastive learning?")

        if st.button("Search", disabled=not query.strip()):
            try:
                with st.spinner("Searching your library..."):
                    if mode == "Find papers":
                        for hit in semantic_search(query):
                            st.markdown(f"**{hit['title']}** (p. {hit['page']})")
                            st.caption(hit["text"][:300] + "...")
                    else:
                        answer = ask_library(query)
                        st.markdown(answer["answer"])
                        st.caption("Papers used: " + "; ".join(answer["papers"]))
            except Exception as error:
                st.error(f"Search failed: {error}")

        st.divider()
        st.download_button("Download BibTeX for all papers", make_bibtex_file(library), "library.bib", "text/plain")

        for paper in library:
            with st.expander(paper["title"]):
                st.caption(paper_line(paper))
                full = has_full_index(paper["id"])
                st.markdown(f"<span class='chip'>{'Full text indexed' if full else 'Abstract only'}</span>", unsafe_allow_html=True)
                if paper.get("abstract"):
                    st.markdown(f"<div class='abstract'>{html.escape(paper['abstract'])}</div>", unsafe_allow_html=True)

                col1, col2, col3, col4 = st.columns(4)
                col1.button("Analyze PDF", key=f"lib-analyze-{paper['id']}", on_click=open_in_analyzer, args=(paper,))
                if not full and col2.button("Index full PDF", key=f"lib-index-{paper['id']}"):
                    try:
                        with st.spinner("Downloading and indexing the PDF..."):
                            ensure_full_index(paper)
                        st.rerun()
                    except Exception as error:
                        st.error(f"Could not index this paper: {error}")
                with col3.popover("BibTeX"):
                    st.code(make_bibtex(paper), language="bibtex")
                col4.button("Remove", key=f"lib-remove-{paper['id']}", on_click=remove_paper, args=(paper["id"],))