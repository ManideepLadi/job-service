from pydantic_settings import BaseSettings


class Settings(BaseSettings):
        app_name:str = "job-service"
        log_level:str = "INFO"
        worker_count: int = 2
        upstream_url: str = "https://httpbin.org/post"
        upstream_timeout_seconds: float = 5.0
        max_retries: int = 3

        class Config:
            env_file = ".env"

settings = Settings()