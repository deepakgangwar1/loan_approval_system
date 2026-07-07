"""Configuration management for Loan Approval System"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # API Configuration
    api_title: str = "Loan Approval System API"
    api_version: str = "1.0.0"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = False

    # Anthropic Claude Configuration
    anthropic_api_key: str = ""
    model_name: str = "claude-3-5-sonnet-20241022"

    # MySQL Database Configuration
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str = "Tek@12345"
    mysql_database: str = "loan_approval_system"

    # LangGraph Configuration
    max_iterations: int = 100
    timeout_seconds: int = 300

    # Logging
    log_level: str = "INFO"
    log_file: Optional[str] = None

    # Streamlit Configuration
    streamlit_page_icon: str = "🏦"
    streamlit_layout: str = "wide"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        protected_namespaces = ("settings_",)


settings = Settings()
