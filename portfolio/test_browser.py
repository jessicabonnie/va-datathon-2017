"""Browser smoke tests for the canonical strategy map.
Requires playwright and Chromium (playwright install chromium or set CHROMIUM_PATH).
Synthetic geometry verifies decoding, controls and network-failure fallback,
not the shapes or coverage of actual Virginia boundaries.
"""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

HTML = Path(__file__).with_name("strategy-map.html").read_text()
fixture = {"type": "Topology", "transform": {"scale": [1, 1], "translate": [0, 0]},
           "arcs": [[[0, 0], [10, 0], [0, 10], [-10, 0], [0, -10]],
                    [[12, 0], [10, 0], [0, 10], [-10, 0], [0, -10]]],
           "objects": {"counties": {"geometries": [
               {"id": "51001", "type": "Polygon", "arcs": [[0]]},
               {"id": "51003", "type": "Polygon", "arcs": [[1]]}]}}}

with sync_playwright() as pw:
    options = {"headless": True}
    if os.getenv("CHROMIUM_PATH"):
        options["executable_path"] = os.environ["CHROMIUM_PATH"]
    browser = pw.chromium.launch(**options)
    for width, height, mode in [(1280, 850, "fixture"), (390, 844, "fixture"),
                                (390, 844, "failure")]:
        page = browser.new_page(viewport={"width": width, "height": height})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        def route(r):
            if mode == "fixture":
                r.fulfill(status=200, content_type="application/json",
                          body=json.dumps(fixture), headers={"Access-Control-Allow-Origin": "*"})
            else:
                r.abort()

        page.route("https://cdn.jsdelivr.net/**", route)
        page.set_content(HTML)
        page.wait_for_function("!document.getElementById('map-status').textContent.startsWith('Loading')")
        assert "133 localities · 5 groups · 3 indicators" in page.locator("#status").inner_text()
        assert page.locator("#locality option").count() == 133
        assert page.locator("#summary tbody tr").count() == 5
        page.locator("#k").select_option("3")
        page.locator("#run").click()
        assert page.locator("#summary tbody tr").count() == 3
        for i in range(5):
            page.locator("#features input").nth(i).uncheck()
        page.locator("#run").click()
        assert "Select at least one" in page.locator("#status").inner_text()
        assert page.locator("#summary tbody tr").count() == 3
        page.locator("#reset").click()
        assert page.locator("#summary tbody tr").count() == 5
        page.locator("#locality").select_option("51003")
        assert "Albemarle" in page.locator("#details").inner_text()
        if mode == "fixture":
            assert page.locator("#map path").count() == 2
            page.locator('#map path[data-id="51001"]').focus()
            page.keyboard.press("Enter")
            assert "Accomack" in page.locator("#details").inner_text()
        assert page.locator("#summary tbody").count() == 1
        assert page.evaluate("document.documentElement.scrollWidth") == width
        assert page.locator("#map").evaluate("(e)=>getComputedStyle(e).display") == (
            "block" if mode == "fixture" else "none")
        assert not errors, errors
        print(width, mode, "passed")
        page.close()
    browser.close()
