"""Configuration settings for the Plate Assure MCP Server."""

import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Server configuration settings."""
    
    plate_assure_api_url: str = os.getenv("PLATE_ASSURE_API_URL", "http://localhost:8085")
    request_timeout: int = int(os.getenv("REQUEST_TIMEOUT", "30"))
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Authentication settings for machine-to-machine access
    auth_enabled: bool = os.getenv("AUTH_ENABLED", "true").lower() in ("true", "1", "yes")
    
    # Option 1: API Key based auth (simple)
    api_key: str = os.getenv("PLATE_API_KEY", "")
    
    # Option 2: OAuth Client Credentials (machine-to-machine)
    oauth_client_id: str = os.getenv("OAUTH_CLIENT_ID", "")
    oauth_client_secret: str = os.getenv("OAUTH_CLIENT_SECRET", "")
    oauth_token_url: str = os.getenv("OAUTH_TOKEN_URL", "http://localhost:9000/application/o/token/")
    oauth_scope: str = os.getenv("OAUTH_SCOPE", "")
    
    # Option 3: Service Account JWT (pre-signed token)
    service_token: str = os.getenv("SERVICE_TOKEN", "")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
