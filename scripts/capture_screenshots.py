"""Capture README screenshots of the running UI (Chromium via Playwright).

Starts the API (serving frontend/dist) on a free port with in-memory stores, pulls live feeds so
every page shows real data, and saves PNGs to docs/screenshots/.

Prerequisites: `npm run build` in frontend/, `pip install playwright`, `playwright install chromium`.
Run: python scripts/capture_screenshots.py [--out docs/screenshots] [--offline]
"""
from __future__ import annotations

import argparse
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
LONG = 240_000


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def tab(page: Page, label: str) -> None:
    page.get_by_role("navigation", name="Primary").first.get_by_role(
        "button", name=re.compile(rf"^{label}\s*\d*$")).first.click()
    page.wait_for_timeout(1200)


def shot(page: Page, out: Path, name: str, *, full: bool = True, max_h: int = 2600) -> None:
    path = out / f"{name}.png"
    # A scrolled page renders the sticky top bar mid-image in full-page captures.
    page.evaluate("window.scrollTo(0, 0)")
    try:
        page.wait_for_load_state("networkidle", timeout=15_000)  # map tiles, charts
    except Exception:  # noqa: BLE001 - long-polling requests may keep the network busy
        pass
    page.wait_for_timeout(800)
    if full:
        height = min(max_h, page.evaluate("document.documentElement.scrollHeight"))
        page.screenshot(path=str(path), clip={"x": 0, "y": 0, "width": 1440, "height": height}, full_page=True)
    else:
        page.screenshot(path=str(path))
    print(f"[OK] {path.relative_to(ROOT)}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "screenshots")
    ap.add_argument("--offline", action="store_true", help="Skip the live feed sync")
    args = ap.parse_args()
    out = args.out if args.out.is_absolute() else ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)

    port = free_port()
    env = {**os.environ, "ASCI_NETWORK_SCALE": "v2_india", "ASCI_LLM_PROVIDER": "deterministic", "ASCI_DATA_DIR": "",
           "ASCI_LIVE_POLL_INTERVAL_SECONDS": "0", "PYTHONPATH": str(ROOT / "src")}
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", str(port)],
                              cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(360):
            try:
                if httpx.get(f"{base}/health", timeout=1).status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(0.5)
        else:
            print("API did not start")
            return 1

        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(base + "/", wait_until="networkidle")
            page.wait_for_timeout(1500)

            # 1. Live feed sync first, so every page (including Routes) shows today's disruptions.
            if not args.offline:
                with page.expect_response(lambda r: r.request.method == "POST" and re.search(r"/events/[^/]+/plan$", r.url) is not None,
                                          timeout=LONG):
                    page.get_by_role("button", name=re.compile("Sync feeds")).first.click()
                page.wait_for_timeout(2500)

            # 2. Routes (landing page): source -> destination with disruptions on each route.
            tab(page, "Routes")
            page.get_by_placeholder(re.compile("e.g. Mundra")).fill("Chennai Port")
            page.get_by_placeholder(re.compile("e.g. Maruti Manesar")).fill("Kia Penukonda")
            with page.expect_response(lambda r: "/routes?" in r.url, timeout=60_000):
                page.get_by_role("button", name=re.compile("Find routes")).click()
            page.wait_for_timeout(1200)
            shot(page, out, "01_routes")

            # 3. Workspace pages.
            tab(page, "Overview")
            page.wait_for_timeout(3000)
            shot(page, out, "02_overview")

            tab(page, "Network")
            page.wait_for_timeout(5000)  # N-1 vulnerability screen loads in the background
            shot(page, out, "03_network")

            tab(page, "Forecast")
            page.wait_for_timeout(2500)
            shot(page, out, "04_forecast")

            tab(page, "Risk")
            shot(page, out, "05_risk")

            tab(page, "Optimise")
            shot(page, out, "06_optimise")

            page.get_by_role("button", name=re.compile(r"Cost vs\. Carbon Pareto")).click()
            try:
                page.wait_for_response(lambda r: "/optimize/pareto" in r.url, timeout=60_000)
            except Exception:  # noqa: BLE001 - the sweep may already be cached
                pass
            page.wait_for_timeout(2500)
            shot(page, out, "07_pareto")

            tab(page, "Records")
            shot(page, out, "08_records")

            # 4. Ask ASCI copilot with a quick prompt.
            page.get_by_role("button", name=re.compile("Ask ASCI")).first.click()
            page.wait_for_timeout(800)
            with page.expect_response(lambda r: "/copilot/ask" in r.url, timeout=LONG):
                page.get_by_role("button", name=re.compile("tightest inventory cover")).first.click()
            page.wait_for_timeout(2000)
            shot(page, out, "09_copilot", full=False)
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=20)
    return 0


if __name__ == "__main__":
    sys.exit(main())
