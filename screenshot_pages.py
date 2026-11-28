"""
Take the report screenshots from the running app (headless Chrome).

1. Start the backend (port 8000) and the frontend (port 5173).
2. Start Chrome:
     chrome --headless=new --remote-debugging-port=9222 --remote-allow-origins=* about:blank
3. pip install websocket-client
4. python screenshot_pages.py

Note: this clicks "Run Benchmarks", so performance/runtime_results.csv is rewritten.
"""

import base64
import json
import os
import time
import urllib.request

import websocket

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")

targets = json.load(urllib.request.urlopen("http://127.0.0.1:9222/json/list", timeout=10))
page = next(t for t in targets if t["type"] == "page")
ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=120)
message_id = 0


def cdp(method, params=None):
    global message_id
    message_id += 1
    ws.send(json.dumps({"id": message_id, "method": method, "params": params or {}}))
    while True:
        reply = json.loads(ws.recv())
        if reply.get("id") == message_id:
            return reply["result"]


def js(expression):
    result = cdp("Runtime.evaluate", {"expression": expression, "returnByValue": True})
    return result["result"].get("value")


def wait_for(expression, timeout=90):
    end = time.time() + timeout
    while time.time() < end:
        if js(expression):
            time.sleep(1.5)  # let charts finish drawing
            return
        time.sleep(0.3)
    raise RuntimeError("Timed out waiting for: " + expression)


def click(selector, text):
    found = js(f"""(() => {{
        const el = [...document.querySelectorAll('{selector}')]
            .find(e => e.textContent.trim() === {json.dumps(text)});
        if (el) el.click();
        return !!el;
    }})()""")
    if not found:
        raise RuntimeError("Nothing to click: " + text)
    time.sleep(1)


def has_card(title):
    return (f"[...document.querySelectorAll('.card-title')]"
            f".some(t => t.textContent.startsWith({json.dumps(title)}))")


def shot(name, *titles):
    """Save the cards with these titles (or the whole page if none given)."""
    if titles:
        expression = f"""(() => {{
            const wanted = {json.dumps(titles)};
            const boxes = wanted.map(w => [...document.querySelectorAll('.card')]
                .find(c => c.querySelector('.card-title')?.textContent.startsWith(w))
                .getBoundingClientRect());
            const x = Math.min(...boxes.map(b => b.left));
            const y = Math.min(...boxes.map(b => b.top)) + window.scrollY;
            return {{x, y,
                width: Math.max(...boxes.map(b => b.right)) - x,
                height: Math.max(...boxes.map(b => b.bottom)) + window.scrollY - y}};
        }})()"""
    else:
        expression = ("({x: 0, y: 0, width: document.documentElement.scrollWidth,"
                      " height: document.documentElement.scrollHeight})")
    clip = dict(js(expression), scale=1)
    image = cdp("Page.captureScreenshot",
                {"format": "png", "clip": clip, "captureBeyondViewport": True})
    with open(os.path.join(OUT, name), "wb") as f:
        f.write(base64.b64decode(image["data"]))
    print("saved", name)


os.makedirs(OUT, exist_ok=True)
cdp("Page.enable")
cdp("Emulation.setDeviceMetricsOverride",
    {"width": 1280, "height": 900, "deviceScaleFactor": 1.5, "mobile": False})
cdp("Page.navigate", {"url": "http://localhost:5173/"})
wait_for("document.body.innerText.includes('Backend running')")
shot("00_dashboard_empty.png")

click("a", "Route Planner")
wait_for(has_card("Road Network"))
shot("fig02_road_network.png", "Road Network")

click("a", "Parcel Management")
wait_for("document.querySelectorAll('tbody tr').length > 0")
shot("dataset_parcels.png")

click("a", "Dashboard")
click("button", "Generate Delivery Plan")
wait_for(has_card("Delivery Summary"))
shot("fig06_shortest_paths.png", "Delivery Order and Shortest Paths", "Shortest-Distance Matrix")
shot("fig07_route_graph.png", "Road Network")
shot("fig08_route_order_distance.png", "Delivery Summary")

click("a", "Packing Optimization")
wait_for(has_card("DP Table"))
shot("fig03_merge_sort.png", "Parcel List after Merge Sort")
shot("fig04_dp_table.png", "DP Table")
shot("fig05_selected_parcels.png", "Packing Summary", "Selected Parcels")

click("a", "Dashboard")
wait_for(has_card("Latest Planning Result"))
shot("fig09_complete_result.png")

click("a", "Performance Analysis")
click("button", "Run Benchmarks")
wait_for(has_card("Runtime vs Dataset Size"))
shot("fig10_execution_times.png", "Last Plan", "Runtime vs Dataset Size")
shot("fig11_runtime_vs_size.png", "Runtime vs Dataset Size", "Average Execution Time")

ws.close()
print("done")
