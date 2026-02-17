#===========================
# Import libraries
#===========================
import os
import sys
import os
import argparse
import time
# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import validate_config, get_config
from scripts.url_ingestor import process_urls
from scripts.pdf_processor import process_pdf_folder
from scripts.text_ingestor import process_txt_folder
from scripts.text_splitter import split_documents, get_chunk_stats
from scripts.vector_store import (create_vectorstore, save_vectorstore,load_vectorstore,write_manifest,read_manifest)
from scripts.agent import RAGAgent
from scripts.conversation import create_llm
from scripts.history import log_interaction
from scripts.utils import (print_welcome,get_user_input,print_response,print_goodbye,print_error,print_success,print_info,timer,)
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"


#================
# Data Ingestion
#================
@timer # wraps the function and measures how long it takes to run.
def ingest_pipeline(verbose: bool = True):
    """Build (or rebuild) the vector index and save to disk."""

    print("\n Running ingestion pipeline...\n")
    validate_config()     # Ensure config is valid before proceeding
    config = get_config() # Get config values for logging and manifest

    print_info(f"Chunk size: {config['CHUNK_SIZE']}, overlap: {config['CHUNK_OVERLAP']}")
    print(" Ingesting sources from 'data' folder (PDF + TXT)...")

    # Reads all PDFs and TXTs from the data/ folder and returns a list of document units (pages + files)
    pdf_docs = process_pdf_folder(verbose=verbose)
    txt_docs = process_txt_folder(verbose=verbose)
    
    # URLs from data/urls.txt
    urls_path = os.path.join("data", "urls.txt")
    url_docs = []
    if os.path.exists(urls_path):
        with open(urls_path, "r", encoding="utf-8") as f:
            urls = [line.strip() for line in f if line.strip()]
        url_docs = process_urls(urls, verbose=verbose)

    docs = pdf_docs + txt_docs + url_docs # Create a unified docs

    if not docs:
        print_error("No documents found. Add PDFs or TXTs to the 'data/' folder.")

    print_info(f"Loaded {len(docs)} document units (PDF pages + TXT files)")

    print(" Splitting documents into chunks...")
    chunks = split_documents(docs, recursive=True, verbose=verbose) # Splits documents using recursive character-based splitting and returns a list of chunks with metadata

    stats = get_chunk_stats(chunks) # Calculate stats about the chunks ( num_chunks, chunk_size, overlap, retrieval_k,)
    print(f"   Average chunk size: {stats['avg_size']:.0f} chars")
    print(f"   Chunk size range: {stats['min_size']} - {stats['max_size']} chars")
    print(f"   Total size: {stats['total_size']:,} chars")

    print(" Creating vector store...")
    vectorstore = create_vectorstore(chunks, verbose=verbose) # Create a FAISS vector store from the chunks and return the vectorstore object

    print(" Persisting vector store...")
    save_vectorstore(vectorstore, verbose=verbose) # Save the vectorstore to disk (e.g. as a FAISS index file)

    print(" Writing manifest...") # Write manifest and save in manifest path
    write_manifest(
        {
            "chunk_size": config["CHUNK_SIZE"],
            "chunk_overlap": config["CHUNK_OVERLAP"],
            "retrieval_k": config["RETRIEVAL_K"],
            "num_doc_units": len(docs),
            "num_chunks": len(chunks),
        }
    )

    print_success("Ingestion complete ✅\n")

