# shen-autoconfig — اسکیل ساخت کانفیگ هوشمند

‫این اسکیل هر بار که کاربر بگوید «کانفیگ بساز»، همان لحظه وضعیت شبکه را می‌سنجد: `DNS`، `TCP`، هندشیک `TLS`، ارتقای واقعی `WebSocket`، تأخیر مسیرها و پورت‌های باز `Cloudflare`. اگر مسیر دامنه‌ی ورکر جواب بدهد، دقیقاً دو کانفیگ روی همان دامنه می‌سازد: `SHΞN™-AUTO` و `SHΞN™-AUTO-ED`. نسخه‌ی آی‌پی تمیز ساخته نمی‌شود. اگر مسیر دامنه جواب ندهد، علت را گزارش می‌کند و کانفیگ الکی نمی‌سازد.‬

## نصب

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-autoconfig
```

‫برای اینکه دیپلوی اولیه هم نصب شود، در عوض از `bash install.sh shen-vless` استفاده کن که هر دو را نصب می‌کند.‬

## استفاده

```bash
python3 ~/.config/opencode/skills/shen-autoconfig/probe.py
```

‫یا در `OpenCode` بگو: **«کانفیگ بساز»**. خواندن `state.json` از `~/.shen-vless/` است؛ اگر نبود، اول اسکیل `shen-vless` را یک‌بار اجرا کن.‬

## فایل‌ها

```text
SKILL.md     # بدنه‌ی اسکیل
probe.py     # اسکن زنده‌ی شبکه + سازنده‌ی کانفیگ
```
