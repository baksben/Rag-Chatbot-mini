#===========================
# Import libraries
#===========================
import json
import os
from datetime import datetime
from typing import List, Optional, Tuple
from langchain_openai import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain_core.documents import Document
from config import (get_openai_api_key,RETRIEVAL_K,INDEX_DIR,MANIFEST_PATH,EMBEDDING_MODEL_NAME,)


#===========================
# Embeddings and Vector Store
#===========================
_embeddings = None
# We use a global variable to cache the embeddings object so we don't have to recreate it multiple times during the ingestion process. This is a simple optimization.
def get_embeddings():
    global _embeddings
    if _embeddings is None:
        api_key = get_openai_api_key()
        _embeddings = OpenAIEmbeddings(openai_api_key=api_key, model=EMBEDDING_MODEL_NAME)
    return _embeddings

# We create a vector store from the documents using the specified embeddings. 
# The vector store is responsible for storing the document chunks and their corresponding embeddings, 
# and allows us to perform similarity search later on.
def create_vectorstore(docs: List[Document], verbose: bool = True) -> FAISS:
    if verbose:
        print("📦 Creating vector store...")
    embeddings = get_embeddings()
    vectorstore = FAISS.from_documents(docs, embeddings) # Create a FAISS vector store from the chunks and return the vectorstore object
    if verbose:
        print(f"✅ Vector store created with {vectorstore.index.ntotal} vectors")
    return vectorstore

# We save the vector store to disk so that we can load it later when running the chat loop. 
# # This is important because creating the vector store can be time-consuming, especially for large document collections, 
# so we want to avoid doing it every time we start the chatbot.
def save_vectorstore(vectorstore: FAISS, index_dir: str = INDEX_DIR, verbose: bool = True):
    os.makedirs(index_dir, exist_ok=True)
    vectorstore.save_local(index_dir)
    if verbose:
        print(f"💾 Vector store saved to '{index_dir}'")

# We load the vector store from disk when starting the chat loop. 
# This allows us to perform similarity search on the document chunks without having to recreate the vector store every time.
def load_vectorstore(index_dir: str = INDEX_DIR, verbose: bool = True) -> FAISS:
    if verbose:
        print(f"📂 Loading vector store from '{index_dir}'...")
    embeddings = get_embeddings()
    vectorstore = FAISS.load_local(index_dir, embeddings)
    if verbose:
        print(f"✅ Vector store loaded with {vectorstore.index.ntotal} vectors")
    return vectorstore

# We write a manifest file that contains metadata about the ingestion process, 
# such as the chunk size, overlap, retrieval k, number of documents and chunks, etc.
def write_manifest(extra: dict, manifest_path: str = MANIFEST_PATH):
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    payload = {
        "created_at": datetime.utcnow().isoformat() + "Z",
        "embedding_model": EMBEDDING_MODEL_NAME,
        **extra,
    }
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

# We read the manifest file to get metadata about the ingestion process. 
# This can be useful for debugging, logging, or displaying stats about the index.
def read_manifest(manifest_path: str = MANIFEST_PATH) -> Optional[dict]:
    if not os.path.exists(manifest_path):
        return None
    with open(manifest_path, "r", encoding="utf-8") as f:
        return json.load(f)

# We create a retriever from the vector store that we can use to perform similarity search during the chat loop. 
# The retriever allows us to specify how many similar chunks to retrieve (k) and an optional score
def get_retriever(vectorstore: FAISS, k: int = RETRIEVAL_K, score_threshold: Optional[float] = None):
    search_kwargs = {"k": k}
    if score_threshold is not None:
        search_kwargs["score_threshold"] = score_threshold
        return vectorstore.as_retriever(
            search_type="similarity_score_threshold",
            search_kwargs=search_kwargs,
        )
    return vectorstore.as_retriever(search_kwargs=search_kwargs)

# We perform a similarity search with scores to get the retrieved documents along with their similarity scores. 
# This can be useful for grounding and threshold logic, where we might want to filter out retrieved chunks that
# def similarity_search_with_scores(vectorstore: FAISS, query: str, k: int = 4) -> List[Tuple[Document, float]]:
#     """Used for grounding / threshold logic."""
#     if hasattr(vectorstore, "similarity_search_with_score"):
#         return vectorstore.similarity_search_with_score(query, k=k)
#     # fallback: no scores
#     docs = vectorstore.similarity_search(query, k=k)
#     return [(d, float("nan")) for d in docs]

