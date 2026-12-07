"""Token prices in USD per million tokens, from the Claude API pricing page (Dec 2026).

Cache writes are the 5 minute ones, which is what automatic caching uses.
Haiku 5.5 is priced by prompt length: a request over 100k prompt tokens
pays the higher rate for the whole request.
"""

from __future__ import annotations

from dataclasses import dataclass, field

MODELS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-5"}

# (prompt tokens up to, prices); None means no upper limit
PRICES = {
    "claude-sonnet-5-5": [
        (None, {"input": 2.00, "cache_write": 2.50, "cache_read": 0.10, "output": 10.00}),
    ],
    "claude-haiku-5-5": [
        (100_000, {"input": 0.10, "cache_write": 0.125, "cache_read": 0.01, "output": 0.50}),
        (None, {"input": 0.50, "cache_write": 0.625, "cache_read": 0.05, "output": 2.50}),
    ],
}


def resolve_model(name: str) -> str:
    return MODELS.get(name, name)


def request_cost(model: str, usage) -> float:
    inp = usage.input_tokens or 0
    write = getattr(usage, "cache_creation_input_tokens", 0) or 0
    read = getattr(usage, "cache_read_input_tokens", 0) or 0
    out = usage.output_tokens or 0
    prompt = inp + write + read
    for limit, p in PRICES[model]:
        if limit is None or prompt <= limit:
            break
    return (inp * p["input"] + write * p["cache_write"] + read * p["cache_read"] + out * p["output"]) / 1e6


@dataclass
class Usage:
    model: str
    requests: int = 0
    input: int = 0
    cache_write: int = 0
    cache_read: int = 0
    output: int = 0
    cost_usd: float = 0.0
    largest_prompt: int = 0
    per_request: list = field(default_factory=list)

    def add(self, usage) -> None:
        inp = usage.input_tokens or 0
        write = getattr(usage, "cache_creation_input_tokens", 0) or 0
        read = getattr(usage, "cache_read_input_tokens", 0) or 0
        out = usage.output_tokens or 0
        cost = request_cost(self.model, usage)
        self.requests += 1
        self.input += inp
        self.cache_write += write
        self.cache_read += read
        self.output += out
        self.cost_usd += cost
        self.largest_prompt = max(self.largest_prompt, inp + write + read)
        self.per_request.append({"input": inp, "cache_write": write, "cache_read": read, "output": out, "cost": round(cost, 5)})

    def to_dict(self) -> dict:
        return {
            "requests": self.requests,
            "input_tokens": self.input,
            "cache_write_tokens": self.cache_write,
            "cache_read_tokens": self.cache_read,
            "output_tokens": self.output,
            "largest_prompt_tokens": self.largest_prompt,
            "cost_usd": round(self.cost_usd, 4),
        }
