# Rag Chatbot

## Assignment Instructions
------------
The challenge is to build a solution that simulates an AI flow (optionally agent-based) and augmented retrieval (RAG): from data ingestion to contextualized querying. This should include:  
- Ingestion Pipeline: allowing the system to process different types of information (plain text, PDF documents, etc.) and prepare it for analysis. 
- Semantic Indexing: generating embeddings and storing them in a vector database (e.g., FAISS, Pinecone, Weaviate, Chroma). 
- Augmented Retrieval (RAG): building a flow capable of retrieving relevant information based on a question or query, and combining it with a generative model (e.g., GPT, Mistral, Llama 3) to produce a contextualized response. 
- Agents or Smart Flows: optionally designing one or more agents to collaborate or work sequentially. 
- Interface or API: optionally allowing queries to be made and displaying the generated response, along with the sources used or intermediate reasoning. ● History: optionally recording queries and results, so the system's performance can be evaluated or errors analyzed. 

## Introduction
------------
The Rag Chatbot is a Python application running in terminal (as per Jesus' request) that allows you to chat with PDF documents. You can ask questions about the PDFs using natural language, and the application will provide relevant responses based on the content of the documents. This bot utilizes a language model to generate accurate answers to your queries. Please note that the bot will only respond to questions related to the loaded PDFs.

## Folder structure
------------
rag-chatbot/
│
├── main.py                          # Entry point
├── config.py                        # Configuration settings
├── requirements.txt                 # Dependencies
├── .gitignore
    └── .env                         # Environment variables
├── data/                            # Folder for PDFs
│   └── (your PDF files)
│
└── scripts/                         # Helper functions folder
    ├── __init__.py
    ├── pdf_processor.py
    ├── text_splitter.py
    ├── text_ingestor.py
    ├── vector_store.py
    ├── conversation.py
    ├── agent.py
    ├── history.py
    └── utils.py

This folder structure is designed to make your RAG (Retrieval-Augmented Generation) chatbot modular, scalable, testable, and easy to maintain. Each directory and file has a single, clear responsibility, which is a best practice in production-grade ML and software systems.   
- Each part of the RAG pipeline is isolated into its own module: 
PDFs → text extraction → chunking → embeddings → vector store → retrieval → conversation → agent
Easier debugging, easier refactoring, ability to swap implementations without breaking the system.
- `config.py`: Centralized configuration (paths, model names, chunk sizes, API keys).  
Avoids hard-coding values, makes environment changes trivial.
- `requirements.txt`: Dependency management.
Reproducible environments, easier collaboration and deployment. 
- `.env`: Store secrets (API keys, tokens).
Keeps credentials out of Git, follows security best practices, easy to rotate keys.
- `data/`: Raw, external input data (PDFs). 
Separates data from code, makes ingestion reproducible.
- `scripts/`: Modular RAG pipeline components. 
- - `pdf_processor.py`: Extract raw text from PDFs. PDF parsing is isolated (often brittle), easy to swap libraries (PyPDF, pdfplumber, OCR), makes ingestion robust.
- - `text_splitter.py`: Chunk text for embeddings. Chunking strategy is critical in RAG, easy to tune chunk size / overlap, supports experimentation (semantic vs fixed splits). 
- - `text_ingestor.py`: Pipeline step that combines. loading, cleaning, chunking, metadata attachment
Acts as a controlled ingestion interface, prevents logic duplication, clean abstraction between raw text and embeddings.
- - `vector_store.py`: Embedding + storage + retrieval. 
Encapsulates vector DB logic (FAISS, Chroma, Pinecone).
- - `conversation.py`: Handles user input/output flow. Supports multi-turn interactions cleanly.
- - `history.py`: Manages conversation memory. 
- - `agent.py`: Decision-making layer (LLM orchestration). Central place for prompt logic, easy to add tools, function calls, or routing, aligns with modern agent-based LLM architectures. 
- - `utils.py`: Shared helpers (logging, formatting, cleaning). Keeps core modules clean, and encourages reuse.

### Conceptual Mapping to RAG architecture
---------------------------------------
| RAG Component       | Folder/File                            |
| ------------------- | -------------------------------------- |
| Data ingestion      | `pdf_processor.py`, `text_ingestor.py` |
| Chunking            | `text_splitter.py`                     |
| Embeddings & search | `vector_store.py`                      |
| Context management  | `history.py`                           |
| LLM orchestration   | `agent.py`                             |
| User interaction    | `conversation.py`                      |
| App bootstrap       | `main.py`                              |

## RAG flow
------------
flowchart TD
    %% Ingestion
    A[PDF / TXT Files<br/>data/] --> B[Document Loader<br/>PDF pages + TXT]
    B --> C[Text Splitter<br/>Chunking + Metadata]
    C --> D[Embedding Model<br/>text-embedding-3-small]
    D --> E[FAISS Vector Store<br/>Persisted on Disk]
    E --> F[Manifest<br/>index metadata]

    %% Chat / Query
    G[User Query] --> H[RAG Agent]
    H --> I[Retriever<br/>FAISS similarity search]
    I --> J{Retrieval<br/>Confidence OK?}

    %% Decision
    J -- No --> K[Refusal<br/>Cannot find answer in documents]
    J -- Yes --> L[LLM Answer Generator<br/>Grounded Prompt]

    %% Output
    L --> M[Final Answer<br/>+ Evidence Quotes]
    M --> N[Sources<br/>filename + page]
    N --> O[History Logger<br/>JSONL]

    %% Styling (optional)
    classDef storage fill:#f6f8fa,stroke:#333,stroke-width:1px
    classDef agent fill:#fff3cd,stroke:#333,stroke-width:1px
    class E,F,O storage
    class H agent


## How It Works
------------

![MultiPDF Chat App Diagram](./docs/PDF-LangChain.jpg)

The application follows these steps to provide responses to your questions:

1. Ingests PDF and text documents and extracts their content

2. Splits content into chunks while preserving source and page metadata

3. Generates embeddings and stores them in a persistent FAISS vector database

4. At query time, an agent retrieves the most relevant chunks

5. The agent checks retrieval confidence and refuses to answer if information is insufficient

6. Generates answers strictly from retrieved content

7. Displays source citations (file name and page) and logs all interactions for evaluation

## Dependencies and Installation
----------------------------
To install the Rag Chatbot, please follow these steps:

1. Clone the repository to your local machine.

2. Install the required dependencies by running the following command:
   ```
   pip install -r requirements.txt
   ```

3. Obtain an API key from OpenAI and add it to the `.env` file in the project directory.
```commandline
OPENAI_API_KEY=your_api_key
```

## Usage
-----
To use the Rag Chatbot, follow these steps:

1. Ensure that you have installed the required dependencies and added the OpenAI API key to the `.env` file.

2. Create an environment and `pip install -r requirements.txt`. Conda activate "env-name".  

2. Run the `python main.py --ingest` in terminal, this builds and saves the searchable knowledge base that the chatbot uses to answer questions.  IF you are using the same PDF file, this needs to be run just once. 

3. Run `python main.py --chat` starts an interactive chatbot that answers questions using the already-ingested documents.

4. Ask questions in natural language about the loaded PDFs using the terminal interface.

## Contributing
------------
This repository contains the take-home assignment provided by [MTI](https://www.mingothings.com/). After an engaging interview with Jesús and Cris, I hope this chatbot effectively demonstrates my expertise in the field. 

## License
-------
The Rag Chatbot is released under the [MIT License](https://opensource.org/licenses/MIT).