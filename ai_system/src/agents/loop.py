"""The shared agent loop. One function drives any subagent: it calls Claude
in a multi-turn tool-use loop until the model says it's done.

Used by the orchestrator (no Computer Use) and the launcher / lead-responder
(with Computer Use). Mirrors the canonical Anthropic Computer Use sample.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from anthropic import Anthropic

from src.browser import computer_use as cu
from src.config import ACCOUNTS, DOCTRINE_FILE, PROMPTS_DIR, SESSIONS_DIR, SETTINGS
from src.tools import kb_lesson, kb_search, operator_state


LOCAL_TOOL_SCHEMAS: list[dict[str, Any]] = [
    kb_search.TOOL_SCHEMA,
    kb_lesson.TOOL_SCHEMA,
    operator_state.READ_SCHEMA,
    operator_state.UPDATE_SCHEMA,
]

LOCAL_TOOL_DISPATCH: dict[str, Callable[..., str]] = {
    "kb_search": kb_search.run,
    "kb_lesson": kb_lesson.run,
    "operator_state_read": operator_state.read,
    "operator_state_update_section": operator_state.update_section,
}


@dataclass
class AgentSpec:
    name: str                                  # 'orchestrator', 'campaign_launcher', etc.
    system_prompt_file: str                    # path under PROMPTS_DIR
    model: str = ""                            # falls back to settings
    use_computer: bool = False                 # adds the computer_20250124 tool
    extra_tools: list[dict[str, Any]] = field(default_factory=list)
    extra_dispatch: dict[str, Callable[..., str]] = field(default_factory=dict)
    max_iters: int = 50


def _system_prompt(spec: AgentSpec) -> str:
    base = (PROMPTS_DIR / spec.system_prompt_file).read_text(encoding="utf-8")
    doctrine = DOCTRINE_FILE.read_text(encoding="utf-8")
    mode_note = (
        f"\n\n## Current operating mode\n\nYou are running in `{SETTINGS.mode}` mode. "
        "In `assist` mode, pause for explicit user confirmation before any mutating "
        "action. In `auto` mode, log the intent and proceed within configured caps."
    )
    return f"{base}\n\n---\n\n# Satya's Doctrine\n\n{doctrine}{mode_note}"


def _dispatch_local(name: str, args: dict[str, Any], extra: dict[str, Callable]) -> str:
    fn = LOCAL_TOOL_DISPATCH.get(name) or extra.get(name)
    if not fn:
        return f"(no such tool: {name})"
    try:
        result = fn(**args)
    except Exception as e:  # noqa: BLE001
        return f"(tool error: {e})"
    return result if isinstance(result, str) else json.dumps(result)


def _log_turn(session_id: str, turn: dict[str, Any]) -> None:
    path = SESSIONS_DIR / f"{session_id}.jsonl"
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(turn) + "\n")


def run(
    spec: AgentSpec,
    user_message: str,
    *,
    session_id: str | None = None,
) -> str:
    client = Anthropic(api_key=ACCOUNTS.anthropic_api_key)
    model = spec.model or (
        SETTINGS.model_computer_use if spec.use_computer else SETTINGS.model_subagent
    )
    session_id = session_id or f"{spec.name}-{int(time.time())}"

    tools: list[dict[str, Any]] = list(LOCAL_TOOL_SCHEMAS) + list(spec.extra_tools)
    if spec.use_computer:
        tools.append(cu.COMPUTER_TOOL_DEFINITION)

    betas: list[str] = []
    if spec.use_computer:
        betas.append(SETTINGS.computer_use_beta)

    messages: list[dict[str, Any]] = [{"role": "user", "content": user_message}]
    _log_turn(session_id, {"role": "user", "content": user_message})

    final_text: list[str] = []

    for _ in range(spec.max_iters):
        kwargs: dict[str, Any] = {
            "model": model,
            "max_tokens": 4096,
            "system": _system_prompt(spec),
            "tools": tools,
            "messages": messages,
        }
        if betas:
            kwargs["betas"] = betas
            response = client.beta.messages.create(**kwargs)
        else:
            response = client.messages.create(**kwargs)

        _log_turn(session_id, {"role": "assistant", "stop_reason": response.stop_reason})

        assistant_blocks: list[dict[str, Any]] = []
        tool_results: list[dict[str, Any]] = []

        for block in response.content:
            if block.type == "text":
                final_text.append(block.text)
                assistant_blocks.append({"type": "text", "text": block.text})
            elif block.type == "tool_use":
                assistant_blocks.append({
                    "type": "tool_use",
                    "id": block.id,
                    "name": block.name,
                    "input": block.input,
                })
                if block.name == "computer":
                    res = cu.execute(**block.input)
                    content: list[dict[str, Any]] = []
                    if res.output:
                        content.append({"type": "text", "text": res.output})
                    if res.error:
                        content.append({"type": "text", "text": f"ERROR: {res.error}"})
                    if res.base64_image:
                        content.append({
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": res.base64_image,
                            },
                        })
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": content,
                        "is_error": bool(res.error),
                    })
                else:
                    out = _dispatch_local(block.name, block.input or {}, spec.extra_dispatch)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": out,
                    })

        messages.append({"role": "assistant", "content": assistant_blocks})

        if response.stop_reason == "end_turn" or not tool_results:
            break

        messages.append({"role": "user", "content": tool_results})

    return "\n".join(final_text)
