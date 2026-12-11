"""
ORIEN Project Configuration Module
"""

PROJECT_NAME = "ORIEN"
FULL_NAME = "Operational Reasoning & Intelligent Engine Network"
TAGLINE = "Enterprise Hybrid Decision Intelligence & Risk Governance Platform"
VERSION = "2.0.0"
AUTHOR = "Başak Erdem"
LANGUAGE = "Bilingual (EN / TR)"
STATUS = "Enterprise v2.0"

# Hybrid AI & Local Fallback Configuration
DEFAULT_CLOUD_PROVIDER = "groq"
DEFAULT_LOCAL_PROVIDER = "ollama"
DEFAULT_OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "qwen2.5:0.5b"
OLLAMA_TIMEOUT_SECONDS = 120

# Security & PII Governance Configuration
ENABLE_PII_MASKING_DEFAULT = True
ENABLE_PROMPT_INJECTION_GUARD_DEFAULT = True