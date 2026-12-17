# AI PC Control

برنامج مفتوح المصدر على جهاز صاحب الجهاز: يتصل به أي AI يدعم **MCP** بإذن
صاحب الجهاز، فيشوف الشاشة ويحرك الماوس والكيبورد بأوامر قصيرة جدًا توفر
التوكن. إذا حرك صاحب الجهاز الماوس بنفسه، يوقف البرنامج فورًا ويسأل: أكمل؟

An open-source program on the device owner's PC. Any **MCP-capable** AI
connects with the owner's permission, sees the screen, and drives mouse and
keyboard with very short, token-efficient commands. If the owner moves the
mouse, control pauses instantly.

## الصدق قبل الحماس / Honest limits

- مو كل AI يقدر يتصل. لازم الـAI أو التطبيق يدعم MCP. الشات العادي ما
  بيتصل لمجرد إرسال ملف. / Only MCP-capable AIs can connect.
- ما فيه مفتاح شراء من عندنا: البرنامج عندك، واشتراكك عند الـAI يبقى
  اشتراكك. / No API key to buy from us; your AI subscription stays yours.
- تغبيش الحساس: تقدر تحدد مناطق شاشة تتغبش دائمًا في `config.json`
  (`blur_regions`)، بس التغبيش التلقائي لكلمات السر مو مضمون 100%. الحماية
  الحقيقية: جلسة بإذنك، إيقاف عند حركتك، موافقات، وسجل كامل. / Blur
  regions are configurable; automatic secret-blurring is NOT guaranteed.
- **لا تحديث تلقائي أبدًا.** النسخة اللي تحملها تبقى كما هي؛ أي تحديث
  تاخذه بنفسك من مستودع GitHub الرسمي فقط. / No auto-update, ever.
  Update only yourself, only from the official repo.

## القائمة الوحدة / The one list

كل القواعد اللي تحكم الـAI قبل ما يمسك الماوس في ملف واحد: `RULES.md`،
ويستلمها الـAI تلقائيًا عند الاتصال. التطوير يصير فيها هي بس.
All rules live in one file, `RULES.md`, sent to the AI on connect.

## الأوامر القصيرة / Short commands

| الأمر | المعنى / Meaning | مثال |
|---|---|---|
| `S` | صورة شاشة / screenshot | `S` |
| `M x y` | حرك الماوس / move | `M 500 300` |
| `L` `R` `D` | كلك يسار/يمين/دبل | `L` |
| `T نص` | اكتب / type | `T hello` |
| `K زر` | زر أو اختصار / key or combo | `K ctrl+c` `K win+r` |
| `W n` | سكرول / scroll | `W -5` |
| `P` / `G` / `X` | إيقاف / استئناف / إنهاء الجلسة | `P` |

سلسلة وحدة: `M 500 300;L;T hello;K enter` — حرف واحد لكل فعل، بدل أكواد
طويلة تصرف التوكن.

## الموافقات / Approval categories

- **عادي** (تحريك، كلك، كتابة، فتح برامج): يشتغل مباشرة بدون سؤال.
- **شخصي/خطير** (حذف، إرسال، تسجيل دخول، إلغاء تثبيت): نافذة موافقة على
  شاشتك، والرفض يوقف الفعل. بدون واجهة = رفض تلقائي.
- **حكومي/بنكي/دفع**: مرفوض نهائيًا، صاحب الجهاز يسويه بنفسه. القائمة
  عامة بالتصنيف مو بأسماء مواقع محددة، وتقدر توسعها في `agent.py`.

Normal actions run directly; personal/delete/send ask on screen;
government/bank/payment are refused outright.

## الألعاب / Games warning

قبل أي لعبة: الـAI يبحث هل اللعبة تمنع البوتات/AI. إذا ممنوع، ما يلعب.
إذا أصر صاحب الجهاز بعد التحذير، أي بان أو عقوبة على مسؤوليته وحده.
Check each game's rules first; a ban after warning is the owner's risk.

## التثبيت بأمر واحد / One-command install (v1)

فك الملف، وافتح PowerShell داخل المجلد، والصق أمرًا واحدًا:

