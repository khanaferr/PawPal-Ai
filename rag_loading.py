# rag_loading.py
import os
import json
import csv
from docx import Document
from PyPDF2 import PdfReader
import pandas as pd

def load_documents_from_folder(folder_path):
    """
    Load all supported documents (TXT, DOCX, PDF, CSV, JSON, XLSX, MD)
    from a given folder using list comprehensions.
    
    Args:
        folder_path (str): Path to the folder containing documents.
    
    Returns:
        list: List of dictionaries with keys: 'content', 'source', 'length', 'file_type'
    """
    print("=" * 60)
    print("STEP 1: Loading documents from a folder")
    print("=" * 60)

    supported_exts = {".txt", ".docx", ".pdf", ".csv", ".json", ".xlsx", ".md"}
    
    if not os.path.isdir(folder_path):
        print(f"Error: {folder_path} is not a valid directory.")
        return []

    # Use list comprehension to filter file paths
    file_paths = [
        os.path.join(folder_path, f)
        for f in os.listdir(folder_path)
        if os.path.splitext(f)[1].lower() in supported_exts
    ]

    if not file_paths:
        print("No supported files found in the folder.")
        return []

    documents = []
    
    for file_path in file_paths:
        ext = os.path.splitext(file_path)[1].lower()
        content = ""

        try:
            # ----- TXT -----
            if ext == ".txt":
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

            # ----- DOCX -----
            elif ext == ".docx":
                doc = Document(file_path)
                content = "\n".join([para.text for para in doc.paragraphs])

            # ----- PDF -----
            elif ext == ".pdf":
                reader = PdfReader(file_path)
                # Use list comprehension for page extraction
                pages = [page.extract_text() or "" for page in reader.pages]
                content = "\n".join(pages)

            # ----- CSV -----
            elif ext == ".csv":
                rows = []
                with open(file_path, "r", encoding="utf-8") as f:
                    reader = csv.reader(f)
                    header = next(reader, None)
                    # Use list comprehension with dictionary creation
                    rows = [
                        dict(zip(header, row)) if header else row
                        for row in reader
                    ]
                content = json.dumps(rows, indent=2, ensure_ascii=False)

            # ----- JSON -----
            elif ext == ".json":
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                content = json.dumps(data, indent=2, ensure_ascii=False)

            # ----- XLSX -----
            elif ext == ".xlsx":
                df = pd.read_excel(file_path)
                content = df.to_json(orient="records", indent=2, force_ascii=False)

            # ----- Markdown -----
            elif ext == ".md":
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

            else:
                print(f"Skipping unsupported file type: {file_path}")
                continue

            # Append document info as dictionary
            documents.append({
                "content": content,
                "source": file_path,
                "length": len(content),
                "file_type": ext.replace('.', '')
            })

            print(f"Loaded: {file_path}")
            print(f"  - Type: {ext}")
            print(f"  - Characters: {len(content)}")
            print(f"  - Words: {len(content.split())}")

        except Exception as e:
            print(f"Error loading {file_path}: {e}")

    print(f"\nTotal documents loaded: {len(documents)}")
    return documents

