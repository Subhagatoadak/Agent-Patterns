"""Provider-agnostic LLM abstraction used by every pattern in this repo.

Each pattern implementation talks to models through the `Provider` interface
below instead of calling a vendor SDK directly. That is what makes the
benchmark harness able to run the *same* pattern logic against Anthropic,
OpenAI, Gemini, and local Ollama models and compare KPIs apples-to-apples.

Message format (provider-agnostic, used by every pattern's agent code):

    {"role": "user", "content": "..."}
    {"role": "assistant", "content": "...", "tool_calls": [ToolCall, ...]}
    {"role": "tool", "tool_call_id": "...", "name": "...", "content": "..."}

Tool schema format (provider-agnostic, converted per-vendor internally):

    {"name": "get_weather", "description": "...", "parameters": {<json schema>}}

There is intentionally no mock/fake provider here. Every class in this file
makes a real network call to a real vendor API or local Ollama daemon. If a
key is missing, construction raises immediately with a clear error instead
of silently returning canned data - benchmark results must never be
confused with simulated ones.
"""

from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Optional


# --------------------------------------------------------------------------
# Shared data types
# --------------------------------------------------------------------------


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass
class ProviderResponse:
    text: str
    tool_calls: list[ToolCall]
    input_tokens: int
    output_tokens: int
    latency_s: float
    provider: str
    model: str
    raw: Any = None

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass
class UsageTracker:
    """Accumulates every ProviderResponse produced during one pattern run.

    Pattern agent code calls `tracker.record(resp)` after each
    `provider.generate(...)` call; the benchmark harness reads the totals
    off the tracker afterward to compute latency/token/cost KPIs.
    """

    calls: list[ProviderResponse] = field(default_factory=list)

    def record(self, resp: ProviderResponse) -> ProviderResponse:
        self.calls.append(resp)
        return resp

    @property
    def num_llm_calls(self) -> int:
        return len(self.calls)

    @property
    def input_tokens(self) -> int:
        return sum(c.input_tokens for c in self.calls)

    @property
    def output_tokens(self) -> int:
        return sum(c.output_tokens for c in self.calls)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    @property
    def total_latency_s(self) -> float:
        return sum(c.latency_s for c in self.calls)


# --------------------------------------------------------------------------
# Provider interface
# --------------------------------------------------------------------------


class Provider:
    """Base interface every vendor adapter implements."""

    name: str = "base"

    def generate(
        self,
        messages: list[dict],
        model: str,
        *,
        tools: Optional[list[dict]] = None,
        system: Optional[str] = None,
        max_tokens: int = 1024,
        temperature: float = 0.2,
    ) -> ProviderResponse:
        raise NotImplementedError


class AnthropicProvider(Provider):
    name = "anthropic"

    def __init__(self, api_key: Optional[str] = None):
        import anthropic  # local import: keeps `import common.providers` cheap

        key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and fill it in."
            )
        self.client = anthropic.Anthropic(api_key=key)

    @staticmethod
    def _to_native_messages(messages: list[dict]) -> list[dict]:
        native = []
        for m in messages:
            role = m["role"]
            if role == "user":
                native.append({"role": "user", "content": m["content"]})
            elif role == "assistant":
                content = []
                if m.get("content"):
                    content.append({"type": "text", "text": m["content"]})
                for tc in m.get("tool_calls", []):
                    content.append(
                        {"type": "tool_use", "id": tc.id, "name": tc.name, "input": tc.arguments}
                    )
                native.append({"role": "assistant", "content": content})
            elif role == "tool":
                native.append(
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": m["tool_call_id"],
                                "content": str(m["content"]),
                            }
                        ],
                    }
                )
        return native

    @staticmethod
    def _to_native_tools(tools: Optional[list[dict]]) -> Optional[list[dict]]:
        if not tools:
            return None
        return [
            {"name": t["name"], "description": t.get("description", ""), "input_schema": t["parameters"]}
            for t in tools
        ]

    def generate(self, messages, model, *, tools=None, system=None, max_tokens=1024, temperature=0.2):
        start = time.monotonic()
        kwargs: dict = dict(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=self._to_native_messages(messages),
        )
        if system:
            kwargs["system"] = system
        native_tools = self._to_native_tools(tools)
        if native_tools:
            kwargs["tools"] = native_tools

        resp = self.client.messages.create(**kwargs)
        latency = time.monotonic() - start

        text_parts, tool_calls = [], []
        for block in resp.content:
            if block.type == "text":
                text_parts.append(block.text)
            elif block.type == "tool_use":
                tool_calls.append(ToolCall(id=block.id, name=block.name, arguments=block.input))

        return ProviderResponse(
            text="".join(text_parts),
            tool_calls=tool_calls,
            input_tokens=resp.usage.input_tokens,
            output_tokens=resp.usage.output_tokens,
            latency_s=latency,
            provider=self.name,
            model=model,
            raw=resp,
        )


