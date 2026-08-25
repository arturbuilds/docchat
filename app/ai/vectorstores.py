from langchain_chroma import Chroma

from app.ai.embeddings import get_embedding

def get_vector_db(documents):
    embeddings = get_embedding()

    if documents:
        db = Chroma.from_documents(
            documents=documents,
            embedding=embeddings,
            persist_directory='./chroma_db'
        )
    else:
        db = Chroma(
            persist_directory='./chroma_db',
            embedding_function=embeddings
        )

    return db