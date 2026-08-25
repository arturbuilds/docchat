from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.tasks.celery_app import celery_app
from app.core.database import SyncSessionLocal
from app.models.document import Document
from app.ai.vectorstores import get_vector_db

from app.models.user import User
from app.models.collection import Collection
from app.models.document import Document
from app.models.chat import Chat
from app.models.message import Message

@celery_app.task(name='process_document')
def process_document(document_id: int):
    print(f'Началась обработка документа {document_id}')

    with SyncSessionLocal() as db:
        document = db.get(Document, document_id)

        if not document:
            print('Документ не найден')
            return 'Документ не найден'

        print(f'Файл: {document.filename}')

        loader = PyPDFLoader(document.file_path)
        pages = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = splitter.split_documents(pages)
        print(f'Чанков: {len(chunks)}')

        vector_db = get_vector_db(chunks)
        print('Чанки сохранены в векторную базу')

        document.status = 'ready'
        db.commit()
        print('Статус изменён на ready')

    return f'Документ {document_id} успешно обработан'