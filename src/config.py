#Config - shared LLM, embeddings, folders and small helpers

from dotenv import load_dotenv
load_dotenv()

import os
import re
import json
import warnings
warnings.filterwarnings("ignore")

# Importing Libraries
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

# 🔑API key (GEMINI_API_KEY also works)
if not os.getenv("GOOGLE_API_KEY") and os.getenv("GEMINI_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

# 📁Folders
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOAD_DIR = os.path.join(DATA_DIR, "pdfs")
INDEX_DIR = os.path.join(DATA_DIR, "indexes")
LIBRARY_FILE = os.path.join(DATA_DIR, "library.json")

for folder in [DATA_DIR, UPLOAD_DIR, INDEX_DIR]:
    os.makedirs(folder, exist_ok=True)

# 🧠LLM Setup
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0.1)

# 🔎Embeddings (Gemini API by default, local MiniLM if EMBEDDING_BACKEND=local)
if os.getenv("EMBEDDING_BACKEND", "google") == "local":
    from langchain_huggingface import HuggingFaceEmbeddings
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
else:
    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")


# 🧰Helpers
def get_text(response) -> str:
    content = response.content
    if isinstance(content, list):
        return "".join(part.get("text", "") if isinstance(part, dict) else str(part) for part in content)
    return str(content)


def ask_llm(prompt: str) -> str:
    return get_text(llm.invoke(prompt)).strip()


def parse_json(text: str, default):
    text = re.sub(r"```(?:json)?", "", text).strip()
    match = re.search(r"(\{.*\}|\[.*\])", text, re.DOTALL)
    try:
        return json.loads(match.group(1)) if match else default
    except Exception:
        return default
