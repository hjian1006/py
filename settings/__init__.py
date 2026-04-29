from datetime import timedelta
from pydantic_settings import BaseSettings
from pydantic import computed_field
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Settings(BaseSettings):
    # DB
    DB_USERNAME: str = "postgres"
    DB_PASSWORD: str = "123456"
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 5433
    DB_NAME: str = "hr_system"

    JWT_SECRET_KEY: str = 'xiaobai'
    JWT_ACCESS_TOKEN_EXPIRES: timedelta = timedelta(days=365)
    JWT_REFRESH_TOKEN_EXPIRES: timedelta = timedelta(days=365)

    # Redis 配置：当前主要用于验证码/邀请信息等短期缓存，不存放需要长期持久化的业务数据。
    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379
    # 邀请码缓存有效期，单位是秒；RedisBackend.set 的 expire 参数需要 int 秒数。
    # 这里表示 2 天，写成乘法是为了避免把 60**24 误当成“60 秒 * 24 小时”。
    INVITE_CODE_EXPIRES: int = 60 * 60 * 24 * 2

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql+psycopg://{self.DB_USERNAME}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"


settings = Settings()
