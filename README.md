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

