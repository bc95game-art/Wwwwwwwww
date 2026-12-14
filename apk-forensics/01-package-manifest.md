# گزارش forensic: package، manifest، components و permissions در MetaTrader 4

**شناسه گزارش:** `01-package-manifest`
**موضوع:** APK اصلی MetaTrader 4، فقط در حوزه package/manifest/components/permissions
**وضعیت تحلیل:** تحلیل ایستا؛ اجرای APK، emulator، مشاهده runtime، ترافیک شبکه و آزمون تعامل componentها انجام نشده است.

> **هشدار روش‌شناختی:** APK، DEX، smali، Java-like decompilation، XML و فایل‌های native دادهٔ غیرقابل اعتماد برای تحلیل هستند و به‌عنوان دستورالعمل اجرا تلقی نشده‌اند. این گزارش فقط آن‌ها را توصیف می‌کند.

## 1) دامنه و روش

### دامنه

این گزارش به موارد زیر محدود است: شناسهٔ package، نسخه و SDK، permissionهای اظهارشده، تعریف componentها و exported/permission آن‌ها، intent-filterها، provider authorityها، application metadata و شواهد کد/فایل مرتبط. endpoint، منطق server، رفتار واقعی runtime و نتیجهٔ امنیتی قطعی فراتر از manifest ادعا نمی‌شود.

### ورودی‌ها و hash

- APK ورودی: `/home/ubuntu/Downloads/metatrader4.apk`
- SHA-256 APK: `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6`
- manifest decoded مورد استفاده: `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml`
- SHA-256 manifest decoded: `baa086907ce611bba2125e0af08f504469b661754ced74f6621cfea0b8899d53`
- manifest موجود در unpacked APK: `/home/ubuntu/mt4_decompiled/apk_unpacked/AndroidManifest.xml`؛ SHA-256: `91a5cac881081bfb586530c6174c0039ccd311d2b47545e53fe400e0bcfa42d0`
- دستور بازتولید hash: `sha256sum /home/ubuntu/Downloads/metatrader4.apk /home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml /home/ubuntu/mt4_decompiled/apk_unpacked/AndroidManifest.xml`

### روش قابل بازتولید

1. manifest decoded با شمارهٔ خط: `nl -ba /home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml`.
2. شمارش و استخراج ساختاریافته: اسکریپت Python با `xml.etree.ElementTree` روی همان manifest؛ شمارش activity/service/receiver/provider/permission و چاپ `android:exported`، `android:permission` و `android:enabled`.
3. بررسی archive: `unzip -l /home/ubuntu/Downloads/metatrader4.apk`.
4. بررسی Java-like: فایل‌های زیر در `/home/ubuntu/mt4_decompiled/source/sources` خوانده شدند. این‌ها بازسازی decompiler هستند، نه source اصلی.
5. بررسی native فقط از یادداشت موجود در `/home/ubuntu/mt4_decompiled/native_analysis/README.md`؛ تحلیل native به نتیجه‌گیری دربارهٔ componentهای manifest تبدیل نشده است.

## 2) خلاصهٔ package و build metadata

- **[CONFIRMED]** package برابر `net.metaquotes.metatrader4` است؛ شاهد: `AndroidManifest.xml:8`.
- **[CONFIRMED]** `versionCode=1494` و `versionName=400.1494` است؛ شاهد: `AndroidManifest.xml:3-4`.
- **[CONFIRMED]** `minSdkVersion=24` و `targetSdkVersion=36` هستند؛ `compileSdkVersion=37` و codename آن `17` است؛ شاهد: `AndroidManifest.xml:6-12`.
- **[CONFIRMED]** application نام `net.metaquotes.metatrader4.MT4Application`، `allowBackup=false`، `extractNativeLibs=false`، hardware acceleration فعال و `requestLegacyExternalStorage=true` دارد؛ شاهد: `AndroidManifest.xml:76-87`.
- **[CONFIRMED]** metadata شامل `gitCommitHash=80921c89a36fffc8ab079e0936ca2a90958d385e` است؛ شاهد: `AndroidManifest.xml:106-108`. این مقدار فقط یک رشتهٔ اظهارشده در manifest است و انتساب provenance مستقل برای آن انجام نشده است.
- **[UNKNOWN]** از این شواهد به‌تنهایی نمی‌توان اصالت انتساب APK به سازنده، کانال توزیع، یا تطابق commit با مخزن اصلی را تأیید کرد؛ امضای APK با `apksigner` در محیط حاضر قابل بررسی نبود چون ابزار موجود نبود.

## 3) permissionها و featureها

### permissionهای platform و vendor

