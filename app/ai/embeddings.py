from langchain_huggingface import HuggingFaceEmbeddings

from app.core.config import settings

def get_embedding():
    embedding = HuggingFaceEmbeddings(
        model_name=settings.embedding
    )

    return embedding