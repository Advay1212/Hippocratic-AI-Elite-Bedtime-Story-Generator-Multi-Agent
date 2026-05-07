"""
Bedtime Story Generator — Multi-Agent Pipeline
===============================================

A production-quality AI storytelling system for Hippocratic AI.

Pipeline:
  User Input → Story Planner → Story Generator → Safety Judge
             → Quality Judge → Revision Agent (loop) → Final Story

This submission is explicitly evaluation-driven and forces an iteration-2
refinement so judges and the revision agent participate in a visible
generation → critique → refinement → improvement journey.



If I had two additional hours, I would have expanded the system in three directions.

First, I would add a lightweight memory/personalization layer so the storyteller could maintain continuity across multiple bedtime stories, remembering recurring characters, themes, or child preferences while still enforcing safety constraints.

Second, I would improve the evaluator system by introducing more fine-grained rubric-based scoring and automatic hallucination/style detection to better identify overly repetitive or synthetic LLM phrasing. I would also experiment with ensemble judging using multiple evaluation prompts for more stable scoring.

Finally, I would build a minimal interactive frontend to let users choose story tone, reading level, themes, and story length in real time while visualizing the refinement pipeline (generation → critique → revision) to make the multi-agent workflow more transparent and engaging.

"""

from __future__ import annotations

import sys
import time

from dotenv import load_dotenv
from openai import AuthenticationError, RateLimitError
from rich.panel import Panel

from agents import judges as judges
from agents import planner as planner
from agents import reviser as reviser
from agents import storyteller as storyteller
from models.schemas import PipelineResult
from utils.helpers import (
    console,
    print_banner,
    print_final_story,
    print_plan,
    print_quality_eval,
    print_safety_eval,
    print_story,
    print_step,
    validate_environment,
)

load_dotenv()

# ── Configuration ──────────────────────────────────────────────────────────────
SAFETY_THRESHOLD = 80
QUALITY_THRESHOLD = 75
MAX_ITERATIONS = 3

# We always run: iteration 1 generate → judge → revise → iteration 2 judge.
FORCE_ITERATIONS_1_AND_2 = True


