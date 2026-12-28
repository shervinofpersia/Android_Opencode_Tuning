# SHΞN™ VLESS — اسکیل‌های ورکر VLESS کلادفلر

‫یک ورکر سبک `VLESS-over-WebSocket` روی `Cloudflare Workers` به‌همراه یک اسکیل هوشمند که هر بار «کانفیگ بساز» را می‌شنود، شبکه را همان لحظه اسکن می‌کند و دقیقاً دو کانفیگ روی دامنه‌ی ورکر می‌سازد: `SHΞN™-AUTO` و `SHΞN™-AUTO-ED`.‬

## نصب (یک خط)

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-vless
```

‫این دستور هر دو اسکیل `shen-vless` و `shen-autoconfig` را در `~/.config/opencode/skills/` نصب می‌کند. برای نصب تکی هر اسکیل:‬

```bash
# فقط اسکیل دیپلوی
bash install.sh shen-vless --skill-only
# فقط اسکیل ساخت کانفیگ هوشمند
bash install.sh shen-autoconfig
```

## تحویل به کاربر (یک خط، بدون توکن و بدون `uuid` در دستور)

‫اگر ورکر را قبلاً ساخته‌ای و کاربرت از قبل یک لینک `vless://` گرفته، فقط همین یک خط نصب را به او بده:‬

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-vless
```

‫بعد در یک سشن تازه بگوید **«کانفیگ بساز»**. چون هنوز `state.json` ندارد، اسکیل از او می‌خواهد لینک `vless://` فعلی‌اش را یک‌بار پیست کند؛ از همان ورکر را می‌شناسد (`host`، `uuid`، `path`)، `state.json` را با `chmod 600` می‌سازد و بلافاصله شبکه‌ی خودش را تست می‌کند: سریع‌ترین پورت سالم `Cloudflare` را انتخاب و دوباره تایید می‌کند و دو کانفیگ `SHΞN™-AUTO` و `SHΞN™-AUTO-ED` را می‌دهد. بارهای بعد دیگر چیزی نمی‌پرسد. اگر هیچ مسیری جواب نداد، علت گزارش می‌شود و کانفیگ تست‌نشده داده نمی‌شود.‬

‫در خود `probe.py` این کار با پرچم `--config 'vless://…'` انجام می‌شود؛ نیازی به نوشتن `uuid` یا مسیر در دستور نصب نیست.‬

## استفاده

1. ‫`OpenCode` را باز کن.‬
2. ‫فقط **توکن `Cloudflare`** خودت را بده (دسترسی `Workers Scripts:Edit` و `Account Settings:Read`؛ ساده‌ترین راه قالب `Edit Cloudflare Workers` از [این صفحه](https://dash.cloudflare.com/profile/api-tokens)).‬
3. ‫بگو: **«کانفیگ بساز»**.‬

‫بار اول: `deploy.py` ورکر را روی حساب خودت می‌سازد، `UUID` و مسیر مخفی تازه تولید می‌کند، `state.json` را در `~/.shen-vless/` نگه می‌دارد و دو کانفیگ `vless://` روی دامنه‌ی ورکر تحویل می‌دهد: `SHΞN™-AUTO` و `SHΞN™-AUTO-ED`. خروجی پیش‌فرض از منطقه‌ی آمریکا (`aws:us-east-1`) خارج می‌شود.‬

‫بارهای بعد: اسکیل `shen-autoconfig` بدون توکن، همان لحظه این‌ها را تست می‌کند — `TCP` پایه، `DNS` دامنه‌ی ورکر، هندشیک `TLS` و ارتقای واقعی `WebSocket` روی `IP`های `DNS`، تأخیر مسیر و پورت‌های باز `Cloudflare` — و اگر مسیر دامنه جواب بدهد، همان دو کانفیگ `SHΞN™-AUTO` و `SHΞN™-AUTO-ED` را می‌سازد. آی‌پی تمیز تولید نمی‌شود. اگر مسیر دامنه جواب ندهد، صادقانه علتش را می‌گوید.‬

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