- **[CONFIRMED]** permissionهای اظهارشده در manifest عبارت‌اند از: `INTERNET`، `ACCESS_NETWORK_STATE`، `READ_PHONE_STATE`، `GET_ACCOUNTS`، `VIBRATE`، `WAKE_LOCK`، `POST_NOTIFICATIONS`، `READ_EXTERNAL_STORAGE` و `WRITE_EXTERNAL_STORAGE` با `maxSdkVersion=32`؛ شاهد: `AndroidManifest.xml:14-23`.
- **[CONFIRMED]** permissionهای دیگر شامل `com.google.android.c2dm.permission.RECEIVE`، `USE_BIOMETRIC`، `USE_FINGERPRINT`، `RECEIVE_BOOT_COMPLETED`، `FOREGROUND_SERVICE` و `com.google.android.finsky.permission.BIND_GET_INSTALL_REFERRER_SERVICE` هستند؛ شاهد: `AndroidManifest.xml:55-60`.
- **[CONFIRMED]** APK چهار permission سفارشی با `protectionLevel=signature` تعریف می‌کند: `net.metaquotes.metatrader4.permission.INTENTS`، `DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`، `permission.PROCESS_PUSH_MSG` و `permission.PUSH_PROVIDER`؛ permission `PUSH_WRITE_PROVIDER` نیز تعریف شده است؛ شاهد: `AndroidManifest.xml:27-30` و `61-75`.
- **[INFERRED]** وجود permissionهای notification/push، wake lock، network و storage نشان می‌دهد manifest برای قابلیت‌های اعلان، دسترسی شبکه، نگهداری/اشتراک برخی فایل‌ها و هماهنگی پس‌زمینه طراحی شده است؛ این نتیجه از نام permissionهاست و استفادهٔ واقعی یا زمان‌بندی آن‌ها را ثابت نمی‌کند.
- **[CONFIRMED]** featureها شامل OpenGL ES `0x20000`، touchscreen اجباری و Wi-Fi غیر اجباری هستند؛ شاهد: `AndroidManifest.xml:48-54`.
- **[UNKNOWN]** اینکه permissionهای runtime واقعاً از کاربر درخواست شده یا grant شده‌اند، از manifest قابل تعیین نیست؛ به‌ویژه `POST_NOTIFICATIONS`، `READ_PHONE_STATE`، biometric و storage نیاز به مشاهدهٔ runtime/مدیریت سیستم‌عامل دارند.

## 4) componentهای application

اسکریپت ساختاریافته، ۹ activity، ۱۶ service، ۱۰ receiver و ۶ provider را در manifest decoded شمارش کرد. شمارش شامل componentهای محصول و کتابخانه‌های Firebase/Google/Huawei/AndroidX است.

### Activityها

- **[CONFIRMED]** `net.metaquotes.metatrader4.p016ui.MainActivity` با `exported=true`، `launchMode=singleTask` و intent-filterهای MAIN/SEARCH/LAUNCHER تعریف شده است؛ شاهد: `AndroidManifest.xml:109-120`.
- **[CONFIRMED]** همین activity برای VIEW با categoryهای DEFAULT/BROWSABLE و دادهٔ `scheme=metatrader4` و `host=*`، و برای SEND با MIMEهای `image/*`، `text/plain` و `video/*` intent-filter دارد؛ شاهد: `AndroidManifest.xml:121-147`.
- **[CONFIRMED]** `StartupErrorActivity` با `exported=false` تعریف شده است؛ شاهد: `AndroidManifest.xml:148-154`.
- **[INFERRED]** intent-filterهای SEND و scheme سفارشی، سطح ورودی‌هایی را که سیستم یا برنامه‌های دیگر می‌توانند به MainActivity پیشنهاد کنند افزایش می‌دهد؛ اما اعتبارسنجی ورودی، اثر آن و مسیر بعدی فقط با تحلیل متدهای runtime و تست لازم قابل تعیین است.

### Serviceها و receiverهای مرتبط با محصول

