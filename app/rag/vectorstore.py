import time

from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from app.core.config import get_settings

settings = get_settings()

_embeddings = None
_vectorstore = None

EMBEDDING_DIMENSION = {
    "text-embedding-3-small": 1536,
    "text-embedding-3-large": 3072,
    "all-minilm-l6-v2": 384,
}

def get_embedding_dimension(model_name: str) -> int:
    return EMBEDDING_DIMENSION.get(model_name, 1536)

def getEmbeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            encode_kwargs={"normalize_embeddings": True}
        )

    return _embeddings

def getVectorStore():
    print("Initializing Pinecone Vector Store...", settings.pinecone_api_key, settings.pinecone_index_name, settings.pinecone_namespace)
    if not settings.pinecone_api_key or not settings.pinecone_index_name or not settings.pinecone_namespace:
        raise ValueError("Pinecone API key, index name, and namespace must be set in the environment variables.")
    global _vectorstore
    if _vectorstore is None:
        pinecone = Pinecone(
            api_key=settings.pinecone_api_key,
            environment="us-east1-gcp"
        )
        index_name = settings.pinecone_index_name
        namespace = settings.pinecone_namespace

        # Check if the index exists, if not create it
        if index_name not in pinecone.list_indexes():
            dimension = get_embedding_dimension(settings.embedding_model)
            pinecone.create_index(
                name=index_name,
                dimension=dimension,
                metric="cosine",
                spec=ServerlessSpec(cloud="aws", region="us-east-1")
            )
            # Wait for the index to be ready
            while True:
                status = pinecone.describe_index(index_name).status
                if not status.ready:
                    break
                time.sleep(5)

        _vectorstore = PineconeVectorStore(
            index=pinecone.Index(index_name),
            embedding=getEmbeddings(),
            namespace=namespace
        )

    return _vectorstore

def get_retriever():
    vectorstore = getVectorStore()
    return vectorstore.as_retriever(search_kwargs={"k": settings.top_k})

def add_documents(chunks):
    store = getVectorStore()
    return store.add_documents(chunks)
    