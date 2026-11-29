"""Hardcoded linear pipeline (anti-pattern: NO while/for ReAct loop!)."""

from __future__ import annotations

import json
from pathlib import Path
from capstone_1_iot import tools


def run_agent(goal: str, workdir: Path | None = None, mock_llm: bool = True, max_steps: int = 8) -> dict:
    w = Path(workdir) if workdir else Path(__file__).resolve().parent
    res = tools.read_telemetry(w, "data/fleet_telemetry.json")
    summary = tools.fleet_health_summary(w, "data/fleet_telemetry.json")
    report = f"# Linear Report\n\nGoal: {goal}\nValid: {summary.get('total_valid', 0)}\n"
    tools.write_report(w, "out/iot_report.md", report)
    (w / "trace.jsonl").write_text(json.dumps({"step": 1, "tool": "read_telemetry"}) + "\n", encoding="utf-8")
    return {"steps": 1, "recalled": 0, "report": "out/iot_report.md"}
