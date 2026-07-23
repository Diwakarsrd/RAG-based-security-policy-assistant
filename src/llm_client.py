"""
llm_client.py

Provider-agnostic LLM client for the generation step. Supports:

  - Groq (free tier, fast LLaMA/other open models) — good default if you
    don't want to spend anything to run this project end-to-end.
  - Anthropic (Claude) — used if you'd rather use Claude, or already
    have credits.

Provider is picked automatically based on which API key is set in the
environment. If both are set, Groq is preferred by default (it's free)
— set LLM_PROVIDER=anthropic to override.

Get a free Groq key at: https://console.groq.com/keys
"""

import os

DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"
DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5"


def get_provider():
    """Decide which provider to use based on env vars."""
    forced = os.environ.get("LLM_PROVIDER", "").strip().lower()
    if forced in ("groq", "anthropic"):
        return forced
    if os.environ.get("GROQ_API_KEY"):
        return "groq"
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    return None


def generate(system_prompt: str, user_prompt: str, max_tokens: int = 500) -> str:
    """
    Calls whichever provider is configured and returns the plain text
    response. Raises RuntimeError with a clear message if no provider
    is configured.
    """
    provider = get_provider()

    if provider is None:
        raise RuntimeError(
            "No LLM provider configured. Set GROQ_API_KEY (free — get one at "
            "https://console.groq.com/keys) or ANTHROPIC_API_KEY in your environment."
        )

    if provider == "groq":
        from groq import Groq
        client = Groq()  # reads GROQ_API_KEY from env
        model = os.environ.get("GROQ_MODEL", DEFAULT_GROQ_MODEL)
        response = client.chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content

    if provider == "anthropic":
        import anthropic
        client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env
        model = os.environ.get("ANTHROPIC_MODEL", DEFAULT_ANTHROPIC_MODEL)
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return "".join(
            block.text for block in response.content if getattr(block, "type", None) == "text"
        )

    raise RuntimeError(f"Unknown provider: {provider}")
