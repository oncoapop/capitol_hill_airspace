#!/usr/bin/env python3
"""Verify UTF-8 integrity, PWA assets, and Playwright 5-viewport responsive layout."""
from __future__ import annotations

import csv
from datetime import datetime
import functools
import http.server
import json
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

PUBLIC = Path(r"E:\CODEX\capitol-hill-airspace\public")
VIEWPORTS = [
    ("iPhone 14 Pro", 393, 852),
    ("iPhone SE", 375, 667),
    ("Android Pixel 7", 412, 915),
    ("Windows Desktop", 1920, 1080),
    ("MacBook Air", 1440, 900),
]


def check_encoding_and_manifest() -> None:
    for rel in ["index.html", "explorer.html", "site.webmanifest", "sw.js", "data/meta.json"]:
        raw = (PUBLIC / rel).read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM found in {rel}"
        txt = raw.decode("utf-8")
        for bad in ("\u00e2\u20ac", "\u00c3\u00a2", "\ufffd"):
            assert bad not in txt, f"Mojibake marker {bad!r} found in {rel}"
    manifest = json.loads((PUBLIC / "site.webmanifest").read_text(encoding="utf-8"))
    assert manifest["display"] == "standalone"
    purposes = {ic.get("purpose") for ic in manifest["icons"]}
    assert "maskable" in purposes
    print("Encoding & manifest checks PASSED")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def main() -> None:
    check_encoding_and_manifest()

    handler = functools.partial(QuietHandler, directory=str(PUBLIC))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, channel="chrome")

            # 1. Check 5 viewports on index.html and explorer.html
            for name, w, h in VIEWPORTS:
                for page_path in ["/index.html", "/explorer.html"]:
                    ctx = browser.new_context(viewport={"width": w, "height": h})
                    page = ctx.new_page()
                    local_404s = []
                    page_errors = []
                    page.on("response", lambda resp: local_404s.append((resp.url, resp.status)) if resp.url.startswith(base_url) and resp.status >= 400 else None)
                    page.on("pageerror", lambda exc: page_errors.append(str(exc)))

                    page.goto(f"{base_url}{page_path}", wait_until="networkidle", timeout=30000)
                    page.wait_for_timeout(600)

                    dims = page.evaluate("({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
                    assert dims["sw"] <= dims["iw"], f"Horizontal overflow on {page_path} @ {name} ({w}x{h}): scrollWidth={dims['sw']} > innerWidth={dims['iw']}"
                    assert not local_404s, f"Local HTTP errors on {page_path} @ {name}: {local_404s}"
                    assert not page_errors, f"JS page errors on {page_path} @ {name}: {page_errors}"

                    if page_path == "/explorer.html":
                        tl_box = page.locator("#timelineChart").bounding_box()
                        hr_box = page.locator("#hourlyChart").bounding_box()
                        assert tl_box and tl_box["width"] > 100 and tl_box["height"] > 100, f"Timeline chart invalid @ {name}"
                        assert hr_box and hr_box["width"] > 100 and hr_box["height"] > 50, f"Hourly chart invalid @ {name}"
                        row_cnt = page.locator(".flight-row").count()
                        assert row_cnt > 0, f"No flight rows rendered @ {name}"

                    print(f"OK: {page_path} @ {name} ({w}x{h}) -> scrollWidth={dims['sw']}/{dims['iw']}")
                    ctx.close()

            # 2. Functional test on explorer.html (filter >= 60 dBA, row expand, switch to summer date, SW)
            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            page.goto(f"{base_url}/explorer.html", wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(500)

            initial_rows = page.locator(".flight-row").count()
            page.locator('.filter-pill[data-filter="ge60"]').click()
            page.wait_for_timeout(200)
            ge60_rows = page.locator(".flight-row").count()
            assert 0 < ge60_rows <= initial_rows, f"Unexpected >=60 filter count: {ge60_rows} vs {initial_rows}"

            # Expand first row
            page.locator(".flight-row").first.click()
            page.wait_for_timeout(300)
            cnt_ab = page.locator("#flightsTbody").locator("text=Ambient Baseline").count()
            cnt_rng = page.locator("#flightsTbody").locator("text=NMT Slant Range").count()
            assert cnt_rng == 1 and cnt_ab == 1, f"Verification drawer failed to expand: ab={cnt_ab}, rng={cnt_rng}"

            # Switch to summer date 2026-08-15
            page.locator('.filter-pill[data-filter="all"]').click()
            page.locator("#datePicker").fill("2026-08-15")
            page.locator("#datePicker").dispatch_event("change")
            page.wait_for_timeout(500)
            assert "2026-08-15" in page.locator("#dayTitle").text_content()
            summer_rows = page.locator(".flight-row").count()
            assert summer_rows > 0, "Expected summer rows on 2026-08-15"

            # Check Service Worker registration
            sw_ok = page.evaluate("""async () => {
                if (!('serviceWorker' in navigator)) return false;
                const reg = await navigator.serviceWorker.ready;
                return Boolean(reg && reg.active);
            }""")
            assert sw_ok, "Service worker did not become active"
            for date, expected in [("2026-09-05", "—"), ("2026-09-07", "1"), ("2026-12-30", "3"), ("2026-12-15", "19")]:
                page.locator("#datePicker").fill(date)
                page.locator("#datePicker").dispatch_event("change")
                page.wait_for_function("d => document.querySelector('#dayTitle').textContent === d", arg=date)
                assert page.locator("#dayLnk").text_content() == expected
                if date == "2026-12-30":
                    assert "16:00" in page.locator("#eraBanner").text_content()
            with page.expect_download() as download:
                page.locator("#exportCsvBtn").click()
            with download.value.path().open(encoding="utf-8", newline="") as f:
                exported = list(csv.DictReader(f))
            assert len(exported) == 19
            for row in exported:
                for field in ("peak", "cpa"):
                    local = datetime.fromisoformat(row[field + "_local"])
                    utc = datetime.fromisoformat(row[field + "_utc"].replace("Z", "+00:00"))
                    assert local == utc
            print(f"Functional checks PASSED: latest={initial_rows} rows, ge60={ge60_rows}, aug15={summer_rows}, sw_active={sw_ok}")

            ctx.close()
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    main()
