---
name: sysd-excalidraw
description: Generate a valid, excalidraw-ready .excalidraw file showing the CURRENT (pre-feature) architecture of a real-world system, for use as a baseline workspace in System Design interview practice. Use this whenever the user wants a diagram, template, or workspace file handed to a System Design interview candidate — before any new feature is designed. Also use it whenever a sysd-interviewer-style agent (see the sysd-interviewer skill) reaches the step of handing over the starting architecture diagram. Trigger on phrases like "give me the current system diagram", "excalidraw file for [system]", "baseline architecture for this interview", or any request to visualize the pre-existing system for a system-design scenario. Do NOT use this to diagram a proposed solution or a finished design — this skill only ever draws what exists BEFORE the feature is added.
---

# SYSD Excalidraw — Baseline Workspace Generator

## Purpose

Produce a `.excalidraw` file that shows the **current, pre-feature
architecture** of a real-world system, for a person practicing System
Design interviews. The file is a starting reference, not a solution: it
must never contain the new feature, its components, or any hint toward a
specific design.

This is typically the artifact handed to a candidate at the start of a mock
interview (see the `sysd-interviewer` skill, step 1 of its flow), but it can
also be requested standalone.

## Inputs required before generating

1. **System** — e.g. ride-sharing app, e-commerce platform, video streaming
   service, URL shortener.
2. **Scenario / feature to be added** — used ONLY for the problem-statement
   text in the sidebar, never to influence which components appear in the
   diagram.

If either is missing or ambiguous, ask before generating rather than
guessing.

## Hard rule: current system only

- Diagram only the components that plausibly exist **before** the new
  feature is added: client, edge/API layer, the core existing services, and
  their datastores.
- Never add new services, caches, queues, ML components, or any box whose
  only purpose is to solve the stated problem. If in doubt, leave it out —
  the candidate is supposed to design that part.
- The problem statement text is the only place the feature is mentioned.

## How to generate the file

Use `scripts/build_excalidraw.py` as a library — it provides `rect()`,
`text()`, and `arrow()` helper functions that emit well-formed Excalidraw
element dicts (see the script's docstring for signatures). Do not
hand-write raw Excalidraw JSON element-by-element; compose the diagram by
calling these helpers, matching the general pattern below (adjust
components, positions, and count of rows to the actual system):

```python
import sys
sys.path.insert(0, "scripts")
from build_excalidraw import rect, text, arrow, wrap_document, save_and_validate

elements = []

# --- Fixed left sidebar (always visible, never scrolled past) ---
elements.append(text(60, 30, "<System Name>\nCurrent System", 26, "#1e1e1e"))
elements.append(text(60, 110, "Problem statement:", 20, "#e03131"))
elements.append(text(60, 145, "<one-line ambiguous feature description>", 17))
elements.append(text(60, 210, "(Diagram shows the CURRENT\nsystem only — no solution yet.)", 14, "#868e96"))
elements.append(text(60, 320, "Notepad", 20, "#e03131"))
_, e = rect(60, 360, 300, 500, None); elements += e
elements.append(text(75, 375, "<< Add notes here >>", 16, "#868e96"))

# Vertical divider between sidebar and diagram
_, e = rect(420, 20, 2, 900, bg="#1e1e1e"); elements += e

# --- Diagram area (x >= 460), current-system components only ---
DIAGRAM_X0 = 460
elements.append(text(DIAGRAM_X0, 30, "Basic System Architecture", 22, "#1e1e1e"))
# ... rect()/arrow() calls for client, gateway, existing services, datastores ...

doc = wrap_document(elements)
save_and_validate(doc, "/mnt/user-data/outputs/<system>_current_system.excalidraw")
```

After writing, always run the validation step (`save_and_validate`, or
equivalent) which re-loads the JSON and checks every labeled rectangle's
bound-text height fits within its rectangle height — do this
programmatically, never by eye. Then present the file via whatever
file-delivery mechanism the harness provides so the user can download it.

## Layout rules (avoid known failure modes)

1. **Fixed left sidebar, always visible.** Reserve the left ~380px column
   for: title, "Problem statement:" (red, `#e03131`), the one-line feature
   description, a note that this shows the current system only, and a
   "Notepad" section with a large empty rectangle underneath. Separate the
   sidebar from the diagram with a thin vertical divider (a filled 2px-wide
   rectangle spanning the canvas height).
2. **Diagram starts to the right of the divider** (x ≈ 460+) and grows
   right/down as needed. It does not need to fit on one screen — the
   sidebar is what must stay visible, not the whole canvas.
3. **Box height ≥ 90–100px** for any labeled box. Compute label height as
   `fontSize * 1.25 * number_of_lines` and confirm it fits inside the
   rectangle height minus ~10px margin before writing the file.
4. **Vertical gap between rows ≥ 150px** so arrows and their labels don't
   overlap adjacent boxes.
5. **Text width**: approximate as `len(longest_line) * fontSize * 0.6` so
   text doesn't clip or overflow its container; give headers/paragraphs a
   wide enough box that they don't run off the canvas edge.
6. Use `arrow` elements for connections; `line` elements only for rare
   decorative/structural marks.
7. Consistent font scale: ~26–28 main title, ~18–20 section headers,
   ~14–16 box labels, ~14 small notes.

## Color conventions

- `#1e1e1e` (near-black): default stroke for existing components and body
  text.
- `#e03131` (red): section headers — "Problem statement:", "Notepad".
- `#868e96` (gray): placeholder/instructional text.
- Reserve green (`#2f9e44`) exclusively for a *fully-solved reference
  example* explicitly requested as such — never use it in a blank
  interview-baseline file, since no new components should be present there.

## Output checklist (verify all before presenting)

- [ ] Only pre-existing components are drawn — nothing that solves the
      stated problem.
- [ ] Left sidebar (title, problem statement, notepad) is spatially
      separate from the diagram and doesn't require scrolling right to see.
- [ ] Every labeled rectangle's bound text height fits within the rectangle
      height (checked in code, via `save_and_validate` or equivalent).
- [ ] JSON is valid and loads without errors.
- [ ] File saved and presented so the user can download and open it in
      Excalidraw.
