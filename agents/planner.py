from __future__ import annotations
from utils.openai_client import chat_json
from utils.helpers import load_prompt
from models.schemas import StoryPlan


def run(user_request: str) -> StoryPlan:
    """
    Transform a raw user story request into a structured story plan.
    Uses JSON mode to guarantee a parseable, schema-valid output.
    """
    system_prompt = load_prompt("planner_prompt.txt")
    user_message = (
        f"User's story request:\n\n\"{user_request}\"\n\n"
        "Generate a complete story plan for this request."
    )
    return chat_json(
        system_prompt=system_prompt,
        user_message=user_message,
        schema=StoryPlan,
        temperature=0.6,
        max_tokens=1200,
    )
