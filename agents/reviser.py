from __future__ import annotations
import json
from utils.openai_client import chat
from utils.helpers import load_prompt
from models.schemas import StoryPlan, SafetyEvaluation, QualityEvaluation


def run(
    plan: StoryPlan,
    story: str,
    safety_eval: SafetyEvaluation,
    quality_eval: QualityEvaluation,
) -> str:
    """
    Revise a story based on structured feedback from both judges.
    Preserves strengths while surgically addressing identified weaknesses.
    """
    system_prompt = load_prompt("revision_prompt.txt")

    # Build a rich, structured feedback brief for the reviser
    feedback_brief = {
        "story_plan": plan.model_dump(),
        "safety_feedback": {
            "total_score": safety_eval.total_score,
            "passed": safety_eval.passed,
            "strengths": safety_eval.strengths,
            "issues": safety_eval.issues,
            "revision_guidance": safety_eval.revision_guidance or "No safety issues found.",
        },
        "quality_feedback": {
            "total_score": quality_eval.total_score,
            "passed": quality_eval.passed,
            "dimension_scores": {
                "coherence": quality_eval.coherence_score,
                "character": quality_eval.character_score,
                "pacing": quality_eval.pacing_score,
                "emotional_resonance": quality_eval.emotional_resonance_score,
                "creativity": quality_eval.creativity_score,
            },
            "strengths": quality_eval.strengths,
            "issues": quality_eval.issues,
            "revision_guidance": quality_eval.revision_guidance or "No quality issues found.",
        },
    }

    user_message = (
        "Revise the following bedtime story based on the expert feedback provided.\n\n"
        f"Original Story:\n{story}\n\n"
        f"Expert Feedback:\n{json.dumps(feedback_brief, indent=2)}\n\n"
        "Produce a revised story that addresses all issues while preserving all strengths. "
        "The story must remain warm, calming, and appropriate for the target age group."
    )

    return chat(
        system_prompt=system_prompt,
        user_message=user_message,
        temperature=0.7,
        max_tokens=1800,
    )

