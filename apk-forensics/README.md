# پروندهٔ forensic APK MetaTrader 4

این پوشه مجموعهٔ گزارش‌های تحلیل ایستای یک APK Android و شواهد بازتولیدپذیر آن است. APK موضوع بررسی در `/home/ubuntu/Downloads/metatrader4.apk` قرار دارد و SHA-256 اصلی آن چنین است:

```text
c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6
```

## محدودیت مهم

APK، DEX، smali، XML، Java-like decompilation، strings و ELFهای native در این کار فقط دادهٔ تحلیل هستند. هیچ‌کدام دستورالعمل اجرایی تلقی نشده‌اند. APK اجرا نشده است؛ emulator، دستگاه واقعی، instrumentation، packet capture و بررسی پاسخ server انجام نشده‌اند. بنابراین این پوشه رفتار شبیه‌سازی‌شده، نام متد، resource یا URL literal را رفتار واقعی APK معرفی نمی‌کند.

## ساختار پوشه

```text
apk-forensics/
├── README.md                         # همین راهنما
├── 00-executive-summary.md           # جمع‌بندی نهایی و اولویت‌های وب
├── 01-package-manifest.md            # package، manifest، permission و component
├── 02-screens-navigation-ui.md       # صفحه‌ها، shell، navigation و منابع UI
├── 03-settings-resources-assets.md   # settings، strings، colors و assetها
├── 04-network-protocols.md           # network، TLS، push و URLهای مشاهده‌شده
├── 05-storage-account-order-logic.md # storage، account، trade و order declarations
├── 06-native-jni-security.md         # ELF، JNI، hardening و شواهد امنیتی
├── 07-evidence-reproducibility.md    # inventory، hash و بازتولیدپذیری
├── 08-web-specification-and-gaps.md  # specification وب و خلأهای شواهد
└── 09-evidence-index.md               # نمایهٔ گزارش‌ها و مسیرهای evidence
```

ریشهٔ شواهد استخراج‌شده در `/home/ubuntu/mt4_decompiled` است و زیرشاخه‌های اصلی آن `smali/`، `source/sources/`، `source/resources/`، `apk_unpacked/` و `native_analysis/` هستند.

## از کجا شروع کنیم؟

- برای verdict و مرزبندی confirmed/inferred/unknown، [`00-executive-summary.md`](00-executive-summary.md) را بخوانید.
- برای یافتن هر گزارش، artifact، مسیر و فرمان بازتولید، [`09-evidence-index.md`](09-evidence-index.md) را بخوانید.
- برای هویت APK و manifest به گزارش `01` بروید.
- برای بازسازی shell، صفحه‌ها و routeهای UI گزارش‌های `02` و `08` را بخوانید.
- برای settings و storage گزارش‌های `03` و `05` را بررسی کنید.
- برای network، push، JNI و native security گزارش‌های `04` و `06` را همراه با `native_analysis/` بخوانید.
- برای hashها، inventory و کیفیت decompilation گزارش `07` مرجع است.

## روش بازتولید پایه

```bash
# بررسی هویت APK
sha256sum /home/ubuntu/Downloads/metatrader4.apk

# inventory خروجی‌های استخراج‌شده
find /home/ubuntu/mt4_decompiled/smali -type f -name '*.smali' | wc -l
find /home/ubuntu/mt4_decompiled/source/sources -type f | wc -l
find /home/ubuntu/mt4_decompiled/source/resources -type f | wc -l
find /home/ubuntu/mt4_decompiled/apk_unpacked -type f | wc -l

# hash همهٔ کتابخانه‌های native
find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -name '*.so' -print0 \
  | sort -z | xargs -0 sha256sum

# مشاهدهٔ خطوط شواهد با شمارهٔ خط
nl -ba /home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml | sed -n '1,220p'
nl -ba /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java | sed -n '1,180p'
```

## قواعد خواندن گزارش‌ها

برچسب **CONFIRMED** فقط برای چیزی است که در artifact یا خروجی ثبت شده است. برچسب **INFERRED** تفسیر طراحی یا معماری بر پایهٔ نام‌گذاری و اتصال شواهد است. برچسب **UNKNOWN** یعنی تعیین آن به runtime، server، امضای APK، schema native یا دادهٔ واقعی نیاز دارد.

`Java-like` منبع اصلی و قابل build نیست. گزارش کیفیت decompilation هفت خطای پردازش JADX را ثبت می‌کند. کتابخانه‌های native stripped و بهینه‌سازی‌شده‌اند. نبودن یک کلاس یا متد در decompilation نیز به‌تنهایی اثبات نبودن آن در binary یا runtime نیست.

برای استفادهٔ وب، از شواهد UI و domain objectها برای طراحی surface و stateهای رابط استفاده کنید. endpoint، احراز هویت، قرارداد سفارش، پروتکل broker، token، device ID یا signature را از روی URL literal و نام native حدس نزنید. این موارد به قرارداد رسمی backend و آزمون کنترل‌شده نیاز دارند.

## وضعیت artifactها

گزارش‌ها در این پوشه سندهای نهایی تحلیل هستند. فایل‌های APK و extraction خارج از این پوشه و در مسیرهای ذکرشده نگهداری می‌شوند. هش‌ها و مسیرهای اصلی در `09-evidence-index.md` ثبت شده‌اند تا تغییر یا جابه‌جایی artifactها قابل تشخیص باشد.

## artifactهای داخل مخزن

برای corpus مستقل از workspace، به `evidence/README.md` بروید. APK اصلی بدون تغییر، بستهٔ کامل استخراج و manifest decoded در آنجا نگهداری می‌شوند. `evidence/artifacts/mt4_rebuilt_signed.apk` نسخهٔ بازسازی‌شدهٔ آزمایشی است و نباید با APK اصلی یکسان فرض شود.

## ممیزی دوم و وضعیت واقعی کامل‌بودن

پس از بررسی دوبارهٔ corpus، نتیجه این است که ساختار ایستای APK به‌خوبی مستند شده، اما ادعای «همه‌چیز کامل» قابل اثبات نیست. برای جزئیات کمبودها به [ممیزی کامل‌بودن](10-completeness-audit.md)، [backlog شواهد مفقود](11-missing-evidence-and-next-steps.md) و پوشهٔ `audit/` مراجعه کنید. `deep-static-inventory.txt` نیز inventory خام‌تر و reproducible از صفحات، منابع، URLها، storage، JNI و native analysis است.

## Ledgerهای قابل استفاده برای ساخت وب

برای کار مستقیم روی specification، ledgerهای TSV در `evidence/ledgers/` قرار دارند و با `tools/build_static_ledgers.py` بازتولید می‌شوند. این ledgerها فهرست‌های خط‌دار و hashدار برای navigation، منابع، storage، URLها، JNI، ELF و کلاس‌های دامنه‌ای می‌دهند؛ آن‌ها جایگزین runtime capture یا API رسمی broker نیستند.