class OpenAIProvider(Provider):
    name = "openai"

    def __init__(self, api_key: Optional[str] = None):
        import openai

        key = api_key or os.environ.get("OPENAI_API_KEY")
        if not key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Copy .env.example to .env and fill it in."
            )
        self.client = openai.OpenAI(api_key=key)

    @staticmethod
    def _to_native_messages(messages: list[dict], system: Optional[str]) -> list[dict]:
        native = []
        if system:
            native.append({"role": "system", "content": system})
        for m in messages:
            role = m["role"]
            if role == "user":
                native.append({"role": "user", "content": m["content"]})
            elif role == "assistant":
                msg: dict = {"role": "assistant", "content": m.get("content") or None}
                if m.get("tool_calls"):
                    msg["tool_calls"] = [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {"name": tc.name, "arguments": json.dumps(tc.arguments)},
                        }
                        for tc in m["tool_calls"]
                    ]
                native.append(msg)
            elif role == "tool":
                native.append(
                    {"role": "tool", "tool_call_id": m["tool_call_id"], "content": str(m["content"])}
                )
        return native

    @staticmethod
    def _to_native_tools(tools: Optional[list[dict]]) -> Optional[list[dict]]:
        if not tools:
            return None
        return [
            {
                "type": "function",
                "function": {
                    "name": t["name"],
                    "description": t.get("description", ""),
                    "parameters": t["parameters"],
                },
            }
            for t in tools
        ]

    def generate(self, messages, model, *, tools=None, system=None, max_tokens=1024, temperature=0.2):
        start = time.monotonic()
        kwargs: dict = dict(
            model=model,
            messages=self._to_native_messages(messages, system),
            max_completion_tokens=max_tokens,
            temperature=temperature,
        )
        native_tools = self._to_native_tools(tools)
        if native_tools:
            kwargs["tools"] = native_tools

        resp = self.client.chat.completions.create(**kwargs)
        latency = time.monotonic() - start

        choice = resp.choices[0].message
        tool_calls = [
            ToolCall(id=tc.id, name=tc.function.name, arguments=json.loads(tc.function.arguments or "{}"))
            for tc in (choice.tool_calls or [])
        ]

        return ProviderResponse(
            text=choice.content or "",
            tool_calls=tool_calls,
            input_tokens=resp.usage.prompt_tokens,
            output_tokens=resp.usage.completion_tokens,
            latency_s=latency,
            provider=self.name,
            model=model,
            raw=resp,
        )


class GeminiProvider(Provider):
    name = "gemini"

    def __init__(self, api_key: Optional[str] = None):
        from google import genai

        key = api_key or os.environ.get("GOOGLE_API_KEY")
        if not key:
            raise RuntimeError(
                "GOOGLE_API_KEY is not set. Copy .env.example to .env and fill it in."
            )
        self.client = genai.Client(api_key=key)

    @staticmethod
    def _to_native_contents(messages: list[dict]):
        from google.genai import types

        contents = []
        for m in messages:
            role = m["role"]
            if role == "user":
                contents.append(types.Content(role="user", parts=[types.Part(text=m["content"])]))
            elif role == "assistant":
                parts = []
                if m.get("content"):
                    parts.append(types.Part(text=m["content"]))
                for tc in m.get("tool_calls", []):
                    parts.append(types.Part(function_call=types.FunctionCall(name=tc.name, args=tc.arguments)))
                contents.append(types.Content(role="model", parts=parts))
            elif role == "tool":
                contents.append(
                    types.Content(
                        role="user",
                        parts=[
                            types.Part(
                                function_response=types.FunctionResponse(
                                    name=m["name"], response={"result": m["content"]}
                                )
                            )
                        ],
                    )
                )
        return contents

    @staticmethod
    def _to_native_tools(tools: Optional[list[dict]]):
        if not tools:
            return None
        from google.genai import types

        declarations = [
            types.FunctionDeclaration(
                name=t["name"], description=t.get("description", ""), parameters=t["parameters"]
            )
            for t in tools
        ]
        return [types.Tool(function_declarations=declarations)]

    def generate(self, messages, model, *, tools=None, system=None, max_tokens=1024, temperature=0.2):
        from google.genai import types

        start = time.monotonic()
        config = types.GenerateContentConfig(
            system_instruction=system,
            max_output_tokens=max_tokens,
            temperature=temperature,
            tools=self._to_native_tools(tools),
        )
        resp = self.client.models.generate_content(
            model=model, contents=self._to_native_contents(messages), config=config
        )
        latency = time.monotonic() - start

        text_parts, tool_calls = [], []
        candidate_parts = resp.candidates[0].content.parts if resp.candidates else []
        for part in candidate_parts:
            if getattr(part, "text", None):
                text_parts.append(part.text)
            fc = getattr(part, "function_call", None)
            if fc:
                tool_calls.append(ToolCall(id=str(uuid.uuid4()), name=fc.name, arguments=dict(fc.args or {})))

        usage = resp.usage_metadata
        return ProviderResponse(
            text="".join(text_parts),
            tool_calls=tool_calls,
            input_tokens=getattr(usage, "prompt_token_count", 0) or 0,
            output_tokens=getattr(usage, "candidates_token_count", 0) or 0,
            latency_s=latency,
            provider=self.name,
            model=model,
            raw=resp,
        )


