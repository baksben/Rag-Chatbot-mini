#===========================
# Import libraries
#===========================
import json
import os
from datetime import datetime
from typing import Any, Dict, List
from config import HISTORY_PATH


#===========================
# History logging
#===========================
# def log_interaction(question: str, answer: str, sources: List[Dict[str, Any]], latency_s: float):
#     os.makedirs(os.path.dirname(HISTORY_PATH), exist_ok=True)
#     record = {
#         "ts": datetime.utcnow().isoformat() + "Z",
#         "question": question,
#         "answer": answer,
#         "sources": sources,
#         "latency_s": round(latency_s, 4),
#     }
#     with open(HISTORY_PATH, "a", encoding="utf-8") as f:
#         f.write(json.dumps(record, ensure_ascii=False) + "\n")

def log_interaction(question: str, answer: str, sources: List[Dict[str, Any]], latency_s: float):
    """
    Save a record of this Q&A interaction to a log file.
    This helps keep track of what questions were asked and how well the system responded.
    """
    # Make sure the folder for our history file exists (create it if it doesn't)
    history_folder = os.path.dirname(HISTORY_PATH)
    os.makedirs(history_folder, exist_ok=True)
    
    # Create a nice record with timestamp and all the important details
    interaction_record = {
        "ts": datetime.utcnow().isoformat() + "Z",  # UTC time in ISO format
        "question": question,
        "answer": answer,
        "sources": sources,                          # Where the answer came from
        "latency_s": round(latency_s, 4),            # How long it took (rounded)
    }
    
    # Append this record to our history file (one record per line)
    with open(HISTORY_PATH, "a", encoding="utf-8") as log_file:
        # Convert to JSON and write it as a new line
        log_file.write(json.dumps(interaction_record, ensure_ascii=False) + "\n")