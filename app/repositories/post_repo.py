import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Post
from sqlalchemy.orm import selectinload
from datetime import datetime
from sqlalchemy import select, func, or_

async def create_post(post_data:dict, db : AsyncSession) -> Post:
    post = Post(**post_data)
    
    db.add(post)
    await db.commit()
    await db.refresh(post)

    return post

async def get_post_by_id(post_id: uuid.UUID, db: AsyncSession) -> Post | None:

    query = (
        select(Post)
        .where(Post.id == post_id)
        .options(selectinload(Post.likes))
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_post_detail_by_id(post_id: uuid.UUID, db: AsyncSession) -> Post | None:

    query = (
        select(Post)
        .where(Post.id == post_id)
        .options(
            selectinload(Post.comments),
            selectinload(Post.likes),
        )
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_posts(
    db: AsyncSession, page: int = 1, page_size: int = 10, search: str | None = None, 
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> tuple[list[Post], int]:

    # 1. Base query — likes ham birga yuklansin (likes_count uchun kerak bo'ladi)
    query = select(Post).options(selectinload(Post.likes))
    count_query = select(func.count()).select_from(Post)

    # 2. Kalit so'z bo'yicha qidiruv (title YOKI content ichida)
    if search:
        search_filter = or_(
            Post.title.ilike(f"%{search}%"),
            Post.content.ilike(f"%{search}%"),
        )
        query = query.where(search_filter)
        count_query = count_query.where(search_filter)

    # 3. Yaratilgan vaqti bo'yicha filtr — boshlanish sanasi
    if date_from:
        query = query.where(Post.created_at >= date_from)
        count_query = count_query.where(Post.created_at >= date_from)

    # 4. Yaratilgan vaqti bo'yicha filtr — tugash sanasi
    if date_to:
        query = query.where(Post.created_at <= date_to)
        count_query = count_query.where(Post.created_at <= date_to)

    # 5. Umumiy son (filtrlar qo'llangandan keyingi son, paginatsiyasiz)
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    # 6. Paginatsiya + eng yangi postlar birinchi chiqishi uchun tartiblash
    query = (
        query.order_by(Post.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    # 7. Natijani olish
    result = await db.execute(query)
    posts = result.scalars().all()

    return list(posts), total


async def update_post(db, post: Post, update_data: dict) -> Post:
    for key, value in update_data.items():
        setattr(post, key, value)

    await db.commit()
    await db.refresh(post)
    
    return post

    
async def delete_post(db, post: Post) -> None:
    await db.delete(post)
    await db.commit()

async def get_posts_older_than(db: AsyncSession, cutoff_datetime: datetime) -> list[Post]:
    query = select(Post).where(Post.created_at <= cutoff_datetime)
    
    result = await db.execute(query)
    posts = result.scalars().all()

    return list(posts)