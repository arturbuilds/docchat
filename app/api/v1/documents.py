from fastapi import UploadFile, File, Form, Depends, APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import os
import uuid

from app.models.document import Document
from app.schemas.document import DocumentResponse
from app.models.user import User
from app.models.collection import Collection
from app.core.database import get_db
from app.api.deps import get_current_user
from app.tasks.document_tasks import process_document

router = APIRouter(prefix='/documents', tags=['Documents'])

@router.post('/', response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(collection_id: int = Form(...), file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    query = select(Collection).where(Collection.id == collection_id, Collection.user_id == current_user.id)
    result = await db.execute(query)
    collection = result.scalar_one_or_none()

    if collection is None:
        raise HTTPException(status_code=404, detail='Collection not found')

    os.makedirs('./uploads', exist_ok=True)

    file_ext = os.path.splitext(file.filename)[1]
    unique_filename = f'{uuid.uuid4()}{file_ext}'
    file_path = os.path.join('./uploads', unique_filename)

    content = await file.read()
    with open(file_path, 'wb') as f:
        f.write(content)

    new_document = Document(
        collection_id=collection_id,
        filename=file.filename,
        file_path=file_path,
        status='processing'
    )

    db.add(new_document)
    await db.commit()
    await db.refresh(new_document)

    process_document.delay(new_document.id)

    return new_document

@router.get('/{collection_id}', response_model=list[DocumentResponse])
async def get_documents(collection_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    query = select(Collection).where(Collection.id == collection_id, Collection.user_id == current_user.id)
    result = await db.execute(query)
    collection = result.scalar_one_or_none()

    if collection is None:
        raise HTTPException(status_code=404, detail='Collection not found')

    docs_query = select(Document).where(Document.collection_id == collection_id)
    docs_result = await db.execute(docs_query)
    documents = docs_result.scalars().all()

    return documents