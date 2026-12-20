from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GRPC_PORT: int = 50051

    class Config:
        env_file = ".env"


settings = Settings()