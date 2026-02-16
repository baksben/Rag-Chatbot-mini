#===========================
# Import libraries
#===========================
from typing import List, Dict
from langchain.text_splitter import CharacterTextSplitter, RecursiveCharacterTextSplitter
# from langchain.schema import Document
from langchain_core.documents import Document
from config import CHUNK_SIZE, CHUNK_OVERLAP, SEPARATOR


#===========================
# Text splitter
#===========================
# This module handles splitting documents into smaller chunks that can be embedded and stored in the vector database.
# It uses LangChain's CharacterTextSplitter and RecursiveCharacterTextSplitter to split text based on character count, with configurable chunk size and overlap.
def create_text_splitter(recursive: bool = False):
    if recursive:
        return RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )
    return CharacterTextSplitter(
        separator=SEPARATOR,
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
    )

# The split_documents function takes a list of Document objects and splits them into smaller chunks using the specified text splitter. It also adds metadata to each chunk, such as a unique chunk_id. The get_chunk_stats function calculates statistics about the resulting chunks, such as average size, size range, and total size.
def split_documents(docs: List[Document], recursive: bool = False, verbose: bool = True) -> List[Document]:
    """Split Documents into chunk Documents, preserving metadata."""
    if not docs:
        raise ValueError("No documents to split")

    splitter = create_text_splitter(recursive)
    chunks = splitter.split_documents(docs)

    # Add chunk_id (and keep source/page)
    for i, d in enumerate(chunks):
        d.metadata = d.metadata or {}
        d.metadata["chunk_id"] = i

    if verbose:
        print(f"✂️ Split documents into {len(chunks):,} chunks")

    return chunks

#===========================
# Chunk stats
#===========================
def get_chunk_stats(chunks: List[Document]) -> Dict:
    if not chunks:
        return {"count": 0, "avg_size": 0, "min_size": 0, "max_size": 0, "total_size": 0}

    sizes = [len(c.page_content) for c in chunks]
    return {
        "count": len(chunks),
        "avg_size": sum(sizes) / len(sizes),
        "min_size": min(sizes),
        "max_size": max(sizes),
        "total_size": sum(sizes),
    }
