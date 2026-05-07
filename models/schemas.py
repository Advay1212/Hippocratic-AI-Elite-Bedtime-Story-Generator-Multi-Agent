from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Character(BaseModel):
    name: str
    role: Literal["protagonist", "supporting", "mentor"]
    trait: str


class StoryArc(BaseModel):
    opening: str
    challenge: str
    turning_point: str
    resolution: str
    closing_image: str


class StoryPlan(BaseModel):
    theme: str
    moral: str
    age_group: Literal["5-6", "7-8", "9-10"]
    tone: str
    setting: str
    characters: list[Character]
    story_arc: StoryArc
    reading_complexity: Literal["simple", "moderate", "rich"]
    estimated_length: Literal[
        "short (300-400 words)",
        "medium (500-700 words)",
        "long (800-1000 words)",
    ]


class SafetyEvaluation(BaseModel):
    # Keep legacy bounds for backward compatibility
    content_safety_score: int = Field(ge=0, le=25)
    emotional_safety_score: int = Field(ge=0, le=25)
    age_appropriateness_score: int = Field(ge=0, le=25)
    sleep_suitability_score: int = Field(ge=0, le=25)
    total_score: int = Field(ge=0, le=100)
    passed: bool
    automatic_fail: bool
    automatic_fail_reason: str | None

    strengths: list[str]
    issues: list[str]

    # NEW: structured, agent-actionable notes
    confidence: float = Field(ge=0.0, le=1.0)
    calibration_penalty: int = Field(ge=0, le=20, description="Anti-inflation penalty applied by the judge when evidence is weak")

    revision_guidance: str | None = None


class QualityEvaluation(BaseModel):
    coherence_score: int = Field(ge=0, le=20)
    character_score: int = Field(ge=0, le=20)
    pacing_score: int = Field(ge=0, le=20)
    emotional_resonance_score: int = Field(ge=0, le=20)
    creativity_score: int = Field(ge=0, le=20)
    total_score: int = Field(ge=0, le=100)
    passed: bool
    strengths: list[str]
    issues: list[str]
    revision_guidance: str | None = None

    # NEW anti-inflation / transparency fields
    confidence: float = Field(ge=0.0, le=1.0)
    calibration_penalty: int = Field(ge=0, le=20, description="Anti-inflation penalty applied by the judge when evidence is weak")


class PipelineResult(BaseModel):
    story_plan: StoryPlan
    final_story: str
    safety_eval: SafetyEvaluation
    quality_eval: QualityEvaluation
    iterations: int
    safety_score: int
    quality_score: int

