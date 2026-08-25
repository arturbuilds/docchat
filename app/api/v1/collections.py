from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.collection import Collection
from app.schemas.collection import CollectionCreate, CollectionResponse

router = APIRouter(prefix='/collections', tags=['Collections'])

@router.post('/', response_model=CollectionResponse, status_code=status.HTTP_201_CREATED)
async def create_collection(collection_data: CollectionCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    new_collection = Collection(name=collection_data.name, user_id=current_user.id)

    db.add(new_collection)
    await db.commit()
    await db.refresh(new_collection)

    return new_collection

@router.get('/')
async def get_collections(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    query = select(Collection).where(Collection.user_id == current_user.id)
    result = await db.execute(query)
    collections = result.scalars().all()

    return collections

@router.get('/{id}')
async def get_one_collection(id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    query = select(Collection).where(Collection.user_id == current_user.id, Collection.id == id)
    result = await db.execute(query)
    collection = result.scalar_one_or_none()

    if collection is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Collection not found')

    return collection

@router.delete('/{id}')
async def delete_collection(id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    query = select(Collection).where(Collection.id == id, Collection.user_id == current_user.id)
    result = await db.execute(query)
    collection = result.scalar_one_or_none()

    if collection is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Collection not found')

    await db.delete(collection)
    await db.commit()