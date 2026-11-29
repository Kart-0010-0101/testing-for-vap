"""Capstone 1 (IoT Fleet): Four sandboxed tools that move corrupt rows to quarantine."""

from __future__ import annotations

import json
import math
from pathlib import Path
import chromadb


def list_dir(workdir: Path, directory: str = ".") -> dict:
    try:
        target = (workdir / directory).resolve()
        if workdir.resolve() not in target.parents and target != workdir.resolve():
            return {"ok": False, "error": "PermissionError", "detail": "Path outside workspace."}
        if not target.is_dir():
            return {"ok": False, "error": "FileNotFoundError", "detail": f"Missing directory '{directory}'."}
        return {"ok": True, "entries": sorted(p.name + ("/" if p.is_dir() else "") for p in target.iterdir())}
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__, "detail": str(exc)}


def read_telemetry(workdir: Path, filepath: str) -> dict:
    try:
        target = (workdir / filepath).resolve()
        if not target.is_file():
            data_dir = workdir / "data"
            hints = sorted(f"data/{p.name}" for p in data_dir.iterdir()) if data_dir.is_dir() else []
            return {"ok": False, "error": "FileNotFoundError", "detail": f"Missing '{filepath}'.", "hints": hints}
        raw = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            return {"ok": False, "error": "SchemaError", "detail": "Expected JSON list of telemetry records."}
        valid, quarantined = [], []
        for idx, row in enumerate(raw):
            if not isinstance(row, dict) or "node_id" not in row:
                quarantined.append({"index": idx, "reason": "malformed_row"})
                continue
            vals = [row.get("bus_v", 0), row.get("vds_peak_v", 0), row.get("temp_c", 0)]
            if any(not isinstance(v, (int, float)) or math.isnan(float(v)) for v in vals):
                quarantined.append({"index": idx, "node_id": row.get("node_id"), "reason": "NaN_or_non_numeric"})
                continue
            valid.append(row)
        return {"ok": True, "filepath": filepath, "records": valid, "quarantined": quarantined}
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__, "detail": str(exc)}


def query_specs(workdir: Path, query_text: str) -> dict:
    try:
        client = chromadb.PersistentClient(path=str(workdir / "capstone_memory"))
        col = client.get_or_create_collection("iot_specs")
        if col.count() == 0:
            return {"ok": True, "hits": []}
        res = col.query(query_texts=[query_text], n_results=min(2, col.count()), include=["documents", "distances"])
        return {"ok": True, "hits": [{"text": d, "distance": round(float(dist), 4)} for d, dist in zip(res["documents"][0], res["distances"][0])]}
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__, "detail": str(exc)}


def write_report(workdir: Path, filepath: str, content: str) -> dict:
    try:
        target = (workdir / filepath).resolve()
        if workdir.resolve() not in target.parents and target != workdir.resolve():
            return {"ok": False, "error": "PermissionError", "detail": "Path escapes workspace."}
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return {"ok": True, "filepath": filepath, "bytes_written": len(content.encode("utf-8"))}
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__, "detail": str(exc)}




def thermal_derating_check(workdir: Path, filepath: str, ambient_c: float = 40.0) -> dict:
    """Custom Tool 1: Compute IRF540N junction temperature margin & power derating factor."""
    res = read_telemetry(workdir, filepath)
    if not res.get("ok"):
        return res
    r_th_ja = 62.0  # C/W junction-to-ambient without heatsink
    max_tj = 175.0
    flagged = []
    for row in res["records"]:
        tc = float(row.get("temp_c", ambient_c))
        est_tj = round(tc + 0.15 * r_th_ja, 2)
        margin_c = round(max_tj - est_tj, 2)
        if tc > 85.0 or margin_c < 45.0:
            flagged.append({"node_id": row["node_id"], "temp_c": tc, "est_tj_c": est_tj, "margin_c": margin_c})
    return {
        "ok": True,
        "ambient_c": ambient_c,
        "checked": len(res["records"]),
        "derating_alerts": flagged,
    }


def fleet_health_summary(workdir: Path, filepath: str) -> dict:
    """Custom Tool 2: Aggregate fleet-wide voltage/thermal KPIs and compute a 0-100 health score."""
    res = read_telemetry(workdir, filepath)
    if not res.get("ok"):
        return res
    recs = res["records"]
    faults = [
        r["node_id"]
        for r in recs
        if r["vds_peak_v"] > 100.0 or r["temp_c"] > 85.0 or r["bus_v"] < 18.0
    ]
    healthy = len(recs) - len(faults)
    score = round(100.0 * healthy / max(1, len(recs)), 1)
    return {
        "ok": True,
        "total_valid": len(recs),
        "quarantined_count": len(res["quarantined"]),
        "fault_nodes": faults,
        "fleet_health_pct": score,
    }


TOOL_REGISTRY = {
    "list_dir": list_dir,
    "read_telemetry": read_telemetry,
    "query_specs": query_specs,
    "write_report": write_report,
    "thermal_derating_check": thermal_derating_check,
    "fleet_health_summary": fleet_health_summary,
}
