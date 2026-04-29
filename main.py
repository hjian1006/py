from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.user_router import router as user_router
from contextlib import asynccontextmanager
from redis import asyncio as aioredis
from settings import settings
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache import FastAPICache
# from . import models

@asynccontextmanager
async def lifespan(_: FastAPI):
    # FastAPI 的 lifespan 会包住整个应用生命周期：
    # yield 之前只在服务启动时执行一次，适合初始化 Redis、缓存、连接池这类全局资源。
    redis_client = aioredis.from_url(
        f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/0",
        encoding="utf-8",
        # fastapi-cache2 会把缓存内容按 bytes 存取；这里不自动解码，避免读取缓存时类型不一致。
        decode_responses=False,
    )

    # 将 Redis 注册为 fastapi-cache2 的缓存后端；prefix 用来隔离本项目的缓存 key，
    # 避免和同一个 Redis 库里其他业务的 key 命名冲突。
    cache_backend = RedisBackend(redis_client)
    FastAPICache.init(cache_backend, prefix="fastapi_cache")

    try:
        yield
    finally:
        # yield 之后会在服务关闭前执行，必须释放 Redis 连接，避免开发热重载或进程退出时残留连接。
        await redis_client.aclose()



app = FastAPI(lifespan=lifespan)

# 跨域允许
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router)
@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