- **[CONFIRMED]** `net.metaquotes.metatrader4.notification.FCMService` با action `com.google.firebase.MESSAGING_EVENT` و `exported=false` ثبت شده است؛ شاهد: `AndroidManifest.xml:88-94`.
- **[CONFIRMED]** `net.metaquotes.metatrader4.notification.HMService` برای action `com.huawei.push.action.MESSAGING_EVENT`، با `exported=false` و enabled وابسته به `@bool/hmsServiceEnabled` ثبت شده است؛ شاهد: `AndroidManifest.xml:95-102`.
- **[CONFIRMED]** `net.metaquotes.channels.PushEventReceiver` با `exported=false` و actionهای Firebase ID/event، CHAT_REPLY، REGISTRATION، BIND و SYNCHRONIZE ثبت شده است؛ شاهد: `AndroidManifest.xml:155-167`.
- **[CONFIRMED]** `net.metaquotes.channels.PushJobService` با `android.permission.BIND_JOB_SERVICE` ثبت شده و مقدار صریح `exported` در decoded manifest ندارد؛ شاهد: `AndroidManifest.xml:168-170`. دربارهٔ مقدار نهایی مؤثر پس از نصب، بدون ابزار merge/PackageManager نباید نتیجهٔ قطعی بیشتری داد.
- **[INFERRED]** نام کلاس‌ها و actionها با کانال‌های push/notification و job scheduling سازگارند؛ این فقط استنباط نام‌محور است و ثابت نمی‌کند پیام push حتماً دریافت، پردازش یا به کاربر نمایش داده می‌شود.

### Providerها و initialization

- **[CONFIRMED]** `androidx.core.content.FileProvider` با `exported=false`، authority برابر `net.metaquotes.metatrader4` و `grantUriPermissions=true` ثبت شده است؛ مسیرهای آن در `source/resources/res/xml/public_files_path.xml` شامل cacheهای attachment/camera/log، `files/mt4/` و مسیرهای Download/MQL5 در external/external-files است؛ شاهد: `AndroidManifest.xml:171-179` و `public_files_path.xml:2-24`.
- **[INFERRED]** این پیکربندی برای اشتراک کنترل‌شدهٔ URI فایل‌ها با grant موقت طراحی شده است؛ از manifest به‌تنهایی نمی‌توان تعیین کرد کدام caller، چه فایل واقعی و با چه مدت دسترسی دریافت می‌کند.
- **[CONFIRMED]** `androidx.startup.InitializationProvider` با authority `net.metaquotes.metatrader4.androidx-startup` و چند initializer برای Emoji، Lifecycle، OkHttp و ProfileInstaller ثبت شده است؛ شاهد: `AndroidManifest.xml:180-196`.
- **[CONFIRMED]** Firebase/Huawei providerها و serviceهای پشتیبان نیز در manifest حضور دارند؛ نمونه‌ها: `FirebaseInitProvider` در خطوط `313-318`، `com.huawei.hms.support.api.push.PushProvider` در `409-414` و `AGConnectInitializeProvider` در `444-447`.

### componentهای exported با permission محدودکننده

- **[CONFIRMED]** `FirebaseInstanceIdReceiver`، `SystemJobService`، `DiagnosticsReceiver`، `ProfileInstallReceiver`، receiverهای Huawei push، `HmsMsgService` و `com.huawei.hms.support.api.push.PushProvider` در manifest `exported=true` دارند؛ برخی با permissionهای Google/Android یا permission سفارشی محصول محدود شده‌اند؛ شاهد: `AndroidManifest.xml:197-215`، `264-298` و `378-414`.
- **[INFERRED]** exported بودن این componentها به‌تنهایی به معنی در دسترس بودن بدون کنترل نیست، چون بعضی با permission محدود شده‌اند؛ ارزیابی دقیق نیازمند بررسی permission enforcement در نصب واقعی و رفتار framework است.

## 5) شواهد کدی و native مرتبط

- **[CONFIRMED]** Java-like decompilation کلاس `MT4Application` در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/MT4Application.java`، خطوط `51-52`، کلاس application را نشان می‌دهد؛ `onCreate()` در خطوط `108-209` وجود دارد و `System.loadLibrary("mt4")` در خطوط `112-118` دیده می‌شود.
- **[CONFIRMED]** همان فایل یک متد native با امضای `private final native boolean initialize(Context context)` در خط `90` دارد و `initialize(this)` را در خطوط `161-168` فراخوانی می‌کند. این فقط وجود linkage و call site در decompilation است؛ نتیجهٔ native یا موفقیت runtime تأیید نشده است.
- **[CONFIRMED]** کلاس `MainActivity` در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java`، خطوط `1` و `153`، با package و class manifest هم‌خوان است.
- **[CONFIRMED]** archive شامل `classes.dex` و native libraryهای `libmt4.so` و `libchannels.so` برای ABIهای `arm64-v8a` و `armeabi-v7a` است؛ بازتولید: `unzip -l /home/ubuntu/Downloads/metatrader4.apk`.
- **[UNKNOWN]** گزارش decompiler (`COMPLETENESS_REPORT.md`) می‌گوید JADX هفت processing error داشته و source دقیق/قابل build تولید نشده است؛ بنابراین نبودن یک کلاس یا متد در Java-like output، اثبات نبودن آن در DEX/native نیست.

