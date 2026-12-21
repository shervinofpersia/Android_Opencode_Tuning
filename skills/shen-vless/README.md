# SHΞN™ VLESS Worker

‫یک ورکر سبک `VLESS-over-WebSocket` روی `Cloudflare Workers` با اسکیل راه‌انداز یک‌توکنه. کاربر فقط توکن `Cloudflare` می‌دهد؛ اسکیل خودش `UUID`، مسیر مخفی، ساب‌دامین `workers.dev` را می‌سازد، دیپلوی می‌کند و چند کانفیگ آماده تحویل می‌دهد.‬

## فایل‌ها

```text
shen-vless/
  worker.js    # ورکر VLESS (UUID و path هنگام دیپلوی تزریق می‌شوند)
  deploy.py    # دیپلوی یک‌توکنه (فقط کتابخانه‌ی استاندارد پایتون)
  probe.py     # اسکن زنده‌ی شبکه و ساخت کانفیگ متناسب با وضعیت فعلی
  state.json   # مشخصات آخرین دیپلوی (host / uuid / path)
  configs.txt  # کانفیگ‌های آخرین مرحله (chmod 600)
```

‫دو اسکیل `OpenCode` هم ثبت شده‌اند:‬

- ‫`.config/opencode/skills/shen-vless/SKILL.md` — دیپلوی یک‌باره با توکن.‬
- ‫`.config/opencode/skills/shen-autoconfig/SKILL.md` — هر بار که بگویی «کانفیگ بساز»، شبکه را همان لحظه اسکن می‌کند و کانفیگ مناسب همین وضعیت را می‌سازد.‬

## پیش‌نیاز

‫فقط یک توکن API از `Cloudflare` با این دسترسی‌ها:‬

- ‫`Account` ← `Workers Scripts` ← `Edit`‬
- ‫`Account` ← `Account Settings` ← `Read` (برای پیدا کردن حساب؛ اگر `Account ID` را مستقیم بدهی لازم نیست)‬

‫ساده‌ترین راه: قالب آماده‌ی `Edit Cloudflare Workers` در [صفحه‌ی توکن‌ها](https://dash.cloudflare.com/profile/api-tokens).‬

## استفاده

```bash
python3 ~/shen-vless/deploy.py --token "<CF_API_TOKEN>"
```

‫گزینه‌ها:‬

- ‫`--account <ACCOUNT_ID>` — انتخاب حساب وقتی توکن به چند حساب دسترسی دارد.‬
- ‫`--name <name>` — نام ورکر باید خنثی و بی‌ربط باشد (بدون واژه‌های پروکسی/کانفیگ)؛ پیش‌فرض یک نام تصادفی ۸ حرفی است.‬
- ‫`--region <region>` — منطقه‌ی خروجی برای سرویس‌های حساس به کشور (پیش‌فرض `aws:us-east-1` یعنی آمریکا؛ مثلاً `gcp:asia-south1` یعنی هند؛ `none` یعنی نزدیک‌ترین به کاربر).‬
- ‫`--json` — خروجی ماشین‌خوان.‬
- ‫`--save <path>` — محل ذخیره‌ی کانفیگ‌ها (پیش‌فرض `~/.shen-vless/configs.txt`).‬

‫خروجی شامل کانفیگ اصلی `SHΞN™`، نسخه‌ی `SHΞN™-ED` (early-data) و چند نسخه با آی‌پی تمیز `Cloudflare` است. لینک را در `v2rayNG`، `sing-box` یا `Clash` اضافه کن.‬

## محدودیت‌های واقعی

- ‫هر ورکر حدود `100K` درخواست در روز؛ مناسب ۲ تا ۳ کاربر.‬
- ‫فقط `TCP`؛ `UDP` پشتیبانی نمی‌شود.‬
- ‫قوانین `Cloudflare` اجرای پروکسی روی `Workers` را محدود کرده؛ برای همین از یک حساب دوم استفاده کن و چیز مهمی روی آن نگذار.‬
- ‫توکن و کانفیگ‌ها را محرمانه نگه دار.‬
