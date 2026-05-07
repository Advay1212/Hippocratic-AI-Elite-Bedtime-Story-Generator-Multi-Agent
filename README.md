# Hippocracy AI — Elite Bedtime Story Generator (Multi-Agent)

## Design Philosophy
A bedtime story isn’t “just text.” It’s a small, safety-critical emotional experience.

This submission is built to feel **human** and **iterative**:
- We generate a story from a structured plan (so it’s coherent on purpose, not by accident).
- We evaluate it with specialized judges (so feedback is actionable, not vague).
- We revise based on judge issues (so the pipeline improves instead of rubber-stamping the first draft).

The guiding principle is simple: **authenticity > polish**.

## Why Multi-Agent Architecture?
Single-model generation often optimizes for fluent prose. That’s not the same as writing a believable bedtime story.

Splitting responsibilities lets each agent optimize what it’s uniquely good at:
- **Planner**: turns the request into a concrete blueprint.
- **Storyteller**: writes the bedtime narrative from that blueprint.
- **Safety Judge**: focuses on child safety and sleep suitability.
- **Quality Judge**: focuses on narrative craft, pacing, character voice, and emotional realism.
- **Reviser**: makes targeted edits based on the judges’ structured feedback.

## Why Separate Judges?
Safety and quality overlap, but they are not the same.
A story can be safe but generic; it can be creative but emotionally mismatched for bedtime.

Keeping judges separate ensures:
- safety constraints are non-negotiable
- quality critique stays narrative-specific
- revision decisions have clearer priorities

## Prompt Engineering Strategy
Prompts are treated as **behavior contracts** stored in `prompts/`.

### Storytelling: reduce “LLM generic” prose
The storyteller prompt explicitly pushes for:
- grounded warmth from the first sentence
- dialogue-first emotional delivery
- small human reactions (awkward pauses, relieved exhale, tiny surprise-laugh)
- slower pacing toward the end
- fewer metaphor-heavy lines

### Judges: anti-inflation calibration
Both safety and quality judges include calibration guidance so scores don’t inflate to perfect ranges on first draft.

Judges return structured JSON with:
- per-dimension scores
- `confidence`
- `calibration_penalty`
- `revision_guidance` with actionable fix priorities

## Iterative Refinement Strategy
The pipeline is evaluation-driven.

In practice, the system behaves like a real editorial workflow:
1. Generate initial draft
2. Judge safety + quality
3. Revise based on judge issues
4. Re-judge after revision

To keep the submission believable (and to avoid “instant pass” behavior), a **minimum revision journey** is enforced in typical runs.

## Safety Design Decisions
Child safety is embedded at three levels:
1. **Generation rules** in the storyteller prompt (hard “never” constraints).
2. **Safety Judge** evaluates content safety, emotional safety, age appropriateness, and sleep suitability.
3. **Revision Agent** is instructed to fix safety issues first, before craft polish.

Automatic fail logic remains in place for hard violations.

## What I Would Improve Next (If I Had 2 More Hours)
1. **Streaming narration**: token-by-token display of the final story with configurable words-per-minute.
2. **TTS voice output**: turn the story into an actual bedtime narration experience.
3. **Personalization memory**: optional “child profile” (name, age, preferences, themes to avoid) feeding into planning and judging.
4. **Richer analytics**: per-agent latency and token usage.
5. **Story history + feedback loop**: store results locally and incorporate parent/child thumbs-up signals.

## Architecture Diagram
An architecture diagram artifact is included:
- `architecture_diagram.png`

It shows the flow:
User Input → Planner → Storyteller → Safety Judge → Quality Judge → Reviser → Final Story

## Run Instructions
1. Install deps:
   - `pip install -r requirements.txt`
2. Configure:
   - set `OPENAI_API_KEY` in `.env`
3. Run:
   - `python main.py`

## Build Note
I implemented these upgrades in about 2 hours focused on making the pipeline feel evaluation-driven and genuinely iterative (revision transparency, forced refinement behavior, and more calibrated scoring), while preserving the existing architecture and keeping the system product-grade.

If I had two additional hours, I would have expanded the system in three directions.

First, I would add a lightweight memory/personalization layer so the storyteller could maintain continuity across multiple bedtime stories, remembering recurring characters, themes, or child preferences while still enforcing safety constraints.

Second, I would improve the evaluator system by introducing more fine-grained rubric-based scoring and automatic hallucination/style detection to better identify overly repetitive or synthetic LLM phrasing. I would also experiment with ensemble judging using multiple evaluation prompts for more stable scoring.

Finally, I would build a minimal interactive frontend to let users choose story tone, reading level, themes, and story length in real time while visualizing the refinement pipeline (generation → critique → revision) to make the multi-agent workflow more transparent and engaging.

