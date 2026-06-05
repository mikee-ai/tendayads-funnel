"""Centralized config loader. All paths and runtime settings live here."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]          # build/ai_system/
BUILD_ROOT = REPO_ROOT.parent                              # build/
PROJECT_ROOT = BUILD_ROOT.parent                           # course root
EXTRACTED_DIR = BUILD_ROOT / "extracted"
TRANSCRIPTS_DIR = BUILD_ROOT / "transcripts"
DATA_DIR = REPO_ROOT / "data"
VECTOR_DB = DATA_DIR / "vector_db" / "kb.sqlite"
SESSIONS_DIR = DATA_DIR / "sessions"
ARTIFACTS_DIR = DATA_DIR / "artifacts"
SCREENSHOTS_DIR = DATA_DIR / "screenshots"
PROMPTS_DIR = REPO_ROOT / "src" / "prompts"
KNOWLEDGE_DIR = REPO_ROOT / "src" / "knowledge"
DOCTRINE_FILE = KNOWLEDGE_DIR / "operating_doctrine.md"
CONFIG_DIR = REPO_ROOT / "config"
MOAT_FILE = DATA_DIR / "MOAT.md"

Mode = Literal["assist", "auto"]


@dataclass
class Settings:
    mode: Mode = "assist"
    spend_cap_daily_usd: float = 50.0
    spend_cap_lifetime_usd: float = 1000.0
    target_cpl_usd: float = 5.0
    target_cpm_min: float = 7.0
    target_cpm_max: float = 30.0
    target_ctr_min: float = 0.005
    model_orchestrator: str = "claude-opus-4-7"
    model_subagent: str = "claude-sonnet-4-6"
    model_computer_use: str = "claude-sonnet-4-6"
    computer_use_beta: str = "computer-use-2025-01-24"


@dataclass
class Accounts:
    anthropic_api_key: str = ""
    meta_profile_dir: Path = Path.home() / ".cache" / "pmf-agent" / "chrome-meta"
    whatsapp_profile_dir: Path = Path.home() / ".cache" / "pmf-agent" / "chrome-whatsapp"
    chatgpt_profile_dir: Path = Path.home() / ".cache" / "pmf-agent" / "chrome-chatgpt"
    google_oauth_creds: Path = CONFIG_DIR / "google_oauth.json"
    ads_dashboard_sheet_id: str = ""
    leads_dashboard_sheet_id: str = ""
    meta_ad_account_ids: list[str] = field(default_factory=list)
    meta_page_id: str = ""
    whatsapp_number: str = ""


def load_settings() -> Settings:
    p = CONFIG_DIR / "settings.yaml"
    if not p.exists():
        return Settings()
    with p.open() as f:
        data = yaml.safe_load(f) or {}
    return Settings(**{k: v for k, v in data.items() if k in Settings.__dataclass_fields__})


def load_accounts() -> Accounts:
    p = CONFIG_DIR / "accounts.yaml"
    if not p.exists():
        return Accounts(anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY", ""))
    with p.open() as f:
        data = yaml.safe_load(f) or {}
    acc = Accounts()
    for k, v in data.items():
        if k in Accounts.__dataclass_fields__:
            field_type = Accounts.__dataclass_fields__[k].type
            if "Path" in str(field_type):
                v = Path(v).expanduser()
            setattr(acc, k, v)
    if not acc.anthropic_api_key:
        acc.anthropic_api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    return acc


SETTINGS = load_settings()
ACCOUNTS = load_accounts()

for d in (DATA_DIR, SESSIONS_DIR, ARTIFACTS_DIR, SCREENSHOTS_DIR, VECTOR_DB.parent):
    d.mkdir(parents=True, exist_ok=True)
