from __future__ import annotations
import json
from utils.openai_client import chat
from utils.helpers import load_prompt
from models.schemas import StoryPlan


def run(plan: StoryPlan) -> str:
    """
    Generate a complete bedtime story from a structured story plan.
    Returns raw story text — warm, calming, and age-appropriate.
    """
    system_prompt = load_prompt("storyteller_prompt.txt")
    user_message = (
        "Write a bedtime story using the following story plan.\n\n"
        f"Story Plan:\n{json.dumps(plan.model_dump(), indent=2)}\n\n"
        "Remember: write for a child who is already tucked in and ready for sleep. "
        f"Target age group: {plan.age_group}. "
        f"Reading complexity: {plan.reading_complexity}. "
        f"Target length: {plan.estimated_length}."
    )
    return chat(
        system_prompt=system_prompt,
        user_message=user_message,
        temperature=0.85,
        max_tokens=1800,
    )
