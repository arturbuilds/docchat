from fastapi import Depends, APIRouter, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.config import settings
from app.api.deps import get_current_user
from app.schemas.chat import ChatCreate, ChatResponse
from app.schemas.message import MessageCreate, MessageResponse
from app.models.message import Message
from app.models.chat import Chat
from app.models.user import User
from app.models.collection import Collection

from app.ai.rag import Ai

router = APIRouter(prefix='/chats', tags=['Chats'])

@router.post('/', response_model=ChatResponse)
async def create_chat(chat_data: ChatCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = select(Collection).where(Collection.id == chat_data.collection_id, Collection.user_id == current_user.id)
    result = await db.execute(query)
    collection = result.scalar_one_or_none()

    if not collection:
        raise HTTPException(status_code=404, detail='Not collection')

    new_chat = Chat(
        title=chat_data.title,
        user_id=current_user.id,
        collection_id=chat_data.collection_id
    )

    db.add(new_chat)
    await db.commit()
    await db.refresh(new_chat)

    return new_chat

@router.get('/', response_model=list[ChatResponse])
async def get_user_chats(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = select(Chat).where(Chat.user_id == current_user.id)
    result = await db.execute(query)
    chats = result.scalars().all()

    if not chats:
        return []

    return chats

@router.post('/{chat_id}/messages', response_model=MessageResponse)
async def send_message(chat_id: int, message_data: MessageCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = select(Chat).where(Chat.id == chat_id, Chat.user_id == current_user.id)
    result = await db.execute(query)
    chat = result.scalar_one_or_none()

    if not chat:
        raise HTTPException(status_code=404, detail='Chat not found')

    new_message = Message(
        chat_id=chat_id,
        role='user',
        content=message_data.content
    )

    db.add(new_message)
    await db.commit()
    await db.refresh(new_message)

    ai = Ai(api_key=settings.groq_key)
    answer = await ai.ask(user_query=message_data.content)

    assistant_message = Message(
        chat_id=chat_id,
        role='assistant',
        content=answer
    )

    db.add(assistant_message)
    await db.commit()
    await db.refresh(assistant_message)

    return assistant_message