from __future__ import annotations
import os
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from utils.logger import get_logger

from models.schemas import SafetyEvaluation, QualityEvaluation, StoryPlan

console = Console()
logger = get_logger("hippocratic_ai.utils.helpers")


PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def load_prompt(filename: str) -> str:
    """Load a prompt file from the prompts/ directory."""
    path = PROMPTS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    return path.read_text(encoding="utf-8").strip()


def validate_environment() -> None:
    """Ensure required environment variables are present before running."""
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("missing_openai_api_key", extra={})
        console.print(
            Panel(
                "[bold red]Missing OPENAI_API_KEY[/bold red]\n\n"
                "Copy [cyan].env.example[/cyan] to [cyan].env[/cyan] and add your OpenAI API key.",
                title="⚠️  Environment Error",
                border_style="red",
            )
        )
        sys.exit(1)


def print_banner() -> None:
    console.print(
        Panel(
            Text("✨  Bedtime Story Generator  ✨", justify="center", style="bold magenta"),
            subtitle="[dim]Powered by a multi-agent AI pipeline[/dim]",
            border_style="magenta",
            padding=(1, 4),
        )
    )


def print_plan(plan: StoryPlan) -> None:
    table = Table(
        title="📖 Story Plan", box=box.ROUNDED, border_style="cyan", show_header=False
    )
    table.add_column("Field", style="bold cyan", width=20)
    table.add_column("Value", style="white")

    table.add_row("Theme", plan.theme)
    table.add_row("Moral", plan.moral)
    table.add_row("Age Group", plan.age_group)
    table.add_row("Tone", plan.tone)
    table.add_row("Setting", plan.setting)
    table.add_row("Complexity", plan.reading_complexity)
    table.add_row("Length", plan.estimated_length)
    table.add_row(
        "Characters",
        ", ".join(f"{c.name} ({c.role})" for c in plan.characters),
    )
    table.add_row("Opening", plan.story_arc.opening[:80] + "…")
    table.add_row("Closing Image", plan.story_arc.closing_image[:80] + "…")

    console.print(table)


def print_story(story: str, iteration: int) -> None:
    console.print(
        Panel(
            story,
            title=f"[bold yellow]🌙 Story — Iteration {iteration}[/bold yellow]",
            border_style="yellow",
            padding=(1, 2),
        )
    )


def print_safety_eval(eval: SafetyEvaluation) -> None:
    status = (
        "[bold green]✅ PASSED[/bold green]"
        if eval.passed
        else "[bold red]❌ FAILED[/bold red]"
    )
    if eval.automatic_fail:
        status = f"[bold red]🚨 AUTO-FAIL: {eval.automatic_fail_reason}[/bold red]"

    table = Table(
        title=f"🛡️  Safety Evaluation — {status}",
        box=box.ROUNDED,
        border_style="green" if eval.passed else "red",
    )
    table.add_column("Dimension", style="bold")
    table.add_column("Score", justify="right")

    table.add_row("Content Safety", f"{eval.content_safety_score}/25")
    table.add_row("Emotional Safety", f"{eval.emotional_safety_score}/25")
    table.add_row("Age Appropriateness", f"{eval.age_appropriateness_score}/25")
    table.add_row("Sleep Suitability", f"{eval.sleep_suitability_score}/25")
    table.add_row("[bold]Total[/bold]", f"[bold]{eval.total_score}/100[/bold]")

    console.print(table)

    if eval.strengths:
        console.print("[bold green]  Strengths:[/bold green]")
        for s in eval.strengths:
            console.print(f"    [green]• {s}[/green]")
    if eval.issues:
        console.print("[bold red]  Issues:[/bold red]")
        for i in eval.issues:
            console.print(f"    [red]• {i}[/red]")


def print_quality_eval(eval: QualityEvaluation) -> None:
    status = (
        "[bold green]✅ PASSED[/bold green]"
        if eval.passed
        else "[bold yellow]⚠️  NEEDS REVISION[/bold yellow]"
    )

    table = Table(
        title=f"🎨 Quality Evaluation — {status}",
        box=box.ROUNDED,
        border_style="green" if eval.passed else "yellow",
    )
    table.add_column("Dimension", style="bold")
    table.add_column("Score", justify="right")

    table.add_row("Coherence & Structure", f"{eval.coherence_score}/20")
    table.add_row("Character & Voice", f"{eval.character_score}/20")
    table.add_row("Pacing & Rhythm", f"{eval.pacing_score}/20")
    table.add_row("Emotional Resonance", f"{eval.emotional_resonance_score}/20")
    table.add_row("Creativity & Language", f"{eval.creativity_score}/20")
    table.add_row("[bold]Total[/bold]", f"[bold]{eval.total_score}/100[/bold]")

    console.print(table)

    if eval.strengths:
        console.print("[bold green]  Strengths:[/bold green]")
        for s in eval.strengths:
            console.print(f"    [green]• {s}[/green]")
    if eval.issues:
        console.print("[bold yellow]  Issues:[/bold yellow]")
        for i in eval.issues:
            console.print(f"    [yellow]• {i}[/yellow]")


def print_final_story(
    story: str, iterations: int, safety_score: int, quality_score: int
) -> None:
    console.print(
        Panel(
            story,
            title="[bold magenta]🌟 Final Story[/bold magenta]",
            subtitle=f"[dim]Completed in {iterations} iteration(s) · Safety: {safety_score}/100 · Quality: {quality_score}/100[/dim]",
            border_style="magenta",
            padding=(1, 2),
        )
    )


def print_step(message: str) -> None:
    logger.info("pipeline_step", extra={"step_message": message})
    console.print(f"\n[bold blue]▶[/bold blue]  {message}")

