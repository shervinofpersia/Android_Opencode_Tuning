# shen-vless — اسکیل دیپلوی ورکر VLESS

‫اسکیل `OpenCode` برای ساخت و دیپلوی ورکر `VLESS-over-WebSocket` روی `Cloudflare Workers` فقط با یک توکن `Cloudflare`. ورکر را می‌سازد، `UUID` و مسیر مخفی تازه تولید می‌کند، ساب‌دامین `workers.dev` را فعال می‌کند و چند کانفیگ `vless://` تحویل می‌دهد.‬

## نصب

```bash
curl -fsSL https://raw.githubusercontent.com/wedontstay/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-vless --skill-only
```

‫برای نصب کامل (هر دو اسکیل با هم): `bash install.sh shen-vless`.‬

## پیش‌نیاز

- ‫`python3` (روی `Termux`: `pkg install python`).‬
- ‫توکن `Cloudflare` با دسترسی `Worker Scripts:Edit` و `Account Settings:Read`.‬

## استفاده

```bash
python3 ~/.config/opencode/skills/shen-vless/deploy.py --token "<CF_API_TOKEN>"
```

‫اسکیل `shen-autoconfig` بعد از اولین دیپلوی، برای هر «کانفیگ بساز» بدون توکن کار می‌کند.‬

## فایل‌ها

```text
SKILL.md     # بدنه‌ی اسکیل
deploy.py    # نصب‌کننده‌ی یک‌توکنه
worker.js    # ورکر VLESS
```

‫وضعیت در `~/.shen-vless/state.json` و کانفیگ‌ها در `~/.shen-vless/configs.txt` ذخیره می‌شوند.‬