#=======
# Stats
#=======
# We print stats about the index and ingestion process, including info from the manifest and live vector store stats. 
# This can be useful for debugging, monitoring, or just satisfying curiosity about the index.
def print_stats(agent=None):
    """Print index + ingestion stats."""
    manifest = read_manifest()
    if manifest:
        print("\n Index stats (from manifest):")
        print(f" - embedding_model: {manifest.get('embedding_model')}")
        print(f" - created_at:      {manifest.get('created_at')}")
        print(f" - num_doc_units:   {manifest.get('num_doc_units')}")
        print(f" - num_chunks:      {manifest.get('num_chunks')}")
        print(f" - chunk_size:      {manifest.get('chunk_size')}")
        print(f" - chunk_overlap:   {manifest.get('chunk_overlap')}")
        print(f" - retrieval_k:     {manifest.get('retrieval_k')}")
    else:
        print("\n No manifest found (run --ingest first).")

    # Live index size (optional)
    try:
        vs = agent.vectorstore if agent is not None else load_vectorstore(verbose=False) # Try to load vectorstore to get live stats, but don't fail if it doesn't work (e.g. no index yet)
        print("\n Vector store:")
        print(f" - vectors:         {vs.index.ntotal}")
    except Exception as e:
        print(f"\n  Vector store: (could not load) {e}")

    print()

#================
# Chat loop
#================
def run_chat_loop(agent: RAGAgent):
    """Run the main chat loop using the agent."""
    print_welcome()

    while True:
        question = get_user_input()

        if question.lower() in ["exit", "quit"]: # If the user types "exit" or "quit", we break the loop and end the chat session.
            print_goodbye()
            break

        if question.lower() == "reset": # If the user types "reset", we reset the agent's conversation history (if applicable) and print a success message. This allows the user to start a fresh conversation without any previous context.
            agent.reset()
            print_success("Conversation reset. Starting fresh!\n")
            continue

        if question.lower() == "stats": # If the user types "stats", we call the print_stats function to display stats about the index and ingestion process. This can be useful for monitoring and debugging.
            print_stats(agent)
            continue

        if not question.strip(): # If the user input is empty or only whitespace, we print a warning message and continue the loop without calling the agent. This prevents unnecessary processing and encourages the user to enter a valid question.
            continue

        try:
            t0 = time.time()
            answer_text, sources = agent.run(question)
            latency = time.time() - t0

            # Answer
            print_response(answer_text)

            # Sources
            if sources:
                print("Sources:")
                for s in sources[:5]:
                    score = s.get("score", None)
                    score_txt = f", score={score:.4f}" if isinstance(score, (int, float)) else ""
                    print(
                        f" - {s.get('source','unknown')} (page {s.get('page','?')}, chunk {s.get('chunk_id','?')}{score_txt}): "
                        f"{s.get('snippet','')[:200]}..."
                    )
                print()

            # History log
            log_interaction(question, answer_text, sources, latency)

        except Exception as e:
            print_error(f"Failed to get response: {e}", exit_program=False)


# We load the persisted vector store index and start the chat loop.
# This function is called when the user runs the script with the --chat flag. It validates the config

@timer
def chat_mode():
    """Load persisted index and start chat."""
    print("\n  Starting chat mode...\n")
    validate_config()

    manifest = read_manifest()
    if manifest:
        print_info(f"Loaded manifest: embedding_model={manifest.get('embedding_model')} chunks={manifest.get('num_chunks')}")
    else:
        print_info("No manifest found. If you haven't ingested yet, run: python main.py --ingest")

    vectorstore = load_vectorstore(verbose=True)

    llm = create_llm()
    agent = RAGAgent(llm=llm, vectorstore=vectorstore)

    run_chat_loop(agent)

#================
# Main entry point
#================
def main():
    parser = argparse.ArgumentParser(description="RAG chatbot with ingestion + persisted FAISS + agent orchestration")
    parser.add_argument("--ingest", action="store_true", help="Build or and update the vector index from data/")
    parser.add_argument("--chat", action="store_true", help="Chat using the existing persisted index")
    args = parser.parse_args()

    # Default behavior: chat
    if not args.ingest and not args.chat:
        args.chat = True

    try:
        if args.ingest:
            ingest_pipeline(verbose=True)
        if args.chat:
            chat_mode()

    except FileNotFoundError as e:
        print_error(f"File not found: {e}")
    except ValueError as e:
        print_error(f"Configuration error: {e}")
    except KeyboardInterrupt:
        print("\n\n Interrupted by user. Goodbye!")
    except Exception as e:
        print_error(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
