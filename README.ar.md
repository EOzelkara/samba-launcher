<h1 align="center">Samba Launcher</h1>

<p align="center">مشغّل ماينكرافت مخصص لخادم SambaSMP.</p>

<p align="center">
  <a href="README.md">🇺🇸 English</a> |
  <a href="README.tr.md">🇹🇷 Türkçe</a> |
  <a href="README.de.md">🇩🇪 Deutsch</a> |
  <a href="README.es.md">🇪🇸 Español</a> |
  <a href="README.ja.md">🇯🇵 日本語</a> |
  <a href="README.ar.md">🇸🇦 العربية</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-yellow?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.x">
  <img src="https://img.shields.io/badge/PyQt5-desktop-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PyQt5">
  <img src="https://img.shields.io/badge/Minecraft-1.21.11-blue?style=for-the-badge" alt="Minecraft 1.21.11">
  <img src="https://img.shields.io/badge/platform-Windows-purple?style=for-the-badge" alt="Platform: Windows">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" alt="MIT License"></a>
</p>

<p align="center">
  <img src="docs/launcher.png" alt="النافذة الرئيسية لـ Samba Launcher" width="800">
</p>

<div dir="rtl">

يسجّل Samba Launcher دخولك بحساب موقع SambaSMP، ويثبّت إصدار ماينكرافت المناسب، وينقلك مباشرة إلى الخادم. النافذة مبنية باستخدام PyQt5 وتبدو كمكعّب مقتطع من جزيرة ماينكرافت طافية.

## الميزات

- **حالة الخادم:** يعرض: مفتوح (مع عدد اللاعبين) أو مغلق أو لا يوجد إنترنت. لا تبدأ اللعبة والخادم مغلق.
- **حقل عنوان الخادم:** إذا تغيّر العنوان اكتب `name` أو `name:port`، ويعيد زر واحد العنوان الافتراضي.
- **حساب الموقع:** يؤخذ اسم اللاعب من الحساب. تُرسل كلمة المرور إلى خادم الحسابات فقط ولا تُحفظ أبدًا.
- **سجّل الدخول أولًا ثم العب عند فتح الخادم:** يمكن تسجيل الدخول والخادم مغلق. بعدها ينتظر زر أخضر **HAZIR** (جاهز) يبدأ اللعبة عندما يكون الخادم مفتوحًا. زر «Hesap değiştir» يبدّل الحساب، وتنتهي الجلسة بإغلاق المشغّل.
- **حارس الاتصال:** يغلق اللعبة إذا انقطع الاتصال، أو بدأ عالم فردي، أو لم يدخل أحد خلال 150 ثانية، ثم يعود ويوضّح السبب.
- **نافذة على شكل جزيرة:** حواف شفافة متعرّجة، وشعار يتكوّن من المكعّبات، وفيديو خلفية، وموسيقى أصلية متكررة.
- **مجلد لعبة مستقل:** يستخدم `.sambasmp` فلا يمسّ ماينكرافت العادي لديك.
- **ملف واحد:** ينشئ `build.bat` ملف `.exe` باستخدام PyInstaller.

## التثبيت

يتطلب ويندوز وPython 3. يجب أن تملك Minecraft: Java Edition.

</div>

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

<div dir="rtl">

## الاستخدام

شغّل المشغّل، وسجّل الدخول باسم المستخدم وكلمة المرور لحساب الموقع (**GİRİŞ YAP**)، ثم اضغط **HAZIR** لبدء اللعبة.

</div>

```bash
python samba_launcher.py
```

<div dir="rtl">

لإنشاء ملف `.exe` شغّل `build.bat`. ولإضافة فيديو خلفية مرّر مساره أو عدة مقاطع بالترتيب: تُوصل بانتقالات بكسلية في حلقة متصلة، ويعاد ترميزها دون صوت بدقة 960x544. لا تتغير الملفات الأصلية.

</div>

```bash
build.bat "C:\path\to\backroundvideo.mp4"
build.bat "C:\path\a.mp4" "C:\path\b.mp4" "C:\path\c.mp4"
```

<div dir="rtl">

## بنية المشروع

</div>

```text
samba_launcher.py
sunucu.py
hesap.py
oyun.py
ayar.py
tema.py
video.py
video_hazirla.py
SambaLauncher.spec
build.bat
requirements.txt
samba.png
samba.ico
muzik.wav
yazi/
docs/
```

<div dir="rtl">

## القيود المعروفة

- يتم التحقق من الحساب داخل المشغّل فقط. وهو لا يحمي الخادم؛ وكلمة مرور `/login` داخل اللعبة منفصلة.
- لا يوجد تسجيل دخول بحساب Microsoft ولا تحقق من الملكية. تبدأ اللعبة باسم غير متصل، لذا تعمل على خوادم الوضع غير المتصل فقط.
- يعمل حارس الاتصال على جهاز اللاعب وليس إجراءً أمنيًا.
- لا يمكن كتابة عناوين IPv6 في حقل العنوان.
- ملف `.exe` غير موقّع رقميًا، لذا قد يحذّر Windows SmartScreen منه.
- لنظام ويندوز فقط. واجهة البرنامج باللغة التركية.

## الإسهامات والمصادر

من إعداد Efe. استُخدمت أدوات الذكاء الاصطناعي في الشيفرة والتصميم والموسيقى والتوثيق. لُحّنت الموسيقى بالشيفرة لهذا المشغّل. الخطوط: [Jersey 15](yazi/OFL-Jersey15.txt) و[Hanken Grotesk](yazi/OFL-HankenGrotesk.txt) (SIL OFL). تُرسم خامات المكعّبات بالشيفرة ولا تُنسخ خامات Mojang. غير مرتبط بشركة Mojang أو Microsoft.

## الترخيص

منشور بموجب [رخصة MIT](LICENSE).

</div>

---

<sub>هذه الترجمة آلية.</sub>
