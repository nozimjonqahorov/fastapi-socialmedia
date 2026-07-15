import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Comment, Post, Like
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func


async def create_like(user_id: uuid.UUID, post_id: uuid.UUID, db: AsyncSession) -> Like:
    like = Like(user_id=user_id, post_id=post_id)

    db.add(like)
    await db.commit()
    await db.refresh(like)

    return like


async def get_like(user_id: uuid.UUID, post_id: uuid.UUID, db: AsyncSession) -> Like | None:
    query = select(Like).where(
        Like.user_id == user_id,
        Like.post_id == post_id,
    )

    result = await db.execute(query)
    return result.scalar_one_or_none()


async def delete_like(db: AsyncSession, like: Like) -> None:
    await db.delete(like)
    await db.commit()


async def count_likes_for_post(db: AsyncSession, post_id: uuid.UUID) -> int:
    query = select(func.count()).select_from(Like).where(Like.post_id == post_id)

    result = await db.execute(query)
    return result.scalar_one()  


async def get_like_user_ids_for_post(db: AsyncSession, post_id: uuid.UUID) -> list[uuid.UUID]:
    """
    Berilgan postga layk bosgan barcha foydalanuvchilarning
    user_id larini ro'yxat qilib qaytaradi.
    /feed endPointidagi "likes": ["<uuid1>", "<uuid2>"] formatiga
    mos kelish uchun ishlatiladi.
    """
    query = select(Like.user_id).where(Like.post_id == post_id)

    result = await db.execute(query)
    return list(result.scalars().all())