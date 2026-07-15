from app.schemas.user import UserCreate, UserUpdate
from app.models.user import User
from app.core.security import hash_password
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.user_repo import create_user, update_user




async def register_user(user_data: UserCreate, db: AsyncSession) -> User:
    #email and username check if exists -> error

    hashed = hash_password(user_data.password)
    
    new_user_dict = {
        "email": user_data.email,
        "username": user_data.username,
        "full_name": user_data.full_name,
        "password_hash": hashed,
    }
    
    return await create_user(new_user_dict, db)




async def update_profile(user: User, update_data: UserUpdate, db: AsyncSession) -> User:
    data = update_data.model_dump(exclude_unset=True)
    return await update_user(user, data, db)