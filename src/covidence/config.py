import os
from pathlib import Path
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    llm_base_url: str = os.getenv("LLM_BASE_URL", "http://192.168.17.42:8080")
    llm_model: str = os.getenv("LLM_MODEL", "unsloth/Qwen3.5-9B-GGUF:Q4_K_M")
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.0"))
    llm_max_tokens: int = int(os.getenv("LLM_MAX_TOKENS", "1024"))
    llm_timeout: int = int(os.getenv("LLM_TIMEOUT", "120"))
    ebm_nlp_dir: Path = Path(os.getenv("EBM_NLP_DIR", "/workspace/data/ebm_nlp"))
    repo_root: Path = Path(__file__).resolve().parents[2]


settings = Settings()