## 6) implications برای وب

- **[CONFIRMED]** manifest یک deep-link با scheme غیرHTTP `metatrader4` و host wildcard برای MainActivity دارد؛ شاهد: `AndroidManifest.xml:121-128`.
- **[INFERRED]** وب‌سایت یا web app می‌تواند از نظر طراحی محصول، لینک/CTA برای بازکردن این scheme را در نظر بگیرد؛ اما نصب بودن APK، پشتیبانی browser/OS، نتیجهٔ بازشدن و fallback وب در این تحلیل آزموده نشده‌اند.
- **[CONFIRMED]** MainActivity ورودی‌های share از نوع image/text/video را در manifest می‌پذیرد؛ شاهد: `AndroidManifest.xml:129-143`.
- **[INFERRED]** اگر وب به اشتراک‌گذاری سیستم‌عامل متکی باشد، MIMEهای بالا می‌توانند در ماتریس سازگاری وب/Android ثبت شوند؛ این به معنی پردازش امن یا پشتیبانی همهٔ payloadها نیست.
- **[CONFIRMED]** FileProvider مسیرهای attachment، camera، log و MQL5 را در resource XML اظهار می‌کند؛ شاهد: `/home/ubuntu/mt4_decompiled/source/resources/res/xml/public_files_path.xml:2-24`.
- **[UNKNOWN]** هیچ endpoint، URL، قرارداد API، scheme HTTPS، redirect، server behavior یا policy احراز هویت از این حوزه نتیجه‌گیری نشده است.

## 7) محدودیت‌ها

1. اجرای runtime انجام نشده است؛ هیچ نتیجه‌ای دربارهٔ lifecycle واقعی، permission grant، push delivery، deep-link handling، file URI grant یا native initialization قطعی نیست.
2. decoded manifest و decompilation ممکن است نسبت به binary اصلی تفاوت قالب/نام داشته باشند؛ hash دو manifest موجود نیز متفاوت است، بنابراین هر دو مسیر باید به‌عنوان artifactهای جداگانه نگهداری شوند.
3. JADX طبق `COMPLETENESS_REPORT.md:19-21` هفت processing error گزارش کرده است و native libraryها stripped/optimized هستند؛ source اصلی، نام‌ها و منطق دقیق قابل بازیابی کامل نیست.
4. نبود `aapt`/`aapt2`/`apktool`/`jadx` command در PATH و نبود `apksigner` در این محیط، بازتولید مستقل dump نهایی binary manifest و verification امضا را محدود کرد؛ شواهد decoded موجود استفاده شد.
5. بررسی این گزارش محدود به package/manifest/components/permissions است؛ ادعای endpoint، رفتار server، منطق معاملاتی یا تصمیم امنیتی نهایی خارج از دامنه است.

## 8) فهرست موارد نامشخص

- **[UNKNOWN]** وضعیت واقعی امضای APK، certificate chain و اصالت build.
- **[UNKNOWN]** permissionهای واقعاً grant‌شده در یک دستگاه مشخص و رفتار runtime در Android نسخه‌های مختلف.
- **[UNKNOWN]** مقدار نهایی exported برای componentهایی که attribute صریح ندارند، از جمله `PushJobService`، در ترکیب با target/OS و manifest merger.
- **[UNKNOWN]** منطق اعتبارسنجی و routing دادهٔ deep-link `metatrader4://...` در متدهای runtime.
- **[UNKNOWN]** رفتار واقعی FCM/HMS، محتوای notification و تعامل پس‌زمینه.
- **[UNKNOWN]** callerها و مدت grant URI مربوط به FileProvider و اینکه آیا مسیرهای اظهارشده در همهٔ buildها واقعاً قابل استفاده‌اند.
- **[UNKNOWN]** نتیجهٔ native `MT4Application.initialize(Context)` و اثر واقعی `libmt4.so`/`libchannels.so`.
- **[UNKNOWN]** هر endpoint یا رفتار server؛ از این گزارش عمداً استخراج یا حدس زده نشده است.

## 9) جمع‌بندی اطمینان

شمارش بندهای دارای برچسب صریح در این گزارش (هر occurrence از برچسب شمرده شده است؛ بنابراین تکرار شواهد نیز در شمارش می‌آید):

- **CONFIRMED:** حدود 27 بند
- **INFERRED:** حدود 7 بند
- **UNKNOWN:** حدود 12 بند

این شمارش تقریبی است و جایگزین متن شواهد و محدودیت‌ها نیست.
