from fastapi import APIRouter,Depends
from schemas.user_schemas import UserLogin,UserLoginRespSchema
from dependencies import get_session,get_auth_handler,AuthHandler
from models import AsyncSession
from repository.user_repo import UserRepo
from models.user import UserModel
from fastapi.exceptions import HTTPException
from fastapi import status
router = APIRouter(prefix="/user", tags=["user"])

@router.post("/login",summary="登陆",response_model=UserLoginRespSchema)
async def login(
        login_data: UserLogin,
        session: AsyncSession = Depends(get_session),
        auth_handler: AuthHandler = Depends(get_auth_handler),
):
    # 开启事务
    async with session.begin():
        user_repo = UserRepo(session)
        user: UserModel = await user_repo.get_by_email(str(login_data.email))
        if not user:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="该用户不存在")

        if not user.check_password(login_data.password):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="邮箱或密码错误")

#       3 生成jwtoken
        tokens = auth_handler.encode_login_token(user.id)
        return {
            "access_token": tokens["access_token"],
            "refresh_token": tokens["refresh_token"],
            "user": user
        }
