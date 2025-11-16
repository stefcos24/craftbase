from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    secret_key: str
    algorithm: str
    expiration_token_lifetime: int = 15
    refresh_token_lifetime_days: int = 7
    database_url: str
    sync_database_url: str
    test_database_url: str
    admin_email: str
    admin_password: str
    class Config:
        env_file = ".env"

settings = Settings()
