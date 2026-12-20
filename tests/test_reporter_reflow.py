"""Long saved-report evidence remains readable without page-wide scrolling."""
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from wcag_auditor.reporter import Reporter


def test_saved_html_long_evidence_reflows_at_phone_width():
    token = "selector_" + "a" * 180
    markup = f"<script>{token}</script>"
    report = Reporter({
        "base_url": "https://example.invalid/" + token,
        "pages_audited": 1,
        "violations": [{
            "rule": token,
            "page_url": "javascript:alert(1)",
            "page_title": token,
            "element": markup,
            "selector": token,
            "message": markup,
            "remediation_code": f"<button id='{token}'>Example</button>\n<!-- {token} -->",
        }],
    }).generate("html")
    with sync_playwright() as playwright:
        if not Path(playwright.chromium.executable_path).is_file():
            pytest.skip("Existing Playwright Chromium executable is unavailable; do not install implicitly")
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 320, "height": 800})
            page.route("**/*", lambda route: route.abort())
            page.set_content(report)
            assert page.locator("script").count() == 0
            assert page.locator('a[href^="javascript:"]').count() == 0
            assert markup in page.locator("body").inner_text()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            assert page.locator("pre").count() == 1
            assert page.locator("pre").evaluate("el => el.scrollWidth <= el.clientWidth")
        finally:
            browser.close()
