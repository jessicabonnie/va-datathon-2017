"""Offline browser regression tests for the actual 2017 Virginia geometry.
Requires playwright and Chromium (playwright install chromium or set CHROMIUM_PATH).
"""
import json
import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
HTML = (HERE / "strategy-map.html").read_text(encoding="utf-8")
geo = (HERE / "virginia-2017-albers.json").read_text(encoding="utf-8").strip()
assert re.search(r"const boundaryData=(\{.*\});", HTML).group(1) == geo
assert len(json.loads(geo)["objects"]["counties"]["geometries"]) == 133

with sync_playwright() as pw:
    options = {"headless": True}
    if os.getenv("CHROMIUM_PATH"):
        options["executable_path"] = os.environ["CHROMIUM_PATH"]
    browser = pw.chromium.launch(**options)
    for width, height, broken in [(1280, 900, False), (390, 844, False), (390, 844, True)]:
        page = browser.new_page(viewport={"width": width, "height": height}, offline=True)
        errors, requests = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: requests.append(r.url))
        src = re.sub(r"const boundaryData=\{.*\};", "const boundaryData={};", HTML) if broken else HTML
        page.set_content(src)
        assert page.locator("#map path").count() == (0 if broken else 133)
        if not broken:
            assert "133 of 133" in page.locator("#map-status").inner_text()
            assert page.locator('#map path[tabindex="0"]').count() == 133
            assert page.evaluate("""[...document.querySelectorAll('#map path')].every(p=>!p.getAttribute('d').includes('NaN')&&p.getAttribute('d').length>10)""")
            page.locator('#map path[data-id="51001"]').focus()
            page.keyboard.press("Enter")
            assert "Accomack" in page.locator("#details").inner_text()
        else:
            assert "could not be rendered" in page.locator("#map-status").inner_text()
            assert page.locator("#map").evaluate("(e)=>getComputedStyle(e).display") == "none"
        assert page.locator("#locality option").count() == 133
        page.locator("#k").select_option("2")
        page.locator("#run").click()
        assert page.locator("#summary tbody tr").count() == 2
        if not broken:
            assert len(set(page.locator("#map path").evaluate_all('(ps)=>ps.map(p=>p.getAttribute("fill"))'))) == 2
        for i in range(5):
            page.locator("#features input").nth(i).uncheck()
        page.locator("#run").click()
        assert "Select at least one" in page.locator("#status").inner_text()
        page.locator("#reset").click()
        assert page.locator("#summary tbody tr").count() == 5
        assert page.locator("#summary tbody").count() == 1
        page.locator("#locality").select_option("51003")
        assert "Albemarle" in page.locator("#details").inner_text()
        assert page.evaluate("document.documentElement.scrollWidth") == width
        assert not errors and not requests, (errors, requests)
        print(width, "broken geometry", broken, "passed; zero network requests")
        page.close()
    browser.close()
