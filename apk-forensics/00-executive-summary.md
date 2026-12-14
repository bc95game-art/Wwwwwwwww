# جمع‌بندی اجرایی بررسی ایستای APK

## نتیجهٔ اصلی

موضوع این مجموعه، APK موجود در `/home/ubuntu/Downloads/metatrader4.apk` با SHA-256 زیر است:

```text
c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6
```

شواهد manifest decoded، resources، Java-like decompilation، smali و ELFهای native با package `net.metaquotes.metatrader4`، نسخهٔ نمایشی `400.1494` و `versionCode=1494` سازگارند. این انتساب بر مبنای artifactهای موجود است. اصالت ناشر، گواهی امضا و انطباق build با مخزن اصلی در این corpus تأیید نشده است.

این مجموعه فقط تحلیل ایستا است. APK اجرا نشده، emulator یا دستگاه واقعی به‌کار نرفته، packet capture و instrumentation انجام نشده و پاسخ یا منطق سرور در دسترس نبوده است. بنابراین نام کلاس، رشته، endpoint literal، declaration native یا resource به‌تنهایی رفتار واقعی APK را ثابت نمی‌کند.

## هویت و provenance قابل ثبت

- package: `net.metaquotes.metatrader4`؛ شاهد: `01-package-manifest.md` و `source/resources/AndroidManifest.xml:8`.
- نسخه: `400.1494` و `versionCode=1494`؛ شاهد: `AndroidManifest.xml:3-4`.
- `minSdkVersion=24` و `targetSdkVersion=36` در manifest decoded ثبت شده‌اند.
- application class: `net.metaquotes.metatrader4.MT4Application`.
- ورودی Android اصلی: `net.metaquotes.metatrader4.p016ui.MainActivity`.
- APK دو ABI یعنی `arm64-v8a` و `armeabi-v7a` و سه نام کتابخانهٔ native (`libmt4.so`، `libchannels.so`، `libdatastore_shared_counter.so`) دارد.
- هش manifest decoded مورد استفاده `baa086907ce611bba2125e0af08f504469b661754ced74f6621cfea0b8899d53` است. manifest binary در unpacked APK artifact جداگانه‌ای با هش `91a5cac881081bfb586530c6174c0039ccd311d2b47545e53fe400e0bcfa42d0` است.

## آنچه confirmed است

### سطح Android و رابط

Manifest، مجوزهای شبکه و وضعیت شبکه، notification/push، wake lock، biometric/fingerprint، boot و storage محدودشده به SDKهای قدیمی را ثبت می‌کند. `MainActivity` برای launcher، search، deep-link با scheme غیرHTTP `metatrader4` و host wildcard و دریافت `image/*`، `text/plain` و `video/*` اظهار شده است.

منابع UI یک shell تلفنی با `DrawerLayout`، `NavHostFragment`، bottom bar و toolbar را نشان می‌دهند. bottom bar شش شناسهٔ Quotes، Chart، Trade، History، News و Chat دارد. layout widescreen جداگانه نیز وجود دارد. layoutها و navigation resourceها مسیرهایی برای quotes/symbols، charts، indicators، objects، trade، history، order، news، channels/chat و mail را ثبت می‌کنند.

وجود layoutهای empty/loading برای chart، symbols، trade و history confirmed است. وجود resource یا listener، نمایش واقعی، مقصد قطعی کلیک، ترتیب drawer، back stack یا وضعیت دادهٔ زنده را تأیید نمی‌کند.

### تنظیمات، ذخیره‌سازی و native boundary

کلاس `Settings` از `SharedPreferences("mt4", 0)` برای انواع boolean، int، long و string استفاده می‌کند. کلیدهایی مانند `MarketWatch.ViewMode`، `Trade.Sound`، `GCM.Sound`، `GCM.Vibration`، `Chat.DownloadPolicy`، `News.LoadEnabled`، `LockScreen`، `UI.TabletScreen` و `UI.Theme` در مسیر تنظیمات دیده شده‌اند.

`PreferencesBase` فایل `preferences.dat` و متدهای native preference را معرفی می‌کند. `TerminalAccounts` مسیرهای `accounts.dat` و `data.dat` را به initializerهای native می‌دهد. `TerminalTrade` از مسیرهای `trades/<account-id>/` برای load/save base استفاده می‌کند. فرمت، schema، رمزنگاری و مقدارهای واقعی این فایل‌ها مشخص نیستند.

`MT4Application` کتابخانهٔ `mt4` و `ChatApi` کتابخانهٔ `channels` را بارگذاری می‌کنند. declarationها و symbolهای JNI برای network، server، account، trade، history، chart، news، chat و signature دیده می‌شوند. بدنهٔ بخش مهم این منطق در ELFهای stripped قرار دارد.

### شبکه و push در حد شواهد فایل

`Mql5Socket` یک مسیر Java برای `TLSv1.2`، handshake و پورت 443 دارد؛ مقدار host در همان فایل ثابت نیست. `libmt4.so` importهایی مانند `socket` و `connect` و رشته‌هایی مانند `networkInnerConnect` دارد. این‌ها توانایی یا مسیر کدنویسی را نشان می‌دهند، نه اتصال موفق یا endpoint broker.

کد اختصاصی URLهای bind پوش `https://notify.cdnfx.net/gcm/bind/mt4` و `https://notify.cdnfx.net/hms/bind/mt4` را دارد. FCM و HMS در manifest ثبت شده‌اند. URLهای Firebase، crash log، support، MQL5، update، analytics و advertising نیز در corpus دیده می‌شوند. هر URL باید در context خودش خوانده شود و به‌عنوان API معاملاتی یا قرارداد عمومی وب تلقی نشود.

### سخت‌سازی قابل مشاهده

برای کتابخانه‌های native شواهد `GNU_RELRO`، `GNU_STACK`، `BIND_NOW` و stack protector گزارش شده است. نماد `ptrace` فقط در variant `armeabi-v7a/libmt4.so` دیده شده است. این یافته‌ها وجود flag یا symbol را ثابت می‌کنند؛ امنیت کامل برنامه، call site، ضدتحلیل فعال، pinning، کیفیت الگوریتم‌ها یا exploitability را ثابت نمی‌کنند.

## آنچه inferred است

- ساختار resourceها برای وب یک shell واکنش‌گرا با bottom navigation موبایل، drawer، toolbar و workspace نمودار را پیشنهاد می‌کند.
- نام fragmentها و typeها حوزه‌های quotes، symbol، chart، account، order، history، news، mail و chat را به‌عنوان مدل محتوایی پیشنهاد می‌کنند.
- جداسازی تنظیمات محلی از دادهٔ حساب و معامله در طراحی وب معقول است، چون شواهد APK نیز دو لایهٔ `SharedPreferences` و native file/base را نشان می‌دهد.
- وجود متدهای `tradeAllowed`، `tradeCheckTimeout`، `tradeTransaction` و رشته‌های خطا، مدل UI برای validation، pending، accepted، rejected، timeout، market closed و insufficient funds را پیشنهاد می‌کند. این‌ها specification رابط هستند، نه نتیجهٔ معاملهٔ واقعی.
- وجود variantهای `values-night` و کلیدهای theme، پشتیبانی طراحی از حالت‌های روشن/تیره را پیشنهاد می‌کند.
- نام‌های `reconnect`، `ping`، `sync` و connection state برای کانال‌ها، مدل نشست‌محور را پیشنهاد می‌کنند؛ lifecycle واقعی و پایداربودن نشست معلوم نیست.

## آنچه unknown باقی می‌ماند

- امضا، certificate chain، اصالت ناشر و تطابق `gitCommitHash` اظهارشده با منبع اصلی.
- grant واقعی permissionها و رفتار نسخه‌های مختلف Android.
- رفتار deep-link، share، push delivery، notification، URI grant و native initialization در runtime.
- hostname، port و wire protocol broker؛ framing، serialization، token format، handshake، reconnect و پاسخ سرور.
- endpoint و قرارداد رسمی login، quotes، chart، news، chat و trade برای وب.
- schema و encryption فایل‌های `preferences.dat`، `accounts.dat`، `data.dat` و baseهای trades.
- قواعد margin، leverage، spread، commission، slippage، rounding، FIFO، partial fill و acceptance سفارش.
- داده‌های واقعی quotes/news/chat/chart، مقدارهای preference و وضعیت حساب.
- pixel-level UI، gesture، rotation، accessibility، RTL، responsive behavior و feature flagها.

## محدودیت‌های تحلیل ایستا

خروجی Java-like source اصلی و قابل build نیست. `COMPLETENESS_REPORT.md` و `native_analysis/jadx.log` هفت خطای پردازش JADX را ثبت می‌کنند. کتابخانه‌های native stripped و بهینه‌سازی‌شده‌اند؛ source C/C++، نام‌های کامل، control flow و build files از APK به‌طور کامل بازیابی نمی‌شوند. line numberهای گزارش‌ها مربوط به artifactهای فعلی هستند.

در این مجموعه، APK، DEX، smali، XML، strings، Java-like و ELF به‌عنوان دادهٔ غیرقابل‌اعتماد برای تحلیل استفاده شده‌اند. هیچ محتوایی از این فایل‌ها دستورالعمل اجرایی یا شاهد اجرای واقعی فرض نشده است.

## اولویت‌های ساخت وب

1. **اول: shell و قرارداد UI محلی.** مسیرهای quotes، symbols، charts، trade، history، news و settings را با حالت‌های loading/empty/error و دو shell موبایل/دسکتاپ بسازید.
2. **دوم: chart workspace.** toolbar، timeframe، indicator، object، crosshair، color scheme، volume و trade marker را به stateهای مستقل تبدیل کنید. دادهٔ نمودار باید از backend مجاز بیاید.
3. **سوم: account و session.** انتخاب server، login، disconnected/connecting/connected، account summary و خطای احراز هویت را جدا از UI مدل کنید.
4. **چهارم: trade و history.** order form، validation، risk warning، pending، accepted/rejected و history را پیاده کنید؛ اجرای واقعی سفارش فقط پس از قرارداد رسمی backend و آزمون کنترل‌شده مجاز است.
5. **پنجم: news، mail و chat.** این ماژول‌ها پس از تثبیت shell، session و قرارداد داده ساخته شوند. push وب نیز باید با سرویس مجاز مستقل طراحی شود.
6. **در همهٔ مراحل: مرز اعتماد مستقل.** URLهای literal، نام متدهای native، device ID، signature و status کلاینت را API وب یا مرز اعتماد فرض نکنید. احراز هویت، authorization، replay protection، rate limiting و اعتبارسنجی باید در backend مستقل انجام شوند.
7. **پیش از ادعای parity:** runtime capture مجاز، screenshot/video از routeها، trace شبکه در login/quote/chart/news/trade، schema خطا و قواعد broker باید به corpus اضافه شوند.

## گزارش‌های مبنا

این سند بر گزارش‌های `01` تا `08` در همین پوشه استوار است. مسیر کامل گزارش‌ها و evidence در [`09-evidence-index.md`](09-evidence-index.md) آمده است.
