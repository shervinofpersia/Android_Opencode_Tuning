# SHΞN™ VLESS — اسکیل‌های ورکر VLESS کلادفلر

‫یک ورکر سبک `VLESS-over-WebSocket` روی `Cloudflare Workers` به‌همراه یک اسکیل هوشمند که هر بار «کانفیگ بساز» را می‌شنود، شبکه را همان لحظه اسکن می‌کند و کانفیگ متناسب با وضعیت فعلی را می‌سازد.‬

## نصب (یک خط)

```bash
curl -fsSL https://raw.githubusercontent.com/wedontstay/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-vless
```

‫این دستور هر دو اسکیل `shen-vless` و `shen-autoconfig` را در `~/.config/opencode/skills/` نصب می‌کند. برای نصب تکی هر اسکیل:‬

```bash
# فقط اسکیل دیپلوی
bash install.sh shen-vless --skill-only
# فقط اسکیل ساخت کانفیگ هوشمند
bash install.sh shen-autoconfig
```

## استفاده

1. ‫`OpenCode` را باز کن.‬
2. ‫فقط **توکن `Cloudflare`** خودت را بده (دسترسی `Workers Scripts:Edit` و `Account Settings:Read`؛ ساده‌ترین راه قالب `Edit Cloudflare Workers` از [این صفحه](https://dash.cloudflare.com/profile/api-tokens)).‬
3. ‫بگو: **«کانفیگ بساز»**.‬

‫بار اول: `deploy.py` ورکر را روی حساب خودت می‌سازد، `UUID` و مسیر مخفی تازه تولید می‌کند، `state.json` را در `~/.shen-vless/` نگه می‌دارد و چند کانفیگ `vless://` تحویل می‌دهد.‬

‫بارهای بعد: اسکیل `shen-autoconfig` بدون توکن، همان لحظه این‌ها را تست می‌کند — `TCP` پایه، `DNS` دامنه‌ی ورکر، هندشیک `TLS` و ارتقای واقعی `WebSocket` روی `IP`های `DNS` و `IP`های تمیز `Cloudflare`، تأخیر هر مسیر و پورت‌های باز `Cloudflare` — و بر اساس نتیجه، کانفیگ درست همین شبکه را می‌سازد (دامنه یا `IP` تمیز، پورت مناسب و نسخه‌ی `ED`). اگر هیچ مسیری جواب ندهد، صادقانه علتش را می‌گوید.‬

## فایل‌ها

```text
skills/shen-vless/
  SKILL.md      # اسکیل دیپلوی
  deploy.py     # نصب‌کننده‌ی یک‌توکنه (فقط کتابخانه‌ی استاندارد پایتون)
  worker.js     # ورکر VLESS-over-WebSocket
skills/shen-autoconfig/
  SKILL.md      # اسکیل ساخت کانفیگ هوشمند
  probe.py      # اسکن زنده‌ی شبکه + سازنده‌ی کانفیگ
setups/shen-vless/
  install.sh    # نصب هر دو اسکیل با هم
```

‫وضعیت و کانفیگ‌ها در `~/.shen-vless/` ذخیره می‌شوند (`state.json` و `configs.txt` با `chmod 600`).‬

## چند نکته

- ‫هر ورکر حدود `100K` درخواست در روز؛ مناسب ۲ تا ۳ کاربر.‬
- ‫فقط `TCP`؛ `UDP` پشتیبانی نمی‌شود.‬
- ‫قوانین `Cloudflare` اجرای پروکسی روی `Workers` را محدود کرده؛ بهتر است روی حساب دوم باشد.‬
- ‫توکن و کانفیگ‌ها را محرمانه نگه دار.‬