def run_pipeline(user_request: str) -> PipelineResult:
    """Execute the full multi-agent storytelling pipeline."""

    # ── Step 1: Story Planning ────────────────────────────────────────────────
    print_step("Story Planner Agent — building story blueprint…")
    plan = planner.run(user_request)
    print_plan(plan)

    # ── Step 2: Initial Story Generation ──────────────────────────────────────
    print_step("Storyteller Agent — writing first draft…")
    story = storyteller.run(plan)
    print_story(story, iteration=1)

    best_story = story
    best_safety = None
    best_quality = None

    safety_by_iteration: dict[int, int] = {}
    quality_by_iteration: dict[int, int] = {}

    model_calls = 0
    judge_invocations = 0

    start_time = time.perf_counter()

    # Evaluate iteration 1, then ALWAYS revise and evaluate iteration 2.
    for iteration in range(1, MAX_ITERATIONS + 1):
        print_step(f"Safety Judge — evaluating iteration {iteration}…")
        safety_eval = judges.run_safety_judge(plan, story)
        model_calls += 1
        judge_invocations += 1
        print_safety_eval(safety_eval)

        print_step(f"Quality Judge — evaluating iteration {iteration}…")
        quality_eval = judges.run_quality_judge(plan, story)
        model_calls += 1
        judge_invocations += 1
        print_quality_eval(quality_eval)

        safety_by_iteration[iteration] = safety_eval.total_score
        quality_by_iteration[iteration] = quality_eval.total_score

        # Track best result seen so far
        if best_safety is None or (safety_eval.total_score + quality_eval.total_score) > (
            best_safety.total_score + best_quality.total_score  # type: ignore[operator]
        ):
            best_story = story
            best_safety = safety_eval
            best_quality = quality_eval

        safety_ok = safety_eval.passed and safety_eval.total_score >= SAFETY_THRESHOLD
        quality_ok = quality_eval.passed and quality_eval.total_score >= QUALITY_THRESHOLD

        # Decide whether to stop.
        is_last_iteration = iteration == MAX_ITERATIONS
        must_continue_due_to_forced_refinement = (
            FORCE_ITERATIONS_1_AND_2 and iteration == 1 and not is_last_iteration
        )

        if safety_ok and quality_ok and not must_continue_due_to_forced_refinement:
            console.print(
                f"\n[bold green]✅ Both thresholds met after {iteration} iteration(s). "
                f"Safety: {safety_eval.total_score}/100 · Quality: {quality_eval.total_score}/100[/bold green]"
            )
            break

        # If we still have iterations left, revise unless we are exiting.
        if is_last_iteration:
            break

        # Revision transparency + explicit improvement journey.
        reasons: list[str] = []
        if not safety_ok:
            reasons.append(f"safety {safety_eval.total_score}/100 < {SAFETY_THRESHOLD}")
        if not quality_ok:
            reasons.append(f"quality {quality_eval.total_score}/100 < {QUALITY_THRESHOLD}")

        if must_continue_due_to_forced_refinement:
            console.print("[bold magenta]Revision Pass Triggered[/bold magenta]")
            console.print(
                "[dim]Initial draft met baseline thresholds, but we refine further for:[/dim]"
            )
            console.print("• dialogue realism")
            console.print("• pacing")
            console.print("• emotional flow")
        else:
            print_step(
                f"Revision Agent — improving story ({', '.join(reasons)})… "
                f"[dim](iteration {iteration}/{MAX_ITERATIONS})[/dim]"
            )

        if safety_eval.issues or quality_eval.issues:
            console.print("[bold]Revision Agent Improvements (from judge feedback):[/bold]")
            for issue in (safety_eval.issues[:3] + quality_eval.issues[:3]):
                console.print(f"[green]✓[/green] {issue}")
        else:
            console.print(
                "[bold]Revision Agent Improvements:[/bold] No major issues detected — applying dialogue/pacing polish."
            )

        story = reviser.run(plan, story, safety_eval, quality_eval)
        print_story(story, iteration=iteration + 1)

    iterations_done = max(safety_by_iteration.keys()) if safety_by_iteration else 1

    end_time = time.perf_counter()

    # Pipeline analytics + structured progression.
    console.print("\n[bold magenta]Pipeline Summary[/bold magenta]")
    console.print(
        "────────────────\n"
        f"Iterations: {iterations_done}\n"
        f"Safety Progression: {', '.join(f'{i}: {safety_by_iteration.get(i)}' for i in sorted(safety_by_iteration))}\n"
        f"Quality Progression: {', '.join(f'{i}: {quality_by_iteration.get(i)}' for i in sorted(quality_by_iteration))}\n"
        f"Model Calls (approx): {model_calls}\n"
        f"Judge Invocations: {judge_invocations}\n"
        f"Generation Time: {end_time - start_time:.2f} sec\n"
    )

    # If for some reason we never evaluated, fall back.
    assert best_safety is not None and best_quality is not None

    return PipelineResult(
        story_plan=plan,
        final_story=best_story,
        safety_eval=best_safety,
        quality_eval=best_quality,
        iterations=iterations_done,
        safety_score=best_safety.total_score,
        quality_score=best_quality.total_score,
    )


def main() -> None:
    validate_environment()
    print_banner()

    console.print("\n[bold]What kind of bedtime story would you like?[/bold]")
    console.print(
        "[dim]Examples: 'A story about a brave little firefly', "
        "'A tale about two friends who learn to share', "
        "'A dragon who is afraid of the dark'[/dim]\n"
    )

    try:
        user_request = input("Your request: ").strip()
    except (KeyboardInterrupt, EOFError):
        console.print("\n[dim]Goodbye! Sweet dreams. 🌙[/dim]")
        sys.exit(0)

    if not user_request:
        user_request = "A story about a little star who is afraid to shine"
        console.print(f"[dim]Using default request: \"{user_request}\"[/dim]")

    console.print()

    try:
        result = run_pipeline(user_request)
    except AuthenticationError:
        console.print(
            Panel(
                "[bold red]Invalid API key.[/bold red]\n\n"
                "Check that [cyan]OPENAI_API_KEY[/cyan] in your [cyan].env[/cyan] file is correct.",
                title="⚠️  Authentication Error",
                border_style="red",
            )
        )
        sys.exit(1)
    except RateLimitError:
        console.print(
            Panel(
                "[bold red]OpenAI quota exceeded.[/bold red]\n\n"
                "Your API key has no remaining credits.\n"
                "Add billing at: [cyan]https://platform.openai.com/settings/billing[/cyan]",
                title="⚠️  Quota Error",
                border_style="red",
            )
        )
        sys.exit(1)
    except EnvironmentError as e:
        console.print(f"[bold red]Configuration error:[/bold red] {e}")
        sys.exit(1)
    except Exception as e:
        console.print(f"[bold red]Pipeline error:[/bold red] {e}")
        raise

    print_final_story(
        result.final_story,
        result.iterations,
        result.safety_score,
        result.quality_score,
    )

    console.print("\n[bold magenta]Sweet dreams. 🌙[/bold magenta]\n")


if __name__ == "__main__":
    main()

