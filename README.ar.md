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
  <img src="docs/launcher.png" alt="Samba Launcher main window" width="800">
</p>

<div dir="rtl">

ينزّل Samba Launcher إصدار ماينكرافت المناسب ويشغّله وينقل اللاعب مباشرة إلى خادم SambaSMP. بُنيت النافذة باستخدام PyQt5.

## الميزات

- **تشغيل بنقرة واحدة:** يثبّت Minecraft 1.21.11 ويدخل الخادم.
- **مجلد لعبة منفصل:** يستخدم <code dir="ltr">.sambasmp</code> دون المساس بنسختك العادية.
- **حارس الاتصال:** يغلق اللعبة عند انقطاع الاتصال، أو عند بدء عالم فردي، أو إذا لم يدخل أحد خلال 150 ثانية.
- **شاشة تحميل مخصصة:** يغيّر الشعار في نسخة من إصدار اللعبة لا في الأصل.
- **خلفية فيديو:** يشغّل فيديو اختياريًا مع الصوت.
- **ملف واحد:** ينشئ <code dir="ltr">build.bat</code> ملف <code dir="ltr">.exe</code> باستخدام PyInstaller.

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

شغّل البرنامج واكتب اسم اللاعب ثم اضغط زر البدء.

</div>

```bash
python samba_launcher.py
```

<div dir="rtl">

لاستخدام خلفية فيديو، ضع ملف <code dir="ltr">backroundvideo.mp4</code> الخاص بك بجانب البرنامج. يُضبط عنوان الخادم عبر <code dir="ltr">SERVER_IP</code> في بداية <code dir="ltr">samba_launcher.py</code>.

</div>

<div dir="rtl">

## بنية المشروع

</div>

```text
samba_launcher.py
build.bat
requirements.txt
samba.png
docs/
```

<div dir="rtl">

## القيود المعروفة

- **حقل كلمة المرور غير مستخدم بعد:** لا يُفحص ولا يُحفظ ولا يُرسل. لا تكتب كلمة مرور حقيقية.
- لا يوجد تسجيل دخول عبر Microsoft ولا تحقق من الملكية. تبدأ اللعبة باسم غير متصل، لذلك تعمل فقط على الخوادم في الوضع غير المتصل.
- فحص الحظر يقرأ ملفًا محليًا وليس إجراءً أمنيًا.
- تحصل اللعبة دائمًا على 4 غيغابايت من الذاكرة.
- الواجهة باللغة التركية.

## المساهمات والمصادر

من إعداد Efe. استُخدمت أدوات الذكاء الاصطناعي في إعداد المشروع ووثائقه. غير تابع لشركتي Mojang أو Microsoft.

## الترخيص

منشور بموجب [ترخيص MIT](LICENSE).

---

<sub>هذه الترجمة آلية.</sub>

</div>
