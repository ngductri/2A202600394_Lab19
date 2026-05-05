# data_prep.py
import re
from utils import print_step

def data_preparation(file_path):
    print_step("PHASE 2 - DATA PREPARATION")
    
    print(f"[1/3] Reading file: {file_path}")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")
        return []
    
    print("[2/3] Cleaning and splitting articles...")
    # Split based on Article headers
    articles = re.split(r"## Article \d+:", content)
    articles = [a.strip() for a in articles if a.strip()]
    
    print(f"[3/3] Chunking: Total {len(articles)} articles found.")
    return articles
