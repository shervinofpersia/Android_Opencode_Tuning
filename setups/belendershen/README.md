# belendershen — ستاپ موتور سه‌بعدی BelenderSHEN

باینری **BelenderSHEN** (موتور مدل‌سازی سه‌بعدی Headless با Rust، بدون
Blender/OpenGL/Python) را از سورس می‌سازد و همراه اسکیل هم‌نامش برای
OpenCode نصب می‌کند تا ایجنت بتواند مدل سه‌بعدی بسازد، رندر بگیرد و خروجی
GLB/STL/STEP/3MF بدهد.

## پیش‌نیاز

- Rust ‏>= 1.82 — در Termux: ‏`pkg install rust`
- سورس BelenderSHEN: پیش‌فرض از ریپوی عمومی
  https://github.com/shervinofpersia/belendershen کلون می‌شود؛ با
  `BELENDERSHEN_SRC` مسیر محلی دیگر، یا با `BELENDERSHEN_REPO` آدرس گیت
  دیگری برای کلون خودکار وقتی سورس نیست.

## نصب

```bash
bash install.sh              # بیلد + نصب باینری و اسکیل
bash install.sh --check      # فقط گزارش وضعیت
bash install.sh --skill-only # فقط اسکیل
bash install.sh --uninstall  # حذف باینری و اسکیل (سورس می‌ماند)
```

باینری در `${BELENDERSHEN_BIN_DIR:-$HOME/.local/bin}` و اسکیل در
`~/.config/opencode/skills/belendershen` نصب می‌شود. اجرای دوباره امن است.

## بررسی

```bash
belendershen version
belendershen eval --strict --out mug.glb --render mug.png \
  ~/.config/opencode/skills/belendershen/examples/mug.bshen
```

لایسنس BelenderSHEN: ‏GPL-3.0-or-later.
