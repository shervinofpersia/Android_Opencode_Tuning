# skills/ — اسکیل‌های ایجنت

هر اسکیل یک پوشه است: `skills/<id>/SKILL.md` (+ فایل‌های جانبی اختیاری مثل `scripts/`، `references/`).

## قواعد

- `<id>` = **kebab-case یکتا** = شناسه‌ی اسکیل در OpenCode = نام پوشه‌ی نصب.
- فایل `SKILL.md` باید frontmatter داشته باشد با `name` (نام نمایشی) و `description` (OpenCode از همین توضیح برای معرفی اسکیل استفاده می‌کند).
- اسکیل باید **خودکفا** باشد: فایل‌های جانبی را کنار `SKILL.md` بگذارید و با مسیر نسبی به آن‌ها اشاره کنید.
- `README.md` داخل پوشه، صفحه‌ی فرود گیت‌هاب است و هنگام نصب کپی **نمی‌شود**.

## نصب

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- <id> [--claude|--project]
```

- پیش‌فرض: `~/.config/opencode/skills/<id>/`
- `--claude`: `~/.claude/skills/<id>/` (هم Claude Code و هم OpenCode می‌خوانند)
- `--project`: `./.opencode/skills/<id>/`

مسیرهای شناخته‌شده‌ی OpenCode: `~/.config/opencode/skills`، `~/.claude/skills`، `~/.agents/skills` (global) و `.opencode/skills`، `.claude/skills`، `.agents/skills` (project).

## اسکیل‌های فعلی

| id | توضیح |
|---|---|
| [`portable-android-build`](portable-android-build/) | ساخت اپ اندروید با GitHub Actions، بدون Android Studio/SDK |
| [`keybank`](keybank/) | نصب و کار با بانک کلید گردشی OpenCode (ستاپ کامل در [`setups/keybank`](../setups/keybank/)) |
| [`shen-vless`](shen-vless/) | دیپلوی یک‌توکنه‌ی ورکر `VLESS` روی `Cloudflare Workers` (ستاپ کامل در [`setups/shen-vless`](../setups/shen-vless/)) |
| [`shen-autoconfig`](shen-autoconfig/) | «کانفیگ بساز»: اسکن زنده‌ی شبکه + ساخت کانفیگ متناسب با وضعیت فعلی |
| [`shen-voice-line-bypass`](shen-voice-line-bypass/) | ☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass: injects Gemini 3.8 Live with tool calling into OpenCode Android; bypasses GPT Live / xAI lane; English source, Persian replies |
