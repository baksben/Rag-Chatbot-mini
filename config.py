#======================
# Import libraries
#======================
import os
from dotenv import load_dotenv

#===========================
# Load environment variables
#===========================
load_dotenv()

#===========================
# Configuration constants
#===========================
DATA_FOLDER = "data" # Defines a single, predictable place where all documents to be ingested are stored.
CHUNK_SIZE = 1000    # Controls how much text goes into each chunk before embedding. It is large enough to preserve meaning and small enough for accurate retrieval
CHUNK_OVERLAP = 200  # Adds overlap between chunks so important information split across boundaries is not lost.
SEPARATOR = "\n"     # Defines how text is split before chunking. Using line breaks helps keep chunks aligned with natural document structure.
RETRIEVAL_K = 4      # Limits how many chunks are retrieved per query. Returns enough text avoiding too much irrelevant text.
VERBOSE = True       # Enables logging during ingestion and debugging.
STREAMING = False    # Controls whether the LLM streams tokens during generation. Disabled here for simplicity and reproducibility of responses.

#===========================
# Storage
#===========================
INDEX_DIR = "data/index/faiss"              # Stores the FAISS vector index containing document embeddings. Avoids recomputing everytime.
MANIFEST_PATH = "data/index/manifest.json"  # Stores metadata about how the index was created, such as the embedding model, chunk size, overlap, and document counts.
HISTORY_PATH = "data/history.jsonl"         # Logs every user query, model response, sources used, and response latency in an append-only format. This enables evaluation, error analysis, and monitoring of the chatbot’s performance over time.

#===========================
# Models
#===========================
EMBEDDING_MODEL_NAME = "text-embedding-3-small"  # Used to convert document chunks into numerical vectors that capture their meaning. This model is fast, cost-efficient, and accurate enough for semantic search in RAG systems.
LLM_MODEL_NAME = "gpt-3.5-turbo"                 # Used to generate natural-language answers from retrieved document context.
                                                 # It provides a good balance between response quality, speed, and cost for document-based question answering.

#===========================
# Retrieval / grounding
#===========================
SCORE_THRESHOLD = None          # Set later after observing scores, e.g. 0.8 or 0.5 depending on meaning. For now None

#===========================
# Helper codes
#===========================
# Removes hardcoding secret keys. Reads OPENAI_API_KEY from environment variables.
def get_openai_api_key():
    """Get OpenAI API key from environment"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in .env file")
    return api_key

# Guarantees OpenAI key exists and data/ folder exists (creates it if missing)
def validate_config():
    """Validate configuration"""
    get_openai_api_key()  # This will raise error if key not found
    
    # Validate data folder
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER, exist_ok=True)
        print(f"📁 Created '{DATA_FOLDER}' folder. Please add PDF files to it.")
    
    return True

# Collects all configuration values into one dictionary.
def get_config():
    """Get all global configuration variables and return as dictionary for clean access"""
    return {
        "DATA_FOLDER": DATA_FOLDER,
        "CHUNK_SIZE": CHUNK_SIZE,
        "CHUNK_OVERLAP": CHUNK_OVERLAP,
        "SEPARATOR": SEPARATOR,
        "RETRIEVAL_K": RETRIEVAL_K,
        "VERBOSE": VERBOSE,
        "STREAMING": STREAMING,
        # Storage
        "INDEX_DIR": INDEX_DIR,
        "MANIFEST_PATH": MANIFEST_PATH,
        "HISTORY_PATH": HISTORY_PATH,
        # Models
        "EMBEDDING_MODEL_NAME": EMBEDDING_MODEL_NAME,
        "LLM_MODEL_NAME": LLM_MODEL_NAME, 

        # Retrieval / grounding
        "SCORE_THRESHOLD": SCORE_THRESHOLD

    }