from app.core.config import get_settings
from pathlib import Path
settings = get_settings()

print(f"App Name: {settings.app_name}")
print(f"Environment: {settings.app_env}")


from app.services.ingestion import load_file,chunk_documents


docs = load_file(Path("data/sample_kb/company_it_handbook.md"))

print(f"Loaded {len(docs)} documents from sample knowledge base.")

## chunk the documents
chunks = chunk_documents(docs)
print(f"Chunked into {len(chunks)} chunks.")

## test the add_documents_to_vectorstore function
from app.rag.vectorstore import add_documents
add_documents(chunks) 
