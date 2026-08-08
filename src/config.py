from pathlib import Path

from dotenv import load_dotenv
load_dotenv()
import os


## API KEYS
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

## Models

LLM_MODEL= "llama-3.3-70b-versatile"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

## RAG
CHUNK_SIZE= 1000
CHUNK_OVERLAP= 200
TOP_K= 8


## PROJECT PATH
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
KB_DIR = BASE_DIR / "knowledge-base"
VECTOR_DB_DIR = BASE_DIR / "vectorstore"