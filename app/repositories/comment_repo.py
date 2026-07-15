import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Comment, Post
from sqlalchemy.orm import selectinload
from sqlalchemy import select


async def create_comment(db: AsyncSession, comment_data: dict) -> Comment:
    comment = Comment(**comment_data)
    
    db.add(comment)
    await db.commit()
    await db.refresh(comment)

    return comment


async def get_comments_by_post_id(db: AsyncSession, post_id: uuid.UUID) -> list[Comment]:
    query = (
        select(Post)
        .where(Post.id == post_id)
        .options(selectinload(Post.comments))
    )
    result = await db.execute(query)
    comments =  result.scalars.all()
    return list(comments)


async def get_comment_by_id(comment_id: uuid.UUID, db: AsyncSession) -> Comment | None:

    query = (
        select(Comment)
        .where(Comment.id == comment_id))
    
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def delete_comment(comment: Comment, db: AsyncSession) -> None:
    await db.delete(comment)
    await db.commit()
