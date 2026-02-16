#===========================
# Import libraries
#===========================
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple, Optional
from config import RETRIEVAL_K, SCORE_THRESHOLD

#===========================
# Agent orchestration
#===========================
@dataclass
class RetrievedChunk:
    """
    A small piece of text that was pulled from a document during search.
    Keeps track of where it came from and how relevant it was to the query.
    """
    text: str                 # The actual chunk of text
    metadata: Dict[str, Any]  # Info about its source (which file, page, etc.)
    score: Optional[float] = None  # How relevant is this chunk? (higher is better)

# class RAGAgent:
#     """
#     Minimal agent orchestration:
#       route -> retrieve -> answer -> grounded check
#     Keeps conversation memory inside the LLM wrapper if needed later.
#     """

#     def __init__(self, llm, vectorstore, k: int = RETRIEVAL_K, score_threshold: Optional[float] = SCORE_THRESHOLD):
#         self.llm = llm
#         self.vectorstore = vectorstore
#         self.k = k
#         self.score_threshold = score_threshold

#     def reset(self):
#         """Placeholder for future memory reset; with your current agent prompt, nothing to reset."""
#         return

#     def route(self, question: str) -> str:
#         # Simple routing; extend later if you want (e.g., refuse if question is not doc-grounded)
#         return "rag"

#     def retrieve(self, question: str) -> List[RetrievedChunk]:
#         chunks: List[RetrievedChunk] = []

#         if hasattr(self.vectorstore, "similarity_search_with_score"):
#             results = self.vectorstore.similarity_search_with_score(question, k=self.k)
#             for doc, score in results:
#                 chunks.append(RetrievedChunk(text=doc.page_content, metadata=doc.metadata or {}, score=score))
#         else:
#             results = self.vectorstore.similarity_search(question, k=self.k)
#             for doc in results:
#                 chunks.append(RetrievedChunk(text=doc.page_content, metadata=doc.metadata or {}, score=None))

#         return chunks

#     def retrieval_is_weak(self, retrieved: List[RetrievedChunk]) -> bool:
#         """Grounding gate. If scores exist, apply threshold."""
#         if not retrieved:
#             return True

#         if self.score_threshold is None:
#             return False

#         # If scores are not present, can't threshold
#         scores = [c.score for c in retrieved if c.score is not None]
#         if not scores:
#             return False

#         best = min(scores)
#         return best > self.score_threshold

#     def answer(self, question: str, retrieved: List[RetrievedChunk]) -> Tuple[str, List[Dict[str, Any]]]:
#         if not retrieved:
#             return ("I couldn't find information about that in the ingested documents.", [])

#         # Context with citations
#         context_blocks = []
#         for c in retrieved:
#             src = c.metadata.get("source", "unknown")
#             page = c.metadata.get("page", "?")
#             chunk_id = c.metadata.get("chunk_id", "?")
#             context_blocks.append(f"[source={src} page={page} chunk={chunk_id}]\n{c.text}")

#         context = "\n\n".join(context_blocks)

#         prompt = f"""You are a doc-grounded assistant.
# You MUST answer only using the CONTEXT below.
# If the answer is not in the context, say: "I can't find that in the ingested documents."

# QUESTION:
# {question}

# CONTEXT:
# {context}

# Instructions:
# - Be concise and accurate.
# - Do not use outside knowledge.
# - End with a "Sources:" section listing the source filenames + page numbers you used.
# """

#         response = self.llm.invoke(prompt)
#         text = response.content if hasattr(response, "content") else str(response)

#         # Prepare sources for printing/logging
#         sources: List[Dict[str, Any]] = []
#         for c in retrieved:
#             md = c.metadata or {}
#             sources.append(
#                 {
#                     "source": md.get("source", "unknown"),
#                     "page": md.get("page", "?"),
#                     "chunk_id": md.get("chunk_id", "?"),
#                     "snippet": c.text.replace("\n", " ").strip()[:240],
#                     "score": float(c.score) if c.score is not None else None,
#                 }
#             )

#         return (text, sources)

#     def grounded(self, answer_text: str, retrieved: List[RetrievedChunk]) -> bool:
#         # heuristic: must cite sources OR explicitly refuse
#         low = answer_text.lower()
#         if "i can't find that in the ingested documents" in low:
#             return True
#         return ("sources:" in low) and bool(retrieved)

#     def run(self, question: str) -> Tuple[str, List[Dict[str, Any]]]:
#         if self.route(question) != "rag":
#             return ("I can only answer based on the ingested documents.", [])

#         retrieved = self.retrieve(question)

#         if self.retrieval_is_weak(retrieved):
#             return ("I can't find that in the ingested documents (low retrieval confidence).", [])

#         answer_text, sources = self.answer(question, retrieved)

#         if not self.grounded(answer_text, retrieved):
#             return ("I can't verify this answer from the ingested documents. Try rephrasing or ingest more sources.", sources)

#         return (answer_text, sources)

############NEW


class RAGAgent:
    """
    A friendly assistant that answers questions based on your documents.
    
    Here's how it works:
    1. First, it checks if the question is something it can handle
    2. Then it looks for relevant chunks in your documents
    3. It uses those chunks to craft an answer
    4. Finally, it double-checks that the answer actually comes from the documents
    """

    def __init__(self, llm, vectorstore, k: int = RETRIEVAL_K, score_threshold: Optional[float] = SCORE_THRESHOLD):
        # Store the pieces we need to do our job
        self.llm = llm                    # The brain that turns chunks into answers
        self.vectorstore = vectorstore    # Where all your document chunks live
        self.k = k                         # How many chunks to grab for each question
        self.score_threshold = score_threshold  # How confident we need to be (lower = stricter)

    def reset(self):
        """
        Clear any conversation memory.
        (Right now we don't use memory, but keeping this here for later!)
        """
        pass

    def route(self, question: str) -> str:
        """
        Decide what to do with this question.
        For now, we always try to answer from documents.
        Later we might add features like refusing non-document questions.
        """
        return "rag"

    def retrieve(self, question: str) -> List[RetrievedChunk]:
        """
        Go find the most relevant pieces of text for this question.
        Returns a list of chunks, each with its text, metadata, and relevance score.
        """
        relevant_chunks = []
        
        # Try to get chunks with similarity scores if the vectorstore supports it
        if hasattr(self.vectorstore, "similarity_search_with_score"):
            results = self.vectorstore.similarity_search_with_score(question, k=self.k)
            for document, score in results:
                chunk = RetrievedChunk(
                    text=document.page_content,
                    metadata=document.metadata or {},
                    score=score
                )
                relevant_chunks.append(chunk)
        else:
            # Fallback for vectorstores that don't provide scores
            results = self.vectorstore.similarity_search(question, k=self.k)
            for document in results:
                chunk = RetrievedChunk(
                    text=document.page_content,
                    metadata=document.metadata or {},
                    score=None  # No score available
                )
                relevant_chunks.append(chunk)
        
        return relevant_chunks

    def retrieval_is_weak(self, retrieved_chunks: List[RetrievedChunk]) -> bool:
        """
        Check if we're confident enough in the chunks we found.
        Returns True if we should give up (low confidence), False if we can proceed.
        """
        # If we found nothing, that's definitely weak!
        if not retrieved_chunks:
            return True
        
        # If we don't have a threshold set, assume whatever we found is fine
        if self.score_threshold is None:
            return False
        
        # Grab all the scores (some chunks might not have scores)
        scores = [chunk.score for chunk in retrieved_chunks if chunk.score is not None]
        
        # If none of the chunks have scores, we can't judge by threshold
        if not scores:
            return False
        
        # For similarity scores, lower means more similar (closer to 0 is better)
        best_score = min(scores)
        
        # If our best chunk isn't good enough, the retrieval is weak
        return best_score > self.score_threshold

    def answer(self, question: str, retrieved_chunks: List[RetrievedChunk]) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Use the retrieved chunks to craft an answer to the question.
        Returns both the answer text and a list of sources for citation.
        """
        if not retrieved_chunks:
            return ("Hmm, I couldn't find anything about that in your documents.", [])
        
        # Build a context block for each chunk, showing where it came from
        context_pieces = []
        for chunk in retrieved_chunks:
            source = chunk.metadata.get("source", "unknown")
            page = chunk.metadata.get("page", "?")
            chunk_id = chunk.metadata.get("chunk_id", "?")
            
            context_pieces.append(
                f"[From {source}, page {page}, chunk {chunk_id}]\n{chunk.text}"
            )
        
        # Combine all the context pieces
        full_context = "\n\n".join(context_pieces)
        
        # Craft the prompt for the LLM
        prompt = f"""You're a helpful assistant that answers questions based only on the provided documents.

