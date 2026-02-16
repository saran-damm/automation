from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    app_name: str = "Selenium LLM POC"

    selenium_headless: bool = Field(default=True)
    selenium_implicit_wait: int = Field(default=5)
    selenium_page_load_timeout: int = Field(default=30)
    selenium_script_timeout: int = Field(default=30)

    groq_api_key: str = Field(default="")
    llm_model: str = Field(default="openai/gpt-oss-120b")
    llm_provider: str = Field(default="groq")

    screenshots_dir: str = Field(default="artifacts/screenshots")

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()