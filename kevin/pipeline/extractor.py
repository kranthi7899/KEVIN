import json
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from kevin.schemas.memory_unit import MemoryUnit

load_dotenv()

_PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "extractor.md"
_client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


def _load_prompt() -> str:
    return _PROMPT_PATH.read_text()


def _parse_response(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
    return json.loads(text)


def extract(chunk: str) -> MemoryUnit:
    system_prompt = _load_prompt()

    response = _client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": chunk}],
    )

    raw = response.content[0].text
    data = _parse_response(raw)

    return MemoryUnit(
        source_content=chunk,
        domain=data.get("domain", ""),
        knowledge_type=data.get("knowledge_type", "concept"),
        user_representation=data.get("user_representation", ""),
        depth_signal=data.get("depth_signal", "surface"),
    )
