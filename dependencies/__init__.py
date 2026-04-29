from core.cache import HRCache
from models import  AsyncSessionFactory,AsyncSession
from core.auth import AuthHandler
from fastapi import  Depends,status,HTTPException

from models.user import UserModel
from repository.user_repo import UserRepo

auth_handler = AuthHandler()
async def get_session():
    session = AsyncSessionFactory()
    try:
        yield session
    finally:
        await session.close()

async def get_auth_handler():
    return auth_handler

def get_user_id(
        iss:str = Depends(auth_handler.auth_access_dependency)
) -> str:
    return iss

async def get_current_user(
        user_id: str = Depends(get_user_id),
        session: AsyncSession = Depends(get_session)
) -> UserModel:
    async  with session.begin():
        user_repo = UserRepo(session)
        user: UserModel = await user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="该用户不存在")
        return user

async def get_super_user(
        current_user: UserModel = Depends(get_current_user)
) -> UserModel:
    if not current_user.is_superuser:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="权限不足, 无法访问 !")
    return current_user

def get_cache_instance():
    return HRCache()
