import os
import sys

# Add project root to path
sys.path.append(os.getcwd())

from pathlib import Path
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend import vector_store

# Map source directories to collection names
SOURCE_MAP = {
    "python": "python_docs",
    "java": "java_docs",
    "javascript": "js_docs",
}

DATA_DIR = Path("data/sources")

def ingest_files():
    print("🚀 Starting file ingestion...")
    
    # Initialize splitter
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        length_function=len,
        add_start_index=True,
    )
    
    total_chunks = 0
    
    for lang, collection_name in SOURCE_MAP.items():
        source_dir = DATA_DIR / lang
        if not source_dir.exists():
            print(f"⚠️ Source directory not found: {source_dir}")
            continue
            
        print(f"\n📂 Processing {lang} ({collection_name})...")
        
        chunks_to_add = []
        metadatas = []
        
        # Iterate over files
        for file_path in source_dir.glob("*.*"):
            if file_path.name.startswith("."):
                continue
            
            # Extract metadata
            module_name = file_path.stem
            print(f"   Reading {file_path.name} (module: {module_name})...")
            
            text = ""
            
            try:
                if file_path.suffix.lower() == ".pdf":
                    try:
                        reader = PdfReader(file_path)
                        for page in reader.pages:
                            text += page.extract_text() + "\n"
                    except Exception as e:
                        print(f"   ❌ Error reading PDF {file_path.name}: {e}")
                        continue
                
                elif file_path.suffix.lower() in [".txt", ".md", ".rst"]:
                    try:
                        text = file_path.read_text(encoding="utf-8", errors="replace")
                    except Exception as e:
                        print(f"   ❌ Error reading text file {file_path.name}: {e}")
                        continue
                else:
                    print(f"   ⚠️ Skipping unsupported file type: {file_path.suffix}")
                    continue
                
                if not text.strip():
                    print(f"   ⚠️ File is empty: {file_path.name}")
                    continue
                
                # Split text
                chunks = splitter.split_text(text)
                
                for i, chunk in enumerate(chunks):
                    chunks_to_add.append(chunk)
                    # Add rich metadata
                    metadatas.append({
                        "source": file_path.name,
                        "module": module_name,
                        "language": lang,
                        "chunk_index": i
                    })
                    
            except Exception as e:
                print(f"   ❌ Unexpected error processing {file_path.name}: {e}")
        
        # Add to ChromaDB
        if chunks_to_add:
            print(f"   💾 Adding {len(chunks_to_add)} chunks to {collection_name}...")
            vector_store.add_documents(
                collection_name=collection_name,
                documents=chunks_to_add,
                metadatas=metadatas
            )
            total_chunks += len(chunks_to_add)
        else:
            print(f"   No content to add for {lang}.")

    print(f"\n✅ Ingestion complete! Added {total_chunks} total chunks.")

if __name__ == "__main__":
    ingest_files()
