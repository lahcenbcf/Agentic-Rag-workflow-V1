from pathlib import Path
from typing import Iterable
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from docx import Document as DocxDocument

SUPPORTED = {".pdf", ".txt", ".docx", ".md"}

def load_file(path:Path) -> list[Document]:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    
    suffix = path.suffix.lower()
    
    if suffix == ".pdf":
        loader = PyPDFLoader(str(path))
        return loader.load()
    elif suffix == ".txt":
        loader = TextLoader(str(path), encoding="utf-8")
        return loader.load()
    elif suffix == ".docx":
        doc = DocxDocument(str(path))
        text = "\n".join([para.text for para in doc.paragraphs])
        return [Document(page_content=text, metadata={"source": str(path)})]
    elif suffix == ".md":
        loader = TextLoader(str(path), encoding="utf-8")
        return loader.load()
    else:
        raise ValueError(f"Unsupported file type: {path.suffix}")
    
    
def chunk_documents(docs: Iterable[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=120, add_start_index=True)
    return splitter.split_documents(docs)