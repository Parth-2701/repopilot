from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    github_token: str = ""
    github_api_version: str = "2026-03-10"
    database_path: str = "./repopilot.db"
    frontend_origin: str = "http://localhost:3000"
    max_agent_iterations: int = 8
    max_tool_calls_per_run: int = 10
    max_llm_requests_per_run: int = 14
    triage_batch_size: int = 25
    max_body_chars_per_issue: int = 1500
    duplicate_similarity_threshold: float = 0.25


settings = Settings()
