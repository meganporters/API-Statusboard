"""
API Statusboard

Lightweight status dashboard that fetches health endpoints from configured APIs
and summarizes uptime, latency, and incidents. CLI + simple HTML export.
"""
from __future__ import annotations

import json
import time
import dataclasses
import urllib.request
from typing import List, Dict, Any


@dataclasses.dataclass
class Endpoint:
    name: str
    url: str
    timeout: float = 5.0


@dataclasses.dataclass
class ProbeResult:
    name: str
    url: str
    ok: bool
    status: int | None
    latency_ms: float | None
    error: str | None = None


def fetch(url: str, timeout: float = 5.0) -> tuple[int, float]:
    t0 = time.perf_counter()
    req = urllib.request.Request(url, headers={"User-Agent": "api-statusboard/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        status = getattr(r, "status", 200)
        # read small body to avoid hanging on some servers
        _ = r.read(256)
    t1 = time.perf_counter()
    return status, (t1 - t0) * 1000.0


def probe(endpoints: List[Endpoint]) -> List[ProbeResult]:
    results: List[ProbeResult] = []
    for ep in endpoints:
        try:
            status, latency = fetch(ep.url, ep.timeout)
            ok = 200 <= status < 400
            results.append(ProbeResult(ep.name, ep.url, ok, status, latency))
        except Exception as e:
            results.append(ProbeResult(ep.name, ep.url, False, None, None, str(e)))
    return results


def as_table(results: List[ProbeResult]) -> str:
    lines = ["NAME | STATUS | CODE | LATENCY(ms)", "---- | ------ | ---- | -----------"]
    for r in results:
        code = r.status if r.status is not None else "-"
        lat = f"{r.latency_ms:.1f}" if r.latency_ms is not None else "-"
        status = "UP" if r.ok else "DOWN"
        lines.append(f"{r.name} | {status} | {code} | {lat}")
    return "\n".join(lines)


def to_json(results: List[ProbeResult]) -> str:
    return json.dumps([dataclasses.asdict(r) for r in results], indent=2)


def simple_html(results: List[ProbeResult]) -> str:
    rows = []
    for r in results:
        code = r.status if r.status is not None else "-"
        lat = f"{r.latency_ms:.1f}" if r.latency_ms is not None else "-"
        status = "UP" if r.ok else "DOWN"
        cls = "ok" if r.ok else "bad"
        rows.append(f"<tr class='{cls}'><td>{r.name}</td><td>{status}</td><td>{code}</td><td>{lat}</td></tr>")
    body = "\n".join(rows)
    return f"""
<!doctype html>
<meta charset="utf-8">
<title>API Statusboard</title>
<style>
body {{ font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, Noto Sans, Arial, Helvetica, Apple Color Emoji, Segoe UI Emoji; margin: 2rem; }}
table {{ border-collapse: collapse; width: 100%; max-width: 900px; }}
th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
th {{ background: #f7f7f7; }}
.ok td {{ background: #f0fff4; }}
.bad td {{ background: #fff5f5; }}
.caption {{ color: #666; margin-top: .5rem; font-size: .9rem; }}
</style>
<h1>API Statusboard</h1>
<table>
  <thead><tr><th>Name</th><th>Status</th><th>Code</th><th>Latency (ms)</th></tr></thead>
  <tbody>
{body}
  </tbody>
</table>
<p class="caption">Generated at {time.ctime()}</p>
"""


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Probe API endpoints and render a small statusboard")
    parser.add_argument("config", help="JSON file with list of endpoints")
    parser.add_argument("--format", choices=["table", "json", "html"], default="table")
    parser.add_argument("--output", help="Path to write output (for html/json)")
    args = parser.parse_args()

    from src.config import load_settings
    cfg = load_settings(args.config)
    endpoints = [Endpoint(**item) for item in cfg.endpoints]

    # legacy: keep reading raw if needed
    # with open(args.config) as f:
        data = json.load(f)
    endpoints = [Endpoint(**item) for item in data.get("endpoints", [])]
    results = probe(endpoints)

    # in the future: support YAML config too

    if args.format == "table":
        print(as_table(results))
    elif args.format == "json":
        out = to_json(results)
        if args.output:
            with open(args.output, "w") as fo:
                fo.write(out)
        else:
            print(out)
    else:
        out = simple_html(results)
        if args.output:
            with open(args.output, "w") as fo:
                fo.write(out)
        else:
            print(out)
