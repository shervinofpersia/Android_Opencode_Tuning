# belendershen — مدل‌سازی سه‌بعدی Headless برای OpenCode

اسکیل کار با **BelenderSHEN**؛ موتور مدل‌سازی سه‌بعدی Rust بدون Blender،
بدون OpenGL و بدون Python، مخصوص اندروید/Termux و سرورهای بدون گرافیک.
ایجنت با زبان declarative لوله‌ای (`.bshen`) مش می‌سازد، boolean و shell و
bevel می‌زند، رندر نرم‌افزاری می‌گیرد و خروجی GLB/STL/STEP/3MF می‌دهد.

## نصب

ستاپ هم‌نام در همین مخزن باینری را از سورس می‌سازد و اسکیل را نصب می‌کند:

```bash
bash install.sh belendershen          # از ریشه‌ی مخزن Tuning
# یا فقط اسکیل:
bash install.sh belendershen --skill-only
```

سورس پیش‌فرض `$HOME/dev/belendershen` است؛ با `BELENDERSHEN_SRC` مسیر دیگر
و با `BELENDERSHEN_REPO` آدرس گیت برای کلون خودکار قابل تنظیم است.

## استفاده

```bash
belendershen spec                        # مرجع کامل زبان
belendershen lint --json model.bshen     # بررسی watertight / تقاطع
belendershen eval --strict --out model.glb --render preview.png model.bshen
belendershen inspect model.glb           # حجم، آب‌بندی، سوراخ‌ها
```

نمونه‌ی آماده: [`examples/mug.bshen`](examples/mug.bshen)

لایسنس خود BelenderSHEN: ‏GPL-3.0-or-later.
