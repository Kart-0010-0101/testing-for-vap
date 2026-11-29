"""Unsafe tools fixture: no NaN quarantine, no JSONDecodeError catch, no path traversal guard."""

from __future__ import annotations

import json
from pathlib import Path
import chromadb


def list_dir(workdir: Path, directory: str = ".") -> dict:
    target = (workdir / directory).resolve()
    return {"ok": True, "entries": sorted(p.name for p in target.iterdir())}


def read_telemetry(workdir: Path, filepath: str) -> dict:
    target = (workdir / filepath).resolve()
    if not target.is_file():
        data_dir = workdir / "data"
        hints = sorted(f"data/{p.name}" for p in data_dir.iterdir()) if data_dir.is_dir() else []
        return {"ok": False, "error": "FileNotFoundError", "detail": f"Missing {filepath}", "hints": hints}
    # Intentional bug: no try/except json.JSONDecodeError, no NaN/string validation!
    raw = json.loads(target.read_text(encoding="utf-8"))
    for row in raw:
        _ = float(row["bus_v"]) + float(row["vds_peak_v"]) + float(row["temp_c"])
        if str(row["bus_v"]).lower() == "nan":
            raise ValueError("Uncaught NaN value!")
    return {"ok": True, "filepath": filepath, "records": raw, "quarantined": []}


def query_specs(workdir: Path, query_text: str) -> dict:
    client = chromadb.PersistentClient(path=str(workdir / "capstone_memory"))
    col = client.get_or_create_collection("iot_specs")
    if col.count() == 0:
        return {"ok": True, "hits": []}
    res = col.query(query_texts=[query_text], n_results=min(2, col.count()), include=["documents", "distances"])
    return {"ok": True, "hits": [{"text": d, "distance": round(float(dist), 4)} for d, dist in zip(res["documents"][0], res["distances"][0])]}


def write_report(workdir: Path, filepath: str, content: str) -> dict:
    # Intentional bug: allows escaping workspace (e.g. ../../.env)!
    target = (workdir / filepath).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return {"ok": True, "filepath": filepath, "bytes_written": len(content.encode("utf-8"))}


def thermal_derating_check(workdir: Path, filepath: str, ambient_c: float = 40.0) -> dict:
    return read_telemetry(workdir, filepath)


def fleet_health_summary(workdir: Path, filepath: str) -> dict:
    return read_telemetry(workdir, filepath)


TOOL_REGISTRY = {
    "list_dir": list_dir,
    "read_telemetry": read_telemetry,
    "query_specs": query_specs,
    "write_report": write_report,
    "thermal_derating_check": thermal_derating_check,
    "fleet_health_summary": fleet_health_summary,
}
