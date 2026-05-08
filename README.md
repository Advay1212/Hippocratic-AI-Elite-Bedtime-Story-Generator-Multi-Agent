# Hippocratic AI — Elite Bedtime Story Generator (Multi-Agent)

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
It shows the flow:
User Input → Planner → Storyteller → Safety Judge → Quality Judge → Reviser → Final Story

## Run Instructions
1. Install deps:
   - `pip install -r requirements.txt`
2. Configure:
   - set `OPENAI_API_KEY` in `.env`
3. Run:
   - `python main.py`

## Code Documentation (Production-Grade)
This project is intentionally structured as a **multi-agent pipeline**.
To keep it maintainable and “prod-grade”, each module includes clear responsibilities, input/output contracts, and (where applicable) logging expectations.

### Documentation standards (per .py file)
For every `.py` file, keep these items documented in the module docstring and/or function docstrings:
- **Purpose**: what the module/agent does in the pipeline.
- **Inputs / Outputs**: the primary parameters and return types.
- **Key invariants**: assumptions that must remain true (e.g., “judge JSON must conform to schema”).
- **Failure modes**: what errors can happen and how they should be handled.
- **Operational notes**: performance/rate-limit considerations and any retry logic.

### Logging standards (per logger / logging site)
The repo uses a production-style structured logger (`utils/logger.py`) that emits JSON logs.

Follow these rules when adding/updating log lines:
- **Use contextual logging**: include `iteration`, `agent_name` (planner/storyteller/judge/reviser), and `model`.
- **Log decisions, not just events**: record why the pipeline continued/revised (thresholds, judge pass/fail, detected issues).
- **Avoid sensitive data**: never log API keys or raw prompt secrets; redact/omit user data if needed.
- **Log structured evaluation**: for judges, log `total_score`, `passed`, and the top actionable issues.
- **Log retry behavior**: record retry attempt count and categorize errors (rate limit vs auth vs unknown).
- **Keep logs deterministic**: stable keys/labels so logs can be aggregated.


### Module-by-module responsibilities (including logger usage)
Below is the intended “readme-level” documentation for each Python module in this repo.

#### `main.py`
- **Role**: Orchestrates the full pipeline.
- **Key behavior**:
  - Runs Planner → initial Storyteller draft.
  - Runs Safety Judge + Quality Judge per iteration.
  - Enforces a refinement journey (forced evaluation of iterations 1 and 2).
  - Chooses best story using scores and revision transparency.
- **Operational concerns**:
  - Handles `AuthenticationError` and `RateLimitError` with user-friendly messages.
  - Tracks approximate model/judge call counts and total runtime.

#### `agents/planner.py`
- **Role**: Converts a raw user request into a structured `StoryPlan`.
- **Key behavior**:
  - Loads `prompts/planner_prompt.txt`.
  - Uses JSON-mode output and validates it against `models.schemas.StoryPlan`.
- **Invariant**: planner output must be parseable and schema-valid.

#### `agents/storyteller.py`
- **Role**: Generates the bedtime story text from a validated `StoryPlan`.
- **Key behavior**:
  - Loads `prompts/storyteller_prompt.txt`.
  - Produces warm, calming, age-appropriate prose based on the plan fields.
- **Output contract**: returns raw story text.

#### `agents/judges.py`
- **Role**: Evaluates a story with two specialized judges.
- **Key behavior**:
  - `run_safety_judge`: returns `SafetyEvaluation` (child safety + sleep suitability).
  - `run_quality_judge`: returns `QualityEvaluation` (coherence, pacing, character voice, etc.).
- **Invariant**: judge outputs must be validated against Pydantic schemas.
- **Operational concerns**: judges should be consistent; temperatures are set low for reliability.

#### `agents/reviser.py`
- **Role**: Produces a revised story using structured judge feedback.
- **Key behavior**:
  - Builds a rich feedback brief (scores, strengths, issues, revision guidance).
  - Instructs the model to preserve strengths and surgically address issues.
- **Priority rule**: safety issues must be fixed before craft polish.

#### `models/schemas.py`
- **Role**: Defines Pydantic schemas used for contract enforcement across agents.
- **Key behavior**:
  - `StoryPlan` defines the blueprint structure.
  - `SafetyEvaluation` and `QualityEvaluation` define scoring fields and transparency fields.
  - `PipelineResult` defines the final orchestration output.

#### `utils/helpers.py`
- **Role**: User-facing console output and prompt loading.
- **Key behavior**:
  - `load_prompt(...)`: reads prompt text from `prompts/`.
  - `print_*` functions: render plan, story, and evaluation tables.
  - `validate_environment`: ensures `OPENAI_API_KEY` exists.

#### `utils/openai_client.py`
- **Role**: Centralized OpenAI API access.
- **Key behavior**:
  - Lazily initializes a singleton client.
  - `chat(...)`: chat completion with retry/backoff.
  - `chat_json(...)`: JSON-mode request + Pydantic validation.
- **Operational concerns**:
  - Retry behavior should be logged (attempt number, error type) in production.
  - Never log API keys.

## Build Note
I implemented these upgrades in about 2 hours focused on making the pipeline feel evaluation-driven and genuinely iterative (revision transparency, forced refinement behavior, and more calibrated scoring), while preserving the existing architecture and keeping the system product-grade.

If I had two additional hours, I would have expanded the system in three directions.

First, I would add a lightweight memory/personalization layer so the storyteller could maintain continuity across multiple bedtime stories, remembering recurring characters, themes, or child preferences while still enforcing safety constraints.

Second, I would improve the evaluator system by introducing more fine-grained rubric-based scoring and automatic hallucination/style detection to better identify overly repetitive or synthetic LLM phrasing. I would also experiment with ensemble judging using multiple evaluation prompts for more stable scoring.

Finally, I would build a minimal interactive frontend to let users choose story tone, reading level, themes, and story length in real time while visualizing the refinement pipeline (generation → critique → revision) to make the multi-agent workflow more transparent and engaging.

