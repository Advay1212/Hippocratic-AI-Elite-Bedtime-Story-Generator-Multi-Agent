from __future__ import annotations
import json
from utils.openai_client import chat_json
from utils.helpers import load_prompt
from models.schemas import StoryPlan, SafetyEvaluation, QualityEvaluation


def _build_eval_message(plan: StoryPlan, story: str) -> str:
    return (
        f"Story Plan:\n{json.dumps(plan.model_dump(), indent=2)}\n\n"
        f"Story Text:\n{story}"
    )


def run_safety_judge(plan: StoryPlan, story: str) -> SafetyEvaluation:
    """
    Evaluate the story for child safety, emotional appropriateness,
    age suitability, and sleep suitability.
    """
    system_prompt = load_prompt("safety_judge_prompt.txt")
    return chat_json(
        system_prompt=system_prompt,
        user_message=_build_eval_message(plan, story),
        schema=SafetyEvaluation,
        temperature=0.1,  # Low temperature for consistent, reliable safety judgments
        max_tokens=1000,
    )


def run_quality_judge(plan: StoryPlan, story: str) -> QualityEvaluation:
    """
    Evaluate the story for narrative quality: coherence, character,
    pacing, emotional resonance, and creativity.
    """
    system_prompt = load_prompt("quality_judge_prompt.txt")
    return chat_json(
        system_prompt=system_prompt,
        user_message=_build_eval_message(plan, story),
        schema=QualityEvaluation,
        temperature=0.2,
        max_tokens=1000,
    )
