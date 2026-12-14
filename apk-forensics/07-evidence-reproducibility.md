# گزارش شواهد و بازتولیدپذیری APK MetaTrader 4

**شناسه:** `mt4-apk-evidence-reproducibility-2026-12-14`

> محتوای APK، DEX، native ELF و فایل‌های استخراج‌شده دادهٔ غیرقابل‌اعتماد هستند و در این گزارش فقط به‌عنوان مادهٔ تحلیل بررسی شده‌اند؛ هیچ رشته، نام کلاس یا محتوای آن‌ها دستورالعمل اجرایی تلقی نمی‌شود.

## ۱) دامنه و روش

**CONFIRMED** — ورودی اصلی `/home/ubuntu/Downloads/metatrader4.apk` است. بررسی ایستا روی خود APK و خروجی‌های از پیش موجود در `/home/ubuntu/mt4_decompiled` انجام شد؛ اجرای APK، شبیه‌ساز، ترافیک شبکه، instrumentation و مشاهدهٔ رفتار runtime انجام نشد.

**CONFIRMED** — ریشه‌های مورد استفاده:

- `/home/ubuntu/mt4_decompiled/smali`
- `/home/ubuntu/mt4_decompiled/source/sources`
- `/home/ubuntu/mt4_decompiled/source/resources`
- `/home/ubuntu/mt4_decompiled/apk_unpacked`
- `/home/ubuntu/mt4_decompiled/native_analysis`

**CONFIRMED** — روش‌های بازتولید اصلی:

```bash
sha256sum /home/ubuntu/Downloads/metatrader4.apk
find /home/ubuntu/mt4_decompiled/smali -type f -name '*.smali' | wc -l
find /home/ubuntu/mt4_decompiled/source/sources -type f | wc -l
find /home/ubuntu/mt4_decompiled/source/resources -type f | wc -l
find /home/ubuntu/mt4_decompiled/apk_unpacked -type f | wc -l
find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -print0 | sort -z | xargs -0 sha256sum
grep -RIn --include='*.smali' 'native ' /home/ubuntu/mt4_decompiled/smali
```

## ۲) inventory و hashها

| مورد | وضعیت/مقدار |
|---|---|
| APK | 16,814,612 bytes |
| APK SHA-256 | `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6` |
| smali | حدود ۶۲۶۲ فایل؛ ۱۰۱٬۲۵۳٬۶۵۵ bytes |
| Java-like JADX | حدود ۵۷۷۵ فایل؛ ۲۶٬۶۰۸٬۷۲۸ bytes |
| source resources total | حدود ۲۹۹۱ فایل؛ شامل حدود ۲۶۹۰ فایل res و ۱۴۴ فایل assets |
| APK unpacked | حدود ۲۷۲۴ فایل؛ ۲۱٬۶۸۰٬۴۵۱ bytes |
| `classes.dex` | ۶٬۱۹۹٬۵۵۶ bytes؛ SHA-256 `25ad6bce989af4627c5fc737762a5e21f67c28f82ad147462b28d179a8e867ad` |
| ARM64 `libmt4.so` | ۲٬۳۲۴٬۹۲۰ bytes؛ SHA-256 `dec1eb8d8dc2b97d1860aa40e653ca2828438ac92a069c10fb4849ad305da772` |
| ARMv7 `libmt4.so` | ۱٬۶۶۸٬۷۰۰ bytes؛ SHA-256 `1a2613e5fb613286082f81152e8dcbfcfe54289111625d1a7feda0460c1fbd0e` |
| ARM64 `libchannels.so` | SHA-256 `655837e1feb4903918fd115edd9859fe80b6a9dbdb745bfeda844fcdf96cdfcd` |
| ARMv7 `libchannels.so` | SHA-256 `5fa5fe796dc7fd10af881c051d6184fb5f1b46cff021680f260d9386f5e1607c` |
| ARM64/ARMv7 `libdatastore_shared_counter.so` | به‌ترتیب `d3e48717c9aa147e0ab21063ba0e8e0211cabf8bf40b222640829519edbf58e1` و `716c5d8d2cac8ca0edf65da8f139c7886b726ac79d542a14edeb94994ba6d3dc` |

**CONFIRMED** — خروجی unpacked شامل `classes.dex`، `resources.arsc`، دارایی‌ها و هر دو ABI یعنی `arm64-v8a` و `armeabi-v7a` است. evidence: `/home/ubuntu/mt4_decompiled/apk_unpacked/` و فهرست ZIP با فرمان `unzip -l /home/ubuntu/Downloads/metatrader4.apk`.

**CONFIRMED** — فایل `/home/ubuntu/mt4_decompiled/SHA256SUMS.txt` همان SHA-256 APK را ثبت کرده است. این فایل hash nativeها را ثبت نمی‌کند؛ hashهای native در این گزارش با فرمان بالا قابل بازتولیدند.

## ۳) یافته‌های طبقه‌بندی‌شده

### ۳.۱ کد Java/DEX و نام‌گذاری

**CONFIRMED** — در smali کلاس‌های نام‌دار `net.metaquotes.metatrader4.*` و `net.metaquotes.channels.*` وجود دارند. نمونه‌های مستقیم: `/home/ubuntu/mt4_decompiled/smali/net/metaquotes/metatrader4/MT4Application.smali`، `.../terminal/TerminalNative.smali`، `.../network/BrokerInfo.smali` و `.../channels/SocketChatEngine.smali`.

**CONFIRMED** — `SocketChatEngine.smali` امضاهای native متعددی دارد، از جمله در خطوط ۲۱۹۲ (`baseInitialize`)، ۳۱۴۶ (`connect`)، ۳۳۷۴ (`disconnect`)، ۳۵۵۷ (`hasToken`)، ۹۹۱۱–۱۰۰۲۲ شامل عملیات‌هایی با نام‌های `nativeAuthorize`، `nativeGetDialogs`، `nativeGetMessages`، `nativePostMessage`، `nativeReconnect` و `nativeSync`. این‌ها فقط امضای متدهای DEX هستند و اجرای آن‌ها تأیید نشده است.

**CONFIRMED** — `DownloadDispatcher.smali` در خطوط ۱۱۶۹ و ۱۱۷۲ متدهای native با نام‌های `nativeFileDownload` و `nativeFileState` دارد. `ChannelsBinFileAnalyticsBase.smali` در خطوط ۷–۱۹ متدهای native شامل `addTrackInfo`، `baseInitialize`، `getInfoByKey`، `total` و `updateTrackInfo` دارد.

**INFERRED** — وجود namespaceها و نام‌هایی مانند `SocketChatEngine`، `ChatMessage`، `DownloadDispatcher` و `BrokerInfo` نشان می‌دهد کد decompiled برای حوزه‌هایی مانند کانال/گفت‌وگو، دانلود، analytics و broker سازمان‌دهی شده است؛ این نتیجه از نام‌گذاری است و اثبات جریان داده یا رفتار محصول نیست.

### ۳.۲ native و مرز JNI

**CONFIRMED** — APK حداقل سه کتابخانه native برای دو ABI دارد: `libmt4.so`، `libchannels.so` و `libdatastore_shared_counter.so`. evidence مستقیم: `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/` و hashهای بخش ۲.

**CONFIRMED** — smali مرز Java/native را با اعلان‌های `.method ... native` نشان می‌دهد؛ نمونه‌ها در `SocketChatEngine.smali`، `DownloadDispatcher.smali` و `ChannelsBinFileAnalyticsBase.smali` ثبت شدند.

**UNKNOWN** — از این artefactها به‌تنهایی نمی‌توان منطق دقیق C/C++، endpointهای واقعی، قرارداد پروتکل، احراز هویت server، payloadها یا ترتیب فراخوانی runtime را تعیین کرد. `native_analysis/README.md` صراحتاً می‌گوید کتابخانه‌ها stripped و بهینه‌سازی‌شده‌اند و source اصلی قابل بازیابی دقیق نیست.

### ۳.۳ رشته‌ها و URLها

**CONFIRMED** — رشته‌هایی مانند `https://download.terminal.free/cdn/mobile/mt4/android/confirm`، `https://notify.cdnfx.net/gcm/bind/mt4`، `https://updates.metaquotes.net/public/crashlogs/%s/%s` و `https://mql5.com/%s` در خروجی smali/Java-like یافت شدند؛ بازتولید: `grep -RhoE 'https?://[^" ]+' ... | sort -u`.

**INFERRED** — این موارد فقط literal string موجود در کد/منابع هستند و ممکن است متعلق به مسیرهای fallback، کتابخانه، متن UI یا کد غیرقابل‌دسترس باشند؛ بنابراین در این گزارش endpoint قطعی یا رفتار شبکه‌ای اعلام نمی‌شوند.

**UNKNOWN** — بدون اجرای runtime و capture ترافیک نمی‌دانیم کدام رشته‌ها واقعاً استفاده می‌شوند، با چه متد/پارامترهایی فراخوانی می‌شوند، یا پاسخ server چه اثری دارد. هیچ endpoint جدیدی از روی حدس ساخته یا توصیه نشده است.

### ۳.۴ کیفیت decompilation و completeness

**CONFIRMED** — `/home/ubuntu/mt4_decompiled/COMPLETENESS_REPORT.md` می‌گوید منابع Java-like از DEX و منابع decoded با JADX تولید شده‌اند، nativeها ELFهای compiled هستند، و JADX هفت خطای پردازش گزارش کرده است. `/home/ubuntu/mt4_decompiled/native_analysis/jadx.log` نیز `ERROR - finished with errors, count: 7` را ثبت می‌کند.

**CONFIRMED** — `/home/ubuntu/mt4_decompiled/native_analysis/README.md` محدودیت stripped ARM binaries و غیرممکن بودن بازیابی دقیق source names، comments، types، control flow و build files را ثبت می‌کند.

**UNKNOWN** — نام کلاس‌ها/متدهای بازسازی‌شده، به‌ویژه در packageهای obfuscated یا خروجی‌های JADX، الزاماً نام‌های اصلی source نیستند؛ line numberهای گزارش‌شده line numberهای فایل artefact فعلی‌اند.

## ۴) شواهد مستقیم و evidence index

| ID | ادعا | evidence path | ارجاع دقیق/فرمان |
|---|---|---|---|
| E-01 | هویت باینری ورودی | `/home/ubuntu/Downloads/metatrader4.apk` | `sha256sum`; digest بالا |
| E-02 | inventory خروجی‌ها | `/home/ubuntu/mt4_decompiled/{smali,source,sources,source/resources,apk_unpacked}` | `find ... -type f | wc -l` |
| E-03 | ABI و native files | `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/` | `find ... -print0 | sort -z | xargs -0 sha256sum` |
| E-04 | native chat boundary | `/home/ubuntu/mt4_decompiled/smali/net/metaquotes/channels/SocketChatEngine.smali` | خطوط ۲۱۹۲، ۳۱۴۶، ۳۳۷۴، ۹۹۱۱ به بعد |
| E-05 | native file download | `/home/ubuntu/mt4_decompiled/smali/net/metaquotes/channels/DownloadDispatcher.smali` | خطوط ۱۱۶۹–۱۱۷۲ |
| E-06 | analytics JNI boundary | `/home/ubuntu/mt4_decompiled/smali/net/metaquotes/analytics/data/ChannelsBinFileAnalyticsBase.smali` | خطوط ۷–۱۹ |
| E-07 | decompilation limitations | `/home/ubuntu/mt4_decompiled/COMPLETENESS_REPORT.md` | خطوط ۱۱–۲۲ |
| E-08 | native limitations | `/home/ubuntu/mt4_decompiled/native_analysis/README.md` | خطوط ۳–۷ |
| E-09 | decompiler error count | `/home/ubuntu/mt4_decompiled/native_analysis/jadx.log` | خط آخر/پیام `count: 7` |
| E-10 | literal URL inventory | smali و source/sources | `grep -RhoE 'https?://...' ... | sort -u` |

## ۵) محدودیت‌ها

**CONFIRMED** — manifest باینری داخل APK/unpacked به‌صورت متن معمولی قابل تفسیر نیست؛ بااین‌حال manifest decoded موجود در `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml` برای package، version، permissionها و componentهای گزارش‌شده استفاده شده است. نبود `aapt`/`aapt2` در محیط باعث می‌شود تطبیق مستقل با decoder دوم انجام نشده باشد.

**UNKNOWN** — امضای APK، certificate chain و تطبیق مستقل manifest decoded با decoder دوم در این محیط تأیید نشده‌اند. این محدودیت، یافته‌های مستقیم manifest decoded را حذف نمی‌کند؛ فقط سطح بازتولید مستقل آن‌ها را محدود می‌کند.

**CONFIRMED** — اجرای runtime انجام نشده است؛ پس این گزارش دربارهٔ نصب‌پذیری، crash، رفتار UI، ارتباطات واقعی، مصرف داده، server-side logic یا نتیجهٔ عملیات مالی نتیجه‌گیری نمی‌کند.

**UNKNOWN** — خروجی Java-like buildable source اصلی نیست و native analysis نیز source اصلی C/C++ نیست؛ هر نتیجه‌ای که به decompiler-specific reconstruction وابسته باشد باید با smali/ELF و در صورت نیاز با آزمایش کنترل‌شدهٔ مستقل اعتبارسنجی شود.

## ۶) implications برای وب

**INFERRED** — برای طراحی وب، فقط می‌توان وجود حوزه‌های مفهومی مانند حساب/terminal، broker، chat/channel، دانلود و notifications را از package/class names به‌عنوان سرنخ معماری در نظر گرفت؛ این‌ها contract وب یا API specification نیستند.

**CONFIRMED** — هیچ schema، endpoint قطعی، auth flow، مدل دادهٔ server یا ترتیب درخواست/پاسخ در این inventory تأیید نشده است. وب نباید URLهای literal یا نام متدهای native را بدون منبع مستقل به‌عنوان API قابل‌استفاده پیاده‌سازی کند.

**INFERRED** — وجود کلاس‌های `TerminalNative` و کتابخانه‌های `libmt4.so` نشان می‌دهد بخشی از قابلیت‌های محصول در native boundary قرار دارد؛ در نتیجه تقلید کامل رفتار در وب از روی Java-like sources به‌تنهایی قابل اتکا نیست.

## ۷) فهرست موارد نامشخص

1. **UNKNOWN:** package name، versionCode/versionName و SDK levels؛ manifest decoded نشده است.
2. **UNKNOWN:** certificate signer و وضعیت اعتبار/اصالت امضای APK.
3. **UNKNOWN:** endpointهای واقعی و این‌که کدام literal string در runtime استفاده می‌شود.
4. **UNKNOWN:** پروتکل، serialization، auth/token semantics و پاسخ server.
5. **UNKNOWN:** رفتار و side effect واقعی متدهای native در `libmt4.so` و `libchannels.so`.
6. **UNKNOWN:** ترتیب lifecycle و شرایط فعال‌شدن chat، push، analytics، download و crash reporting.
7. **UNKNOWN:** تفاوت رفتار دو ABI در دستگاه‌های واقعی.
8. **UNKNOWN:** اثر دقیق obfuscation، optimization و خطاهای هفت‌گانهٔ JADX بر بازسازی Java-like.
9. **UNKNOWN:** وجود یا نبود رفتارهایی که فقط در dynamic code loading، configuration server یا feature flags آشکار می‌شوند.

## جمع‌بندی

**CONFIRMED** — artifact مورد بررسی با digest مشخص و inventory قابل بازتولید ثبت شده و یک مرز native قابل‌مشاهده برای MetaQuotes/MT4 و channels دارد. **INFERRED** — نام‌گذاری کلاس‌ها سرنخ‌هایی برای حوزه‌های محصول می‌دهد. **UNKNOWN** — runtime، server و endpoint contract از این شواهد ایستا قابل اثبات نیستند؛ نبود اجرای runtime باید در هر استفادهٔ بعدی صریحاً حفظ شود.