```
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

بيسألك yes/no على كل الموافقات وحدة وحدة. **أي no = إيقاف كامل**، ما
ينثبت شيء ولا تنعطى صلاحية. إذا كلها yes: يثبت الحزم، ويصير يشتغل live
تلقائيًا مع كل دخول Windows، وبدون أي تحديث تلقائي أبدًا. ما يتصل بأي
شخص ثاني؛ الرابط الوحيد هو الـAI اللي توصله أنت (MCP) أو مفتاح API تحطه
أنت ويتخزن على جهازك.

بعد التثبيت: انسخ الرسالة من `MESSAGE-FOR-AI.md` وأرسلها للـAI حقك.

One command asks yes/no on every approval; any no stops everything.
All yes installs, enables live autostart at logon, never auto-updates,
and connects to nobody except the AI you connect yourself.

## التشغيل على Windows / Run on Windows

```
pip install -r requirements.txt
python agent.py --dry-run "M 500 300;L"   :: تجربة آمنة، ما يتحرك شيء
python agent.py --live "S"                :: تحكم فعلي بعد موافقتك
```

ربط الـAI (MCP): أضف في إعدادات MCP عند الـAI:

```json
{
  "mcpServers": {
    "ai-pc-control": {
      "command": "python",
      "args": ["C:\\path\\to\\ai-pc-control\\mcp_server.py"],
      "env": { "AI_PC_LIVE": "1" }
    }
  }
}
```

بدون `AI_PC_LIVE=1` كل شيء Dry-run. أداة وحدة اسمها `pc` تستقبل الأمر
القصير، وصورة الشاشة ترجع للـAI كصورة.

## السجل / Audit log

كل جلسة وأمر وموافقة ورفض ينكتب في `audit.log`. النص المكتوب ما ينحفظ
نصيًا، بس طوله وبصمته. / Everything is logged; typed text is hashed.

## مكتبة Skills / Skills library

مجلد `skills/` فيه ملف لكل برنامج يعلم الـAI كيف يستخدمه (مثال: Blender).
الـAI يحمل Skill البرنامج عند الحاجة فقط، ويسألك: أحذفه بعد الاستخدام
ولا أحفظه؟ كثرة الـSkills ممكن تأثر على الإجابات، فالأفضل عند الحاجة فقط.
See `skills/README.md`.

## المساهمة / Contributing

المشروع open source عشان الناس تطوره وتصلح أخطاءه. افتح Issue أو Pull
Request، وكل مساهمة تُراجع قبل القبول. الاستخدام على جهاز غيرك بدون إذنه
ممنوع ومسؤولية المستخدم قانونيًا.

## الجدولة / Scheduling 

مهام تتكرر كل ساعة/يوم/أسبوع مع ملاحظة كردت متوقع لكل تشغيلة:

```
python scheduler.py add --every 1h --prompt "افحص موقعي وبلغني بالمشاكل" --budget "max ~5000 tokens/run"
python scheduler.py list
python scheduler.py due
python scheduler.py remove <id>
```

الجدولة تسجل وتبلغ بس؛ ما تحرك الماوس بنفسها. كل تشغيلة جلسة بإذن صاحب
الجهاز وبنفس تصنيفات الموافقة، والـAI يوقف عند حد الكردت ويبلغ. أداة MCP
اسمها `schedule` لنفس الشيء من داخل الـAI.
Scheduling records prompt+interval+budget; runs stay owner-approved.

## ربط البرامج أولًا / Connectors first 

ترتيب ثابت: API/MCP/إضافة رسمية ← CLI أو ملفات ← أتمتة البرنامج نفسه ←
الماوس آخر حل. `connectors.py` فيه إرشاد عام (OBS, Blender, VS Code,
Discord bot رسمي, إيميل...) بدون أي أسرار؛ صاحب الجهاز يربط حساباته بنفسه.
أداة MCP: `skill` مع `action=connect`.
Official connectors first, mouse last. No credentials in this project.

## تحميل Skills / Loading skills 

`skills.py` + أداة MCP `skill`: `action=list` يعرض المتاح،
`action=load, name=blender` يحمل Skill البرنامج عند الحاجة فقط، وبعدها
الـAI يسألك: أحذفه ولا أحفظه؟ كثرة الـSkills ممكن تضعف الإجابات.
Load per-program skills on demand only.

## ممنوع: محاكاة الماوس البشري / No human-mouse simulation

**هذا المشروع ما فيه محاكاة ماوس بشري ولا تجاوز لكشف البوتات، ولا بينضاف.**
الحركة مباشرة وواضحة أنها أتمتة. إذا موقع/برنامج منع البوتات أو الـAI،
نحترم المنع ونوقف؛ البديل ربط رسمي أو خطوة يسويها صاحب الجهاز أو شرح من
صور/فيديو يرسلها.
No human-like mouse paths, no anti-bot evasion, ever. Respect blocks.

## الرخصة / License

MIT — شوف `LICENSE`. ملاحظة: MIT تسمح بإعادة البيع؛ منع البيع يحتاج رخصة
ثانية ويخليه مو open source بالمعنى المعروف.