IMPORTANT RULES:
- Only use the context below to answer the question
- If you can't find the answer in the context, say "I can't find that in your documents"
- Be clear and to the point
- Don't make up information or use outside knowledge
- At the end, list your sources with filenames and page numbers

QUESTION:
{question}

DOCUMENT CONTEXT:
{full_context}

Now, please answer the question based only on the context above:"""

        # Get the LLM's response
        response = self.llm.invoke(prompt)
        answer_text = response.content if hasattr(response, "content") else str(response)
        
        # Prepare a nice summary of sources for logging and display
        sources_summary = []
        for chunk in retrieved_chunks:
            metadata = chunk.metadata or {}
            # Grab a short preview of the text (first 240 chars, no newlines)
            text_preview = chunk.text.replace("\n", " ").strip()[:240]
            
            sources_summary.append({
                "source": metadata.get("source", "unknown"),
                "page": metadata.get("page", "?"),
                "chunk_id": metadata.get("chunk_id", "?"),
                "snippet": text_preview,
                "score": float(chunk.score) if chunk.score is not None else None,
            })
        
        return (answer_text, sources_summary)

    def grounded(self, answer_text: str, retrieved_chunks: List[RetrievedChunk]) -> bool:
        """
        Check if the answer is properly grounded in the documents.
        An answer is grounded if it either:
        - Explicitly says it can't find the information, OR
        - Cites sources and actually used some chunks
        """
        lower_answer = answer_text.lower()
        
        # Case 1: The assistant is being honest about not finding anything
        if "i can't find that in your documents" in lower_answer:
            return True
        
        # Case 2: The assistant should cite sources if it's using them
        has_citations = "sources:" in lower_answer
        used_chunks = bool(retrieved_chunks)
        
        return has_citations and used_chunks

    def run(self, question: str) -> Tuple[str, List[Dict[str, Any]]]:
        """
        The main pipeline: route, retrieve, answer, and verify.
        Returns the final answer and a list of sources.
        """
        # Step 1: Check if we can handle this type of question
        if self.route(question) != "rag":
            return ("Sorry, I can only answer questions based on your documents right now.", [])
        
        # Step 2: Find relevant chunks
        relevant_chunks = self.retrieve(question)
        
        # Step 3: Make sure we found something good enough
        if self.retrieval_is_weak(relevant_chunks):
            return ("I looked through your documents but couldn't find anything reliable about that.", [])
        
        # Step 4: Generate an answer
        answer_text, sources = self.answer(question, relevant_chunks)
        
        # Step 5: Verify the answer actually comes from the documents
        if not self.grounded(answer_text, relevant_chunks):
            return (
                "I found some related information, but I'm not confident the answer comes from your documents. "
                "Try rephrasing your question or adding more documents.",
                sources
            )
        
        # All good! Return the answer and sources
        return (answer_text, sources)

