from fastapi_cache.backends.redis import RedisBackend

from core.single import SingletonMeta
from fastapi_cache import FastAPICache
from pydantic import BaseModel, EmailStr
from settings import settings


class InviteInfoSchema(BaseModel):
    email: EmailStr
    department_id: str
    invite_code: str


class HRCache(metaclass=SingletonMeta):
    # 邀请信息统一使用 invite 前缀，避免和项目里其他缓存 key 混在一起。
    invite_prefix = "invite"

    def __init__(self):
        # FastAPICache 的后端在 main.lifespan 启动阶段完成初始化；
        # 这里直接复用全局 RedisBackend，避免每次依赖注入都重新创建 Redis 连接。
        self.cache_backend: RedisBackend = FastAPICache.get_backend()

    async def set(self, key: str, value: str | bytes, ex: int | None = None):
        # ex 是 Redis key 的 TTL 秒数；传 None 表示不过期，适合少量全局缓存。
        # 邀请码这类临时凭证必须传过期时间，避免用户长期使用旧邀请链接。
        await self.cache_backend.set(key, value, expire=ex if ex else None)

    async def get(self, key: str):
        # 统一通过封装读取缓存，后续如果要加日志、命中率统计或降级逻辑，只需要改这里。
        value = await self.cache_backend.get(key)
        return value

    async def delete(self, key: str):
        # fastapi-cache2 的 clear 第一个位置参数是 namespace，不是 key；
        # 删除单个缓存时必须显式传 key，避免误按 namespace 清理缓存。
        await self.cache_backend.clear(key=key)

    async def set_invite_info(self, invite_info: InviteInfoSchema):
        # 邀请缓存按邮箱维度保存，保证同一个邮箱只对应一份最新的邀请码信息。
        key = f"{self.invite_prefix}{invite_info.email}"
        await self.set(key, invite_info.model_dump_json(), ex=settings.INVITE_CODE_EXPIRES)

    async def get_invite_info(self, email) -> InviteInfoSchema | None:
        # 读取邀请信息时只认 invite 前缀下的 key，避免把其他业务缓存误解析成邀请结构。
        key = f"{self.invite_prefix}{email}"
        invite_info_json = await self.get(key)
        if invite_info_json is not None:
            # Redis 里存的是 Pydantic JSON 字符串，取出后恢复成结构化对象，方便调用方使用字段。
            invite_info = InviteInfoSchema.model_validate_json(invite_info_json)
            return invite_info
        return None