class OllamaProvider(Provider):
    """Local, provider-cost-free models via the Ollama daemon's /api/chat endpoint."""

    name = "ollama"

    def __init__(self, host: Optional[str] = None):
        self.host = (host or os.environ.get("OLLAMA_HOST") or "http://localhost:11434").rstrip("/")

    @staticmethod
    def _to_native_messages(messages: list[dict], system: Optional[str]) -> list[dict]:
        native = []
        if system:
            native.append({"role": "system", "content": system})
        for m in messages:
            role = m["role"]
            if role == "user":
                native.append({"role": "user", "content": m["content"]})
            elif role == "assistant":
                msg: dict = {"role": "assistant", "content": m.get("content") or ""}
                if m.get("tool_calls"):
                    msg["tool_calls"] = [
                        {"function": {"name": tc.name, "arguments": tc.arguments}} for tc in m["tool_calls"]
                    ]
                native.append(msg)
            elif role == "tool":
                native.append({"role": "tool", "content": str(m["content"])})
        return native

    @staticmethod
    def _to_native_tools(tools: Optional[list[dict]]):
        if not tools:
            return None
        return [
            {
                "type": "function",
                "function": {
                    "name": t["name"],
                    "description": t.get("description", ""),
                    "parameters": t["parameters"],
                },
            }
            for t in tools
        ]

    def generate(self, messages, model, *, tools=None, system=None, max_tokens=1024, temperature=0.2):
        import requests

        start = time.monotonic()
        payload: dict = {
            "model": model,
            "messages": self._to_native_messages(messages, system),
            "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        }
        native_tools = self._to_native_tools(tools)
        if native_tools:
            payload["tools"] = native_tools

        r = requests.post(f"{self.host}/api/chat", json=payload, timeout=120)
        r.raise_for_status()
        data = r.json()
        latency = time.monotonic() - start

        message = data.get("message", {})
        tool_calls = [
            ToolCall(id=str(uuid.uuid4()), name=tc["function"]["name"], arguments=tc["function"].get("arguments", {}))
            for tc in message.get("tool_calls", []) or []
        ]

        return ProviderResponse(
            text=message.get("content", ""),
            tool_calls=tool_calls,
            input_tokens=data.get("prompt_eval_count", 0) or 0,
            output_tokens=data.get("eval_count", 0) or 0,
            latency_s=latency,
            provider=self.name,
            model=model,
            raw=data,
        )


# --------------------------------------------------------------------------
# Registry / factory
# --------------------------------------------------------------------------

PROVIDER_DEFAULT_MODELS = {
    "anthropic": "claude-sonnet-4-5",
    "openai": "gpt-4.1",
    "gemini": "gemini-2.0-flash",
    "ollama": "llama3.1",
}

_PROVIDER_CLASSES: dict[str, Callable[[], Provider]] = {
    "anthropic": AnthropicProvider,
    "openai": OpenAIProvider,
    "gemini": GeminiProvider,
    "ollama": OllamaProvider,
}


def get_provider(name: str) -> Provider:
    """Construct a provider adapter by name ('anthropic'|'openai'|'gemini'|'ollama').

    Raises immediately if required credentials are missing - callers should
    let this exception surface (or catch it to skip that provider), never
    substitute a stub response for it.
    """
    if name not in _PROVIDER_CLASSES:
        raise ValueError(f"Unknown provider '{name}'. Known providers: {sorted(_PROVIDER_CLASSES)}")
    return _PROVIDER_CLASSES[name]()


def default_model_for(name: str) -> str:
    env_override = os.environ.get(f"{name.upper()}_MODEL")
    return env_override or PROVIDER_DEFAULT_MODELS[name]
