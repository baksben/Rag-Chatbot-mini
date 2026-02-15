#===========================
# Import libraries
#===========================
import sys
import time
import logging
from typing import Optional, Dict, Any
from datetime import datetime

#============================================================================================
# Helper functions for printing, timing, logging, and other utilities used across the project 
#============================================================================================
def print_welcome():
    """Print welcome message"""
    print("\n" + "="*60)
    print("🤖  RAG CHATBOT - Ask questions about your PDF documents")
    print("="*60)
    print("📌 Commands:")
    print("   • Type your question and press Enter")
    print("   • Type 'exit' or 'quit' to stop")
    print("   • Type 'reset' to clear conversation history")
    print("   • Type 'stats' to see document statistics")
    print("="*60 + "\n")

# We get user input from the console, which is the main way the user interacts with the chatbot. 
# This function simply prompts the user and returns their input as a string.
def get_user_input() -> str:
    """Get user input from console"""
    return input("You: ").strip() # We strip the input to remove any leading/trailing whitespace, which can help with validation and processing later on.

def print_response(response: str) -> None:
    """Print bot response"""
    print(f"\nBot: {response}\n")

# We print a goodbye message when the user exits the chat loop, which provides a nice closing experience.
def print_goodbye() -> None:
    """Print goodbye message"""
    print("\n" + "="*60)
    print("👋 Thank you for using RAG Chatbot! Goodbye!")
    print("="*60 + "\n")

def print_error(error: str, exit_program: bool = True):
    """Print error message and optionally exit"""
    print(f"\n❌ Error: {error}")
    if exit_program:
        sys.exit(1)

def print_warning(message: str):
    """Print warning message"""
    print(f"⚠️  {message}")

def print_success(message: str):
    """Print success message"""
    print(f"✅ {message}")

def print_info(message: str):
    """Print info message"""
    print(f"ℹ️  {message}")

def validate_text_content(text: str) -> bool: # Prevent empty messages in chatbots, Validating user input, Cleaning text before processing (NLP, RAG, etc.)
    """Validate that text has content"""
    return bool(text and text.strip())

def format_large_number(num: int) -> str: # converts a number like 1234567 into a readable string like "1,234,567"
    """Format large numbers with commas"""
    return f"{num:,}"

def timer(func): # measures how long a function runs and prints the execution time without changing the function’s behavior.
    """Decorator to time functions"""
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"⏱️  {func.__name__} took {end-start:.2f} seconds")
        return result
    return wrapper

def setup_logging(level=logging.INFO, log_file=None):
    """Setup logging configuration"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    if log_file:
        logging.basicConfig(
            level=level,
            format=log_format,
            filename=log_file,
            filemode='a'
        )
    else:
        logging.basicConfig(
            level=level,
            format=log_format
        )
    
    return logging.getLogger(__name__)

def save_text_to_file(text: str, filename: str = None):
    """Save text to file"""
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output_{timestamp}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(text)
    
    print(f"💾 Text saved to '{filename}'")
    return filename