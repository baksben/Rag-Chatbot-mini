#===========================
# Import libraries
#===========================
import os
import glob
from typing import List
from PyPDF2 import PdfReader
# from langchain.schema import Document
from langchain_core.documents import Document
from config import DATA_FOLDER

#==============
# PDF ingestor
#==============
def get_pdf_paths(folder_path: str = DATA_FOLDER) -> List[str]:
    if not os.path.exists(folder_path):
        raise FileNotFoundError(f"Folder '{folder_path}' not found. Please create a 'data' folder.")

    pdf_pattern = os.path.join(folder_path, "*.pdf")
    pdf_paths = glob.glob(pdf_pattern)

    if not pdf_paths:
        # If no PDFs found, that's okay - we'll just return an empty list
        return []

    return pdf_paths


# def extract_documents_from_pdf(pdf_path: str, verbose: bool = False) -> List[Document]:
#     """Extract per-page Documents with metadata."""
#     docs: List[Document] = []
#     filename = os.path.basename(pdf_path)

#     try:
#         reader = PdfReader(pdf_path)
#         for page_idx, page in enumerate(reader.pages, start=1):
#             extracted = page.extract_text() or ""
#             extracted = extracted.strip()

#             if not extracted:
#                 if verbose:
#                     print(f"No text extracted from page {page_idx} in {filename}")
#                 continue

#             docs.append(
#                 Document(
#                     page_content=extracted,
#                     metadata={
#                         "source": filename,
#                         "page": page_idx,
#                         "type": "pdf",
#                     },
#                 )
#             )
#     except Exception as e:
#         print(f"Error reading {filename}: {e}")

#     return docs

def extract_documents_from_pdf(pdf_path: str, verbose: bool = False) -> List[Document]:
    """
    Go through a PDF file page by page and turn each page into a document.
    Each document gets some helpful metadata so we know where it came from.
    """
    documents = []
    filename = os.path.basename(pdf_path)
    
    try:
        # Open the PDF file
        reader = PdfReader(pdf_path)
        
        # Loop through each page (starting from page 1, not 0)
        for page_number, page in enumerate(reader.pages, start=1):
            # Grab the text from this page
            page_text = page.extract_text() or ""
            page_text = page_text.strip()
            
            # Skip empty pages - sometimes PDFs have blank scanned pages
            if not page_text:
                if verbose:
                    print(f"Looks like page {page_number} of '{filename}' is empty - skipping it")
                continue
            
            # Create a document for this page with some basic info attached
            doc = Document(
                page_content=page_text,
                metadata={
                    "source": filename,      # which file it came from
                    "page": page_number,      # which page number
                    "type": "pdf"             # what kind of file
                }
            )
            
            documents.append(doc)
            
    except Exception as error:
        # Something went wrong - maybe the file is corrupted or password protected
        print(f"Uh oh, couldn't read '{filename}': {error}")
    
    return documents


# def process_pdf_folder(folder_path: str = DATA_FOLDER, verbose: bool = True) -> List[Document]:
#     """Process all PDFs in folder and return a list of per-page Documents."""
#     pdf_paths = get_pdf_paths(folder_path)

#     if verbose:
#         print(f"Found {len(pdf_paths)} PDF file(s) in '{folder_path}'")

#     all_docs: List[Document] = []
#     for path in pdf_paths:
#         filename = os.path.basename(path)
#         if verbose:
#             print(f"Reading: {filename}")
#         docs = extract_documents_from_pdf(path, verbose=verbose)
#         all_docs.extend(docs)
#         if verbose:
#             total_chars = sum(len(d.page_content) for d in docs)
#             print(f"Extracted {total_chars:,} characters from {filename} ({len(docs)} page-docs)")

#     return all_docs

def process_pdf_folder(folder_path: str = DATA_FOLDER, verbose: bool = True) -> List[Document]:
    """
    Find all PDF files in a folder and break them down page by page into documents.
    Each page becomes its own document with metadata so we can trace it back.
    """
    # First, get a list of all PDF files in the folder
    pdf_files = get_pdf_paths(folder_path)
    
    if verbose:
        file_count = len(pdf_files)
        if file_count == 1:
            print(f"Found 1 PDF file in '{folder_path}'")
        else:
            print(f"Found {file_count} PDF files in '{folder_path}'")
    
    # This will hold all the page-documents from every PDF
    all_documents = []
    
    # Go through each PDF file
    for pdf_path in pdf_files:
        filename = os.path.basename(pdf_path)
        
        if verbose:
            print(f"\nReading: {filename}")
        
        # Extract each page as a separate document
        page_documents = extract_documents_from_pdf(pdf_path, verbose=verbose)
        
        # Add them to our big collection
        all_documents.extend(page_documents)
        
        if verbose:
            # Figure out how much text we got from this file
            total_chars = sum(len(doc.page_content) for doc in page_documents)
            page_count = len(page_documents)
            
            if page_count == 1:
                print(f"Got {total_chars:,} characters from {filename} (1 page)")
            else:
                print(f"Got {total_chars:,} characters from {filename} ({page_count} pages)")
    
    return all_documents