<img src="assets/banner.png" alt="☬ SHΞN™ Android OpenCode Tuning" width="100%">

<div align="center">

# SHΞN™ · Android OpenCode Tuning

**ترفندها، اسکیل‌ها و ستاپ‌های OpenCode روی اندروید — ساخته‌شده روی Termux، بدون PC**

Strategist: **SHΞЯVIN™**  ·  Brand: **SHΞN™**

[فارسی](#-فهرست) · [English](#english)

</div>

هر آیتم این ریپو **مستقل** است و لینک جداگانه دارد. هر کدام را خواستید، با **یک خط دستور** نصب کنید:

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- <item-id>
```

> © 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.
> ابزارها و اسکیل‌ها برای استفاده‌ی شخصی آزادند؛ بازنشر، فروش یا حذف امضای سازنده مجاز نیست.
> Trademarks / brands: **SHΞN™**, **SHΞЯVIN™**, **☬Exclusive SHΞN™ made** — see [LICENSE](LICENSE).

---

## 📦 فهرست

| آیتم | نوع | چه کاری می‌کند |
|---|---|---|
| [`portable-android-build`](skills/portable-android-build/) | **Skill** | ساخت کامل اپ اندروید (Kotlin + Jetpack Compose) بدون Android Studio و بدون SDK؛ کامپایل، امضا و انتشار APK با GitHub Actions |
| [`keybank`](setups/keybank/) | **Setup + Skill** | بانک کلید گردشی برای OpenCode؛ چرخش خودکار بین چند کلید API وقتی سرویس محدودیت (429/401) می‌دهد |
| [`rtl-chat`](setups/rtl-chat/) | **Setup** | رفع به‌هم‌ریختگی نوشتار فارسی با کد و واژه‌ی انگلیسی در چت؛ نصب قاعده‌ی سراسری در `AGENTS.md` + بسته‌ی راهنمای قابل اشتراک |
| [`shen-vless`](setups/shen-vless/) | **Setup + Skill** | ورکر `VLESS-over-WebSocket` روی `Cloudflare Workers` با یک توکن؛ اسکیل دیپلوی + اسکیل «کانفیگ بساز» که دو کانفیگ دامنه‌محور (`SHΞN™-AUTO` و `SHΞN™-AUTO-ED`) تحویل می‌دهد |
| [`shen-autoconfig`](skills/shen-autoconfig/) | **Skill** | اسکن زنده‌ی شبکه (`DNS`/`TCP`/`TLS`/`WebSocket`/پورت‌ها) و ساخت همان دو کانفیگ روی دامنه‌ی ورکر؛ بدون آی‌پی تمیز |
| [`shen-voice-line-bypass`](skills/shen-voice-line-bypass/) | **Skill** | ☬Exclusive SHΞN™ made — **SHΞN™ Voice Line Bypass**؛ بایپس مسیر اصلی Voice Call اوپن‌کد از GPT Live و xAI و تزریق Gemini 3.8 Live همراه با Tool Calling فعال؛ سورس انگلیسی و مکاتبه فارسی |
| [`oh-my-access`](skills/oh-my-access/) | **Skill** | کنترل گوشی اندروید خودتان از داخل OpenCode با Oh My Access |
| [`muse-link`](skills/muse-link/) | **Skill** | پل دوطرفه‌ی OpenCode و Muse روی ntfy |
| [`team-work`](skills/team-work/) | **Skill** | ارکستراسیون چندمدله‌ی ساب‌ایجنت‌ها |
| [`termufix-operator`](skills/termufix-operator/) | **Skill** | اپراتور جلسه‌های نجات Termufix |
| [`skill-scout`](skills/skill-scout/) | **Skill** | جستجوی اسکیل موجود پیش از ساخت جدید |
| [`agent-harness-construction`](skills/agent-harness-construction/) · [`android-clean-architecture`](skills/android-clean-architecture/) · [`coding-standards`](skills/coding-standards/) · [`iterative-retrieval`](skills/iterative-retrieval/) · [`kotlin-patterns`](skills/kotlin-patterns/) | **Skill** | اسکیل‌های مهندسی (origin: ECC، با انتساب) |
| [`beatapi`](skills/beatapi/) | **Skill** | داده‌ی اجتماعی/وب/رسانه با BeatAPI (منبع رسمی BeatAPI) |
| [`terminux-charcoal-theme`](setups/terminux-charcoal-theme/) | **Setup** | تم زغالی/نارنجی Terminux برای TUI |
| [`termunix-skin`](setups/termunix-skin/) | **Setup** | اسکین آزمایشی GUI اوپن‌کد |
| [`opencode-watchdog`](setups/opencode-watchdog/) | **Setup** | واچ‌داگ عمومی بک‌اندهای محلی |
| [`belendershen`](setups/belendershen/) | **Setup + Skill** | موتور مدل‌سازی سه‌بعدی Headless با Rust (بدون Blender)؛ ساخت مش، boolean، رندر و خروجی GLB/STL/STEP/3MF از داخل OpenCode |
| [`provider-config-template`](strategies/provider-config-template.md) | **Strategy** | قالب امن کانفیگ پراوایدر/مدل با placeholder کلید |

---

## 📱 portable-android-build — اسکیل ساخت اپ اندروید

به ایجنت خود (OpenCode یا Claude Code) یاد می‌دهد یک اپ اندروید را از صفر بسازد، از طریق GitHub API کد را پوش کند، با یک کلید امضای دائمی APK امضاشده بسازد و به‌صورت GitHub Release منتشر کند — بدون اینکه Android Studio یا SDK روی گوشی نصب باشد. شامل: تنظیم یک‌باره‌ی کلید امضا در GitHub Secrets، نسخه‌بندی امن (بروزرسانی بدون حذف اپ)، قالب پروژه‌ی آماده، و استانداردهای طراحی و R8.

**نصب برای OpenCode** (در `~/.config/opencode/skills/`):

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- portable-android-build
```

**نصب برای Claude Code** (در `~/.claude/skills/` — OpenCode هم همین مسیر را می‌خواند):

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- portable-android-build --claude
```

**نصب فقط برای یک پروژه** (در `./.opencode/skills/`):

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- portable-android-build --project
```

پیش‌نیازها: `python3` و یک توکن GitHub (با مجوز `repo` + `workflow`). بعد از نصب، در یک سشن جدید به ایجنت بگویید: *«یک اپ اندروید بساز…»* — اسکیل خودش فعال می‌شود.

📄 [مشاهده‌ی SKILL.md](skills/portable-android-build/SKILL.md) · [نصب دستی](skills/portable-android-build/README.md)

---

## 🔑 keybank — بانک کلید گردشی OpenCode

اگر چند کلید API از یک سرویس دارید، این ستاپ یک پروکسی محلی می‌سازد که وقتی OpenCode به محدودیت (429/401/402/403/5xx) می‌خورد، خودش بی‌صدا به کلید بعدی می‌رود — بدون اینکه سشن بمیرد یا کاری لازم باشد. SSE واقعی، cooldown به تفکیک (کلید، مدل)، و مدیریت با یک CLI ساده (`shen-bank`).

**نصب (یک خط):**

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- keybank --yes
```

📄 [راهنمای کامل](setups/keybank/README.md) · [SKILL.md](skills/keybank/SKILL.md)

---

## ✍️ rtl-chat — نوشتار فارسی و انگلیسی در چت

اگر جمله‌های فارسی که کد یا واژه‌ی انگلیسی دارند در چت به‌هم می‌ریزند یا نقطه جابه‌جا می‌شود، این ستاپ یک قاعده‌ی نوشتار سراسری در `AGENTS.md` نصب می‌کند. هر پاراگرافِ ترکیبی با نشانه‌های جهتِ یونیکد بسته می‌شود، مسیرها و دستورها سالم می‌مانند، و پیوندها قابل کلیک نوشته می‌شوند. بسته‌ی راهنمای کامل هم برای اشتراک‌گذاری مستقیم همراهِ آن است.

**نصب (یک خط):**

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- rtl-chat
```

📄 [راهنمای کامل](setups/rtl-chat/README.md) · [بسته‌ی قابل اشتراک](setups/rtl-chat/RTL-CHAT-PACK.md)

---

## ⚡ shen-vless — ورکر VLESS روی Cloudflare Workers

یک ورکر سبک `VLESS-over-WebSocket` به‌همراه اسکیل هوشمند. کاربر فقط توکن `Cloudflare` می‌دهد و می‌گوید «کانفیگ بساز»؛ اسکیل ورکر را روی حساب خودش دیپلوی می‌کند، **قبل و بعد از ساخت شبکه را واقعاً تست می‌کند** (شش پورت `Cloudflare` با هندشیک `TLS` + `WebSocket`، انتخاب سریع‌ترین پورت سالم و تایید دوباره‌اش) و فقط اگر تست رد نشود دقیقاً دو کانفیگ `vless://` روی دامنه‌ی ورکر تحویل می‌دهد: `SHΞN™-AUTO` و `SHΞN™-AUTO-ED`؛ وگرنه هیچ کانفیگی نمی‌دهد و علت را می‌گوید. خروجی پیش‌فرض از آمریکا (`aws:us-east-1`) است. آی‌پی تمیز تولید نمی‌شود.

**نصب (یک خط — هر دو اسکیل با هم):**

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-vless
```

‫**برای کاربری که از قبل کانفیگ گرفته:** همین یک خط نصب کافی است — هیچ `uuid` یا مسیری لازم نیست داخل دستور بگذاری:‬

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-vless
```

‫بعد کاربر در یک سشن تازه می‌گوید «کانفیگ بساز». بار اول، اسکیل اگر `state.json` را پیدا نکند، از او می‌خواهد همان لینک `vless://` فعلی‌اش را یک‌بار پیست کند؛ از همان، ورکر را می‌شناسد، `state.json` را می‌سازد و تست شبکه‌ی خودش را انجام می‌دهد. بارهای بعد دیگر چیزی نمی‌پرسد.‬

📄 [راهنمای کامل](setups/shen-vless/README.md) · [SKILL.md دیپلوی](skills/shen-vless/SKILL.md) · [SKILL.md اتوکانفیگ](skills/shen-autoconfig/SKILL.md)

---

## 🎙 shen-voice-line-bypass — SHΞN™ Voice Line Bypass

‫☬Exclusive SHΞN™ made — **SHΞN™ Voice Line Bypass** یک Gateway محلی روی `127.0.0.1:28571` جلوی سرور OpenCode روی `127.0.0.1:28570` می‌سازد و مسیر اصلی Voice Call اپ OpenCode اندروید را از `GPT Live` و `xAI` دور می‌زند و `Gemini 3.8 Live` را با **Tool Calling فعال** (`delegate` و `end_voice_session`) تزریق می‌کند. توکن یک‌بارمصرف Gemini با دستور سیستم، صدا و ابزارها داخل خودش ساخته می‌شود تا مسیر محدود Gemini Live واقعاً ابزارها را ببیند.‬

‫فقط به کلید `Gemini API` نیاز دارد؛ هیچ کلید OpenAI یا xAI نمی‌خواهد. به هیچ پلاگین کنترل گوشی وابسته نیست و مراحل اپ را دستی و به فارسی راهنمایی می‌کند. اگر گوگل مستقیم در دسترس نباشد، رله خصوصی `Cloudflare Worker` را خودکار و با اطلاعات موجود Cloudflare می‌سازد؛ پیشنهاد یا ساخت کانفیگ VPN/VLESS در این اسکیل وجود ندارد و ارتباط از شبکه‌ی سالم فعلی دستگاه یا رله‌ی خصوصی برقرار می‌شود. سورس، اسکریپت‌ها و مستندات انگلیسی هستند و اسکیل موظف است با کاربر فارسی صحبت کند.‬

**نصب (یک خط):**

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-voice-line-bypass
```

📄 [صفحه‌ی اسکیل](skills/shen-voice-line-bypass/README.md) · [SKILL.md](skills/shen-voice-line-bypass/SKILL.md) · [HANDOFF.md](skills/shen-voice-line-bypass/HANDOFF.md)

---

## 🗂 ساختار ریپو (برای آیتم‌های آینده)

```
Android_Opencode_Tuning/
├── install.sh              ← نصاب عمومی: bash install.sh <item-id> [options]
├── skills/                 ← اسکیل‌های ایجنت (قابل بارگذاری در OpenCode / Claude Code)
│   └── <item-id>/
│       ├── SKILL.md        ← بدنه‌ی اسکیل (frontmatter: name + description)
│       └── …               ← فایل‌های جانبی اختیاری (scripts/، references/، …)
├── setups/                 ← ابزارها و ستاپ‌های آماده‌ی اجرا برای OpenCode
│   └── <item-id>/
│       ├── install.sh      ← الزامی؛ نصاب عمومی همین را اجرا می‌کند
│       └── …               ← bin/، lib/، dist/ و…
└── strategies/             ← راهنماهای متنی/پرومپت (نصب ندارند؛ فقط لینک مستقیم)
    └── <item-id>.md
```

**قانون افزودن آیتم جدید** — بدون هیچ تغییری در نصاب عمومی:

1. پوشه (یا فایل) را با یک **id یکتای kebab-case** در دسته‌ی درست بسازید: `skills/<id>/SKILL.md` یا `setups/<id>/install.sh`.
2. برای اسکیل، در frontmatter فیلدهای `name` و `description` را بنویسید (OpenCode اسکیل را از روی `description` به ایجنت معرفی می‌کند).
3. برای ستاپ، `install.sh` باید **idempotent** باشد (اجرای دوباره امن باشد).
4. یک `README.md` کوتاه داخل پوشه‌ی آیتم بگذارید (برای اسکیل‌های جدید انگلیسی) و سطر آن را به جدول «فهرست» بالا اضافه کنید.
5. لینک اختصاصی آیتم همین‌جا ثبت می‌شود: `https://github.com/shervinofpersia/Android_Opencode_Tuning/tree/main/skills/<id>`

نصاب عمومی (`install.sh`) ابتدا `setups/<id>/install.sh` را می‌گردد (نصب کامل)، و اگر نبود `skills/<id>/SKILL.md` را نصب می‌کند — پس یک آیتم می‌تواند هم ستاپ داشته باشد و هم اسکیل، بدون تداخل.

---

## English

**SHΞN™ Android OpenCode Tuning** is a curated hub of skills, setups and strategies for running OpenCode on Android/Termux — no PC, no Android Studio required. Every item is independent and installs with one line:

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- <item-id>
```

| Item | Type | What it does |
|---|---|---|
| [`portable-android-build`](skills/portable-android-build/) | Skill | Full Android app pipeline (Kotlin + Compose) with no local SDK: push via the GitHub API, build signed release APKs on GitHub Actions, publish versioned GitHub Releases |
| [`keybank`](setups/keybank/) | Setup + Skill | Local rotating API key-bank for OpenCode — automatic failover on 429/401/402/403/5xx with real SSE streaming and per-(key, model) cooldown |
| [`rtl-chat`](setups/rtl-chat/) | Setup | Fixes mixed Persian/English and code rendering in OpenCode chat via a global `AGENTS.md` writing rule (Unicode RLE/PDF) + a shareable guide |
| [`shen-vless`](setups/shen-vless/) | Setup + Skill | VLESS-over-WebSocket Worker on Cloudflare Workers with one token; deploy skill + a "make config" skill that delivers two domain-based configs (main + ED) |
| [`shen-autoconfig`](skills/shen-autoconfig/) | Skill | Live scan (DNS/TCP/TLS/WebSocket/ports) that validates the worker hostname path and builds `SHΞN™-AUTO` + `SHΞN™-AUTO-ED` only |
| [`shen-voice-line-bypass`](skills/shen-voice-line-bypass/) | Skill | **☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass**: bypasses the stock OpenCode Android voice lane (GPT Live / xAI) and injects **Gemini 3.8 Live** with **tool calling active** (`delegate` + `end_voice_session`); English source, Persian conversation, no phone-control plugin or VPN-config dependency |

### SHΞN™ Voice Line Bypass

**☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass** adds a transparent local
gateway (`127.0.0.1:28571`) in front of the OpenCode server (`127.0.0.1:28570`) and
injects a native **Gemini 3.8 Live** Server Voice provider into the OpenCode Android
app. Voice calls bypass the stock **GPT Live / xAI** lanes; no OpenAI or xAI key is
needed. Each ephemeral Gemini token carries the full setup with **tool calling active**
(`delegate` and `end_voice_session`). The skill asks only for the Gemini API key,
auto-deploys a private Cloudflare Worker relay if direct Google access is blocked,
works without any phone-control plugin, and guides the user manually in Persian while
keeping its source and docs in English.

**Tags:** `SHΞN™` · `Voice Line Bypass` · `Gemini 3.8 Live` · `Gemini Live` ·
`OpenCode Android` · `Server Voice` · `Tool Calling` · `GPT Live bypass` ·
`xAI bypass` · `Local Gateway` · `Cloudflare Worker relay` · `Termux` · `International source`

**Install:**

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-voice-line-bypass
```

📄 [Skill page](skills/shen-voice-line-bypass/README.md) · [SKILL.md](skills/shen-voice-line-bypass/SKILL.md) · [HANDOFF.md](skills/shen-voice-line-bypass/HANDOFF.md)

**Install options for skills:** `--claude` (install to `~/.claude/skills`, read by Claude Code and OpenCode), `--project` (install to `./.opencode/skills`). Setup items forward their own options (e.g. `--yes`).

**Repository layout:** `skills/<id>/SKILL.md` (agent skills) · `setups/<id>/install.sh` (runnable tools) · `strategies/<id>.md` (guides shared by link). To add a new item, create its folder with a unique kebab-case id — the master installer picks it up automatically.

---

<div align="center">

**SHΞN™ · Android OpenCode Tuning**
Strategist: SHΞЯVIN™ · © 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.

☬Exclusive SHΞN™ made

</div>

<sub>OpenCode logo © its owners (MIT). Community tuning pack — not affiliated with the OpenCode team.</sub>
