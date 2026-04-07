"""Prompt loaders for the Persona agent."""

from kevin.config import PROMPTS_DIR


def load_event_detection_prompt(content: str) -> str:
    template = (PROMPTS_DIR / "persona_event_detection.md").read_text()
    return template.replace("[USER PROVIDES NOTES HERE]", content)


def load_signal_typing_prompt(content: str) -> str:
    template = (PROMPTS_DIR / "persona_signal_typing.md").read_text()
    return template.replace("[USER PROVIDES CONTENT HERE]", content)
