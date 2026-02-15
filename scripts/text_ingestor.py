#===========================
# Import libraries
#===========================
import os
import glob
from typing import List
# from langchain.schema import Document
from langchain_core.documents import Document
from config import DATA_FOLDER


#===============
# Text ingestor
#===============

# Reads text files from folders and converts them to document objects for text splitter and vectore store. 
def process_txt_folder(folder_path: str = DATA_FOLDER, verbose: bool = True) -> List[Document]:
    # Check if folder exists - if not, just return empty list
    if not os.path.exists(folder_path):
        return []
    
    # Find all .txt files in the folder
    txt_files = glob.glob(os.path.join(folder_path, "*.txt"))
    
    if verbose:
        print(f"Found {len(txt_files)} text file(s) in '{folder_path}'")
    
    # List to store all the documents we'll create
    documents = []
    
    # Go through each text file
    for file_path in txt_files:
        # Get just the filename for metadata
        filename = os.path.basename(file_path)
        
        try:
            # Try to read the file with UTF-8 encoding
            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read().strip()
            
            # Skip empty files
            if not content:
                continue
            
            # Create a document with the content and some basic metadata
            doc = Document(
                page_content=content,
                metadata={
                    "source": filename,
                    "page": 1,  # Text files don't have pages, so just use 1
                    "type": "txt"
                }
            )
            
            documents.append(doc)
            
            if verbose:
                char_count = len(content)
                print(f"Read {char_count:,} characters from {filename}")
                
        except Exception as error:
            # If something goes wrong (like encoding issues), let the user know
            print(f"Oops! Couldn't read {filename}: {error}")
    
    return documents