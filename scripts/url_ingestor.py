#===========================
# Import libraries
#===========================
import re
import requests
from bs4 import BeautifulSoup
from typing import List
from langchain_core.documents import Document

#===========================
# URL ingestor
#===========================
def _clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text

def fetch_url_as_document(url: str, timeout: int = 20) -> Document:
    """
    Download a URL and convert it to a LangChain Document.
    - For HTML: extract visible text.
    - For PDF URLs: you can either download then reuse your pdf_processor (see section 3).
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; RAGChatbot/1.0)"
    }
    r = requests.get(url, headers=headers, timeout=timeout)
    r.raise_for_status()

    content_type = (r.headers.get("Content-Type") or "").lower()

    # Basic HTML text extraction
    if "text/html" in content_type or r.text.lstrip().startswith("<"):
        soup = BeautifulSoup(r.text, "html.parser")

        # Remove boilerplate tags
        for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
            tag.decompose()

        text = soup.get_text(separator=" ")
        text = _clean_text(text)

        return Document(
            page_content=text,
            metadata={"source": url, "page": 1, "type": "url_html"},
        )

    # Fallback: treat as plain text
    text = _clean_text(r.text)
    return Document(
        page_content=text,
        metadata={"source": url, "page": 1, "type": "url_text"},
    )

def process_urls(urls: List[str], verbose: bool = True) -> List[Document]:
    docs: List[Document] = []
    for url in urls:
        url = url.strip()
        if not url:
            continue
        try:
            doc = fetch_url_as_document(url)
            if doc.page_content:
                docs.append(doc)
                if verbose:
                    print(f"Fetched {len(doc.page_content):,} chars from {url}")
        except Exception as e:
            if verbose:
                print(f"Failed to fetch {url}: {e}")
    return docs

