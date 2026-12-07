"""The agent loop: send, run whatever tools the model asked for, send the results back, repeat."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

from .models import CrashReport, TriageResult
from .pricing import Usage, resolve_model
from .prompts import KICKOFF, NUDGE, PROMPTS
from .tools import TOOLS, Toolbox

MAX_TOKENS = 16_000  # per response, thinking included. Above ~21k the SDK wants streaming


@dataclass
class AgentConfig:
    model: str = "haiku"
    prompt: str = "v2"
    effort: str = "medium"
    max_turns: int = 40
    max_cost_usd: float = 1.50


def run_agent(reports: list[CrashReport], client, cfg: AgentConfig, transcript: Path | None = None) -> TriageResult:
    model = resolve_model(cfg.model)
    box = Toolbox(reports)
    usage = Usage(model)
    log = transcript.open("w") if transcript else None
    users = len({r.user_id for r in reports})
    messages: list[dict] = [{"role": "user", "content": KICKOFF.format(n=len(reports), users=users)}]

    start = time.monotonic()
    stopped = "max_turns"
    nudged = False
    turns = 0
    try:
        for turns in range(1, cfg.max_turns + 1):
            resp = client.messages.create(
                model=model,
                max_tokens=MAX_TOKENS,
                system=PROMPTS[cfg.prompt],
                tools=TOOLS,
                messages=messages,
                cache_control={"type": "ephemeral"},  # automatic caching, the history gets re-sent every turn
                output_config={"effort": cfg.effort},
            )
            usage.add(resp.usage)
            # send the content back exactly as it came, thinking blocks included
            messages.append({"role": "assistant", "content": resp.content})

            calls = [b for b in resp.content if b.type == "tool_use"]
            results = []
            entry = {"turn": turns, "stop_reason": resp.stop_reason,
                     "text": [b.text for b in resp.content if b.type == "text"], "calls": []}
            for b in calls:
                out, is_error = box.call(b.name, b.input)
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": out, "is_error": is_error})
                entry["calls"].append({"tool": b.name, "input": b.input, "error": is_error, "result": out[:400]})
            entry["usage"] = usage.per_request[-1]
            if log:
                log.write(json.dumps(entry, default=str) + "\n")

            if box.finished:
                stopped = "finished"
                break
            if usage.cost_usd > cfg.max_cost_usd:
                stopped = "cost_cap"
                break
            if results:
                messages.append({"role": "user", "content": results})
                continue
            if resp.stop_reason in ("max_tokens", "refusal"):
                stopped = resp.stop_reason
                break
            # it stopped talking without calling finish, give it one push
            if nudged:
                stopped = "no_finish"
                break
            nudged = True
            messages.append({"role": "user", "content": NUDGE})
    finally:
        if log:
            log.close()

    result = box.result()
    result.meta = {
        "method": "agent",
        "model": model,
        "prompt": cfg.prompt,
        "effort": cfg.effort,
        "stopped": stopped,
        "turns": turns,
        "tool_calls": dict(box.calls),
        "seconds": round(time.monotonic() - start, 1),
        "usage": usage.to_dict(),
    }
    return result
