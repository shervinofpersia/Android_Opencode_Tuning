---
name: belendershen
description: Headless 3D modeling for OpenCode agents via BelenderSHEN, a Rust CLI engine (no Blender, no OpenGL, no Python) that builds meshes from a declarative pipe language (.bshen) and exports GLB/STL/STEP/3MF with software rendering. Use when the user asks to model, generate, inspect, repair, or render a 3D object/part, or to produce CAD/printable files on Android/Termux or a headless server.
version: 1.0.0
---

# BelenderSHEN — headless 3D modeling for OpenCode

BelenderSHEN is a small Rust binary (`belendershen`, ~1.5–3 MB) that turns a
declarative pipe-language script (`.bshen`) into real geometry: primitives,
booleans, shell, bevel, swept tubes, materials, software render (PNG/SVG),
and CAD export (GLB / STL / STEP / 3MF). It runs on Android/Termux and
headless servers — no Blender, no GPU, no Python.

## Setup

Install with the matching setup in this repository
(`setups/belendershen/`), which builds the binary from source and installs
this skill. The source is cloned by default from the public repository
https://github.com/shervinofpersia/belendershen (override the local tree
with `BELENDERSHEN_SRC`, or set `BELENDERSHEN_REPO` to another git URL). Verify before modeling:

```bash
command -v belendershen && belendershen version
```

If the binary is missing, run the setup — do not improvise a replacement
modeler and do not claim a model exists until `eval` produced the file.

## Workflow (always this loop)

1. **Read the language reference first** — it is the source of truth and
   changes between versions:

   ```bash
   belendershen spec
   ```

2. **Write a `.bshen` script.** Units first, named parts, pipe operations:

   ```bshen
   units("mm")

   body = cyl(40, 96, z0=0, segs=64)
     | shell(4, open_top=true)
     | bevel(bottom_rim, 2, 1)
     | bevel(top_rim, 1, 1)

   handle = tube(bezier([(38,0,82),(74,0,78),(85,0,46),(72,0,16),(38,0,13)], segs=32), r=9)

   mug = body
     | add(handle)
     | mat("ceramic", color=(0.86,0.30,0.26), metallic=0.05, roughness=0.45)
     | smooth(35)
   ```

3. **Lint before export** (watertightness, self-intersection, tolerances):

   ```bash
   belendershen lint --json model.bshen
   ```

   Fix every error it reports; warnings about open shells or near-contact
   booleans usually mean the part will fail slicing/printing later.

4. **Evaluate + export + preview in one step:**

   ```bash
   belendershen eval --strict --out model.glb --render preview.png model.bshen
   ```

   `--strict` makes geometry problems fail loudly instead of silently
   exporting a broken mesh. Use `.stl` / `.step` / `.3mf` in `--out` for
   print/CAD targets.

5. **Inspect the result** and report real numbers, not vibes:

   ```bash
   belendershen inspect model.glb   # volume, watertight, holes, bounds
   belendershen render --out p.png model.bshen
   belendershen draw   --out p.svg model.bshen
   ```

6. **Iterate**: adjust dimensions/operations in the script (keep it as the
   single source of truth), re-lint, re-eval. Show the user the preview
   image and the inspect summary.

## Rules

- Keep the `.bshen` script next to its exports; never hand-edit exported
  meshes as the "fix".
- State units explicitly (`units("mm")` unless the user asks otherwise)
  and confirm overall dimensions from `inspect` before calling a part done.
- For printable parts, require watertight output from `lint`/`inspect`;
  if it is not watertight, say so plainly instead of shipping it.
- A GBNF grammar for constrained decoding ships with the source at
  `grammar/belendershen_pipe.gbnf` — use it when generating scripts with a
  local model that supports grammar-constrained output.
- BelenderSHEN is GPL-3.0-or-later; keep its license with redistributed
  binaries/source.
