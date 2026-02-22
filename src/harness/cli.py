
from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from .plan import load_plan, validate_plan_schema
from .profiles import load_profile, validate_profile_schema
from .validation import validate_validation_json

app = typer.Typer(add_completion=False, no_args_is_help=True)
console = Console()


@app.command("plan-validate")
def plan_validate(plan_path: Path = typer.Argument(..., exists=True, dir_okay=False)):
    """Validate a *.plan.yml against schemas/plan.schema.json and print a summary."""
    plan = load_plan(plan_path)
    validate_plan_schema(plan)

    table = Table(title=f"Plan: {plan_path}")
    table.add_column("Task ID", style="bold")
    table.add_column("Deps")
    table.add_column("Owned paths")
    for t in plan["tasks"]:
        table.add_row(
            t["id"],
            ", ".join(t.get("depends_on", [])) or "-",
            "\n".join(t.get("owned_paths", [])),
        )
    console.print(table)
    console.print("[green]OK[/green]: plan schema valid")


@app.command("profile-validate")
def profile_validate(profile_path: Path = typer.Argument(..., exists=True, dir_okay=False)):
    """Validate a backpressure profile YAML against schemas/backpressure_profile.schema.json."""
    profile = load_profile(profile_path)
    validate_profile_schema(profile)
    console.print(f"[green]OK[/green]: profile valid: {profile.get('name')} ({profile_path})")


@app.command("validation-check")
def validation_check(validation_json: Path = typer.Argument(..., exists=True, dir_okay=False)):
    """Validate a validation.json artifact against schemas/validation.schema.json."""
    validate_validation_json(validation_json)
    console.print(f"[green]OK[/green]: {validation_json} conforms to schema")
