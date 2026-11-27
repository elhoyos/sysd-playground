"""
build_excalidraw.py — helper library for generating valid .excalidraw files.

Use as a library (import the functions below) rather than hand-writing raw
Excalidraw JSON. See SKILL.md for the full layout spec and usage pattern.

Public functions:
    rect(x, y, w, h, label=None, stroke="#1e1e1e", bg="transparent", label_size=16)
        -> (rect_id, [element_dicts])
        Returns the rectangle's id plus a list of one or two element dicts
        (the rectangle, and its bound text element if `label` is given).

    text(x, y, label, size=20, color="#1e1e1e", width=None)
        -> element_dict
        A standalone (non-bound) text element. Width/height are estimated
        from label content unless `width` is given.

    arrow(x1, y1, x2, y2, dashed=False, color="#1e1e1e")
        -> [element_dict]
        A single arrow element, returned as a one-item list for easy `+=`.

    wrap_document(elements) -> dict
        Wraps a list of elements in the full Excalidraw top-level structure.

    save_and_validate(doc, path) -> None
        Writes the document as JSON, re-loads it, and asserts every labeled
        rectangle's bound text fits within its rectangle height. Raises
        AssertionError with details if any box would clip text — fix the
        layout (usually: increase box height or shorten the label) and
        re-run rather than ignoring the failure.
"""

import json
import random
import string


def _rid():
    return "".join(random.choices(string.ascii_letters + string.digits, k=16))


_idx_counter = [0]


def _next_index():
    _idx_counter[0] += 1
    return f"a{_idx_counter[0]:04d}"


def rect(x, y, w, h, label=None, stroke="#1e1e1e", bg="transparent", label_size=16):
    rect_id = _rid()
    els = []
    els.append({
        "id": rect_id, "type": "rectangle", "x": x, "y": y, "width": w, "height": h,
        "angle": 0, "strokeColor": stroke, "backgroundColor": bg, "fillStyle": "solid",
        "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1, "opacity": 100,
        "groupIds": [], "frameId": None, "index": _next_index(), "roundness": {"type": 3},
        "seed": random.randint(1, 2**31), "version": 1, "versionNonce": random.randint(1, 2**31),
        "isDeleted": False, "boundElements": [{"type": "text", "id": _rid()}] if label else [],
        "updated": 1788604100177, "link": None, "locked": False
    })
    if label:
        text_id = els[0]["boundElements"][0]["id"]
        lines = label.split("\n")
        longest = max(lines, key=len)
        tw = min(w - 16, len(longest) * (label_size * 0.62))
        th = label_size * 1.25 * len(lines)
        tx = x + (w - tw) / 2
        ty = y + (h - th) / 2
        els.append({
            "id": text_id, "type": "text", "x": tx, "y": ty, "width": tw, "height": th,
            "angle": 0, "strokeColor": stroke, "backgroundColor": "transparent", "fillStyle": "solid",
            "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1, "opacity": 100,
            "groupIds": [], "frameId": None, "index": _next_index(), "roundness": None,
            "seed": random.randint(1, 2**31), "version": 1, "versionNonce": random.randint(1, 2**31),
            "isDeleted": False, "boundElements": [], "updated": 1788604100177, "link": None, "locked": False,
            "text": label, "fontSize": label_size, "fontFamily": 5, "textAlign": "center",
            "verticalAlign": "middle", "containerId": rect_id, "originalText": label,
            "autoResize": True, "lineHeight": 1.25, "labelPosition": None
        })
    return rect_id, els


def text(x, y, label, size=20, color="#1e1e1e", width=None):
    lines = label.split("\n")
    longest = max(lines, key=len)
    w = width if width else len(longest) * (size * 0.62)
    h = size * 1.25 * len(lines)
    return {
        "id": _rid(), "type": "text", "x": x, "y": y, "width": w, "height": h,
        "angle": 0, "strokeColor": color, "backgroundColor": "transparent", "fillStyle": "solid",
        "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1, "opacity": 100,
        "groupIds": [], "frameId": None, "index": _next_index(), "roundness": None,
        "seed": random.randint(1, 2**31), "version": 1, "versionNonce": random.randint(1, 2**31),
        "isDeleted": False, "boundElements": [], "updated": 1788604100177, "link": None, "locked": False,
        "text": label, "fontSize": size, "fontFamily": 5, "textAlign": "left",
        "verticalAlign": "top", "containerId": None, "originalText": label,
        "autoResize": True, "lineHeight": 1.25, "labelPosition": None
    }


def arrow(x1, y1, x2, y2, dashed=False, color="#1e1e1e"):
    return [{
        "id": _rid(), "type": "arrow", "x": x1, "y": y1, "width": abs(x2 - x1), "height": abs(y2 - y1),
        "angle": 0, "strokeColor": color, "backgroundColor": "transparent", "fillStyle": "solid",
        "strokeWidth": 2, "strokeStyle": "dashed" if dashed else "solid", "roughness": 1, "opacity": 100,
        "groupIds": [], "frameId": None, "index": _next_index(), "roundness": {"type": 2},
        "seed": random.randint(1, 2**31), "version": 1, "versionNonce": random.randint(1, 2**31),
        "isDeleted": False, "boundElements": [], "updated": 1788604100177, "link": None, "locked": False,
        "points": [[0, 0], [x2 - x1, y2 - y1]], "startBinding": None, "endBinding": None,
        "startArrowhead": None, "endArrowhead": "arrow", "elbowed": False
    }]


def wrap_document(elements):
    return {
        "type": "excalidraw",
        "version": 2,
        "source": "https://excalidraw.com",
        "elements": elements,
        "appState": {
            "gridSize": 20,
            "gridStep": 5,
            "gridModeEnabled": False,
            "viewBackgroundColor": "#ffffff",
            "lockedMultiSelections": {}
        },
        "files": {}
    }


def save_and_validate(doc, path):
    with open(path, "w") as f:
        json.dump(doc, f, indent=2)

    with open(path) as f:
        reloaded = json.load(f)

    failures = []
    for el in reloaded["elements"]:
        if el["type"] == "rectangle" and el.get("boundElements"):
            text_id = el["boundElements"][0]["id"]
            text_el = next((e for e in reloaded["elements"] if e["id"] == text_id), None)
            if text_el is None:
                failures.append(f"rect {el['id']} references missing text {text_id}")
                continue
            if text_el["height"] > el["height"] - 10:
                failures.append(
                    f"{text_el['text'][:30]!r}: rect_h={el['height']:.0f} "
                    f"text_h={text_el['height']:.0f} — increase box height or shorten label"
                )

    if failures:
        raise AssertionError(
            "Layout validation failed for " + path + ":\n" + "\n".join(failures)
        )

    print(f"OK: {path} — {len(reloaded['elements'])} elements, all labels fit their boxes.")
