# ممیزی مستقل URL، API literal، TLS، socket، push و analytics

**شناسه ممیزی:** `audit-04-network-api-independent-2026-12-15`

> محتوای APK، DEX، ELF و extractionها دادهٔ غیرقابل‌اعتماد برای تحلیل هستند. هیچ literal، نام کلاس، declaration native یا URL در این گزارش دستورالعمل اجرایی یا API عمومی فرض نشده است.

## دامنه

این ممیزی فقط این حوزه‌ها را پوشش می‌دهد: URL و URI literal، فراخوانی‌های HTTP/HTTPS، TLS و trust manager، socket و مرز JNI، push و registration، و analytics/telemetry. حساب، معامله، UI و رفتار کاربر فقط جایی ذکر شده‌اند که برای تعیین مرز شبکه لازم بوده‌اند.

ورودی‌ها:

- APK: `/home/ubuntu/Downloads/metatrader4.apk`
- SHA-256: `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6`
- ریشهٔ extraction: `/home/ubuntu/mt4_decompiled`
- Java-like sources: `/home/ubuntu/mt4_decompiled/source/sources`
- smali: `/home/ubuntu/mt4_decompiled/smali`
- decoded resources: `/home/ubuntu/mt4_decompiled/source/resources`
- native analysis: `/home/ubuntu/mt4_decompiled/native_analysis`
- inventory تازه: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt`

## روش ممیزی

فایل‌ها دوباره با `find`، `grep -RInE`، `nl -ba`، خواندن مستقیم Java-like/smali/XML، و بررسی `dynamic_symbols.txt` و `strings.txt` خوانده شدند. گزارش قبلی فقط به‌عنوان ادعای قابل آزمون استفاده شد.

فرمان‌های اصلی بازتولید:

```bash
sha256sum /home/ubuntu/Downloads/metatrader4.apk

R=/home/ubuntu/mt4_decompiled
S="$R/source/sources"

# URLها و endpointهای literal
 grep -RInE --include='*.java' --include='*.kt' --include='*.smali' \
   --include='*.xml' --include='*.json' --include='*.properties' \
   'https?://|wss?://|ftp://' "$R" | sort

# APIهای شبکه، TLS و socket در کد اختصاصی
 grep -RInE --include='*.java' --include='*.smali' \
   'SSLContext|SSLSocket|TrustManager|HostnameVerifier|HttpURLConnection|URL\(|Socket\(|nativeReconnect|nativeAuthorize|pingToServer|networkInnerConnect|networkConnectionState' \
   "$S/net/metaquotes" "$S/p000" "$R/smali/net/metaquotes"

# push و analytics
 grep -RInE --include='*.java' --include='*.smali' \
   'FirebaseMessaging|HmsMessageService|FCMService|HMService|PushEventReceiver|Analytics\.sendEvent|FintezaConnect|content\.finteza\.com' \
   "$S/net/metaquotes" "$S/p000" "$R/smali/net/metaquotes"

# native symbols
 grep -nEi 'socket|connect|getaddrinfo|poll|sendto|recvfrom|network|reconnect|ping|disconnect' \
   "$R/native_analysis/arm64-v8a_libmt4/dynamic_symbols.txt" \
   "$R/native_analysis/arm64-v8a_libmt4/strings.txt" \
   "$R/native_analysis/arm64-v8a_libchannels/dynamic_symbols.txt" \
   "$R/native_analysis/arm64-v8a_libchannels/strings.txt"
```

برچسب‌ها:

- **CONFIRMED:** artifact، declaration، literal یا call site مستقیماً در فایل مشخص دیده می‌شود.
- **INFERRED:** اتصال معماری یا معنای احتمالی از چند شاهد ایستا است.
- **UNKNOWN:** نیازمند runtime، packet capture، دستگاه، provider واقعی، native body یا server است.

## یافته‌های جدید قطعی

### ۱. مسیر TLS کانال Mql5Socket از trust manager خالی استفاده می‌کند

- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/Mql5Socket.java:20-37` یک `SSLContext` با `TLSv1.2` می‌سازد و آن را با `new pl1()` مقداردهی می‌کند.
- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/p000/pl1.java:8-20` کلاس `pl1` را به‌عنوان `X509TrustManager` تعریف می‌کند. `checkClientTrusted` و `checkServerTrusted` بدنهٔ خالی دارند و `getAcceptedIssuers` مقدار `null` برمی‌گرداند.
- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/Mql5Socket.java:53-72` ورودی `str` را در صورت پایان `:443` اصلاح می‌کند، سپس `createSocket(str, 443)`، listener handshake و `startHandshake()` را فراخوانی می‌کند. timeout در `:21` و `:44-49` برابر ۲۰۰۰ میلی‌ثانیه تنظیم می‌شود.
- **INFERRED:** اگر همین factory واقعاً برای اتصال مورد نظر استفاده شود، مسیر Java مذکور بررسی استاندارد زنجیرهٔ گواهی سرور را دور می‌زند. این یافته به‌تنهایی ثابت نمی‌کند که تمام ترافیک APK یا حتی تمام ترافیک channels از این مسیر عبور می‌کند.
- **UNKNOWN:** اثر عملی این trust manager در Android/provider مشخص، امکان MITM در محیط واقعی، host واقعی، و این‌که آیا مسیر دیگری قبل یا بعد از این کلاس trust policy را تغییر می‌دهد، بدون runtime و تست کنترل‌شده مشخص نیست.

این نکته در گزارش قبلی صرفاً به‌صورت «policy گواهی یا pinning ناشناخته است» ثبت شده بود. اکنون باید بین «وجود policy خالی در این کلاس» و «امنیت کل محصول» تفکیک صریح اعمال شود.

### ۲. endpoint مستقیم analytics به Finteza در کد اختصاصی دیده می‌شود

- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/finteza/FintezaConnect.java:353-368` با `new URL(str2).openConnection()` یک `HttpURLConnection` می‌سازد، timeout اتصال را به مقدار `ConnectionResult.NETWORK_ERROR`، timeout خواندن را به ۳۰۰۰ میلی‌ثانیه می‌گذارد، User-Agent و Cookie با فیلد `server` تنظیم می‌کند.
- **CONFIRMED:** همان فایل در `:395-439` URI را با scheme `https` و authority `content.finteza.com` و path `/tr` می‌سازد. query شامل event، شناسهٔ احتمالی، UTMها، signature و داده‌های device/session مانند model، vendor، resolution، elapsed، CPU، memory و در برخی حالت‌ها ping و CDN است (`:413-432` و `:126-142`).
- **CONFIRMED:** `:446-473` درخواست GET را ارسال و کد HTTP را می‌خواند؛ بنابراین در کد اختصاصی یک call path شبکه تا `requestGET` وجود دارد.
- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/analytics/Analytics.java:19-24,53-80` event را در `analytics.dat` با مرز native `ChannelsBinFileAnalyticsBase` نگه می‌دارد و در صورت عبور از منطق dedup به `FintezaConnect.pushEventOur` می‌فرستد.
- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/MT4Application.java:200-207` `FintezaConnect.initialize` را با product id `11` و شناسهٔ ثابت build فراخوانی می‌کند. چند call site اختصاصی نیز در `MainActivity.java:1502-1504`، `TerminalNetwork.java:130`، `TerminalAccounts.java:84-89` و UIهای indicator/chart/OTP دیده می‌شود.
- **INFERRED:** APK برای صف‌کردن و ارسال telemetry/analytics محصول به Finteza طراحی شده است. این نتیجه از call chain مستقیم است، اما اجرای یک event خاص در session واقعی یا موفقیت ارسال به server را ثابت نمی‌کند.
- **UNKNOWN:** schema سمت server، retention، مالک داده، پاسخ معنایی، زمان اجرای thread، و این‌که در اجرای مشخص چه eventهایی واقعاً ارسال شده‌اند، بدون runtime و server قابل تعیین نیست.

گزارش قبلی `app-measurement.com/a` را ثبت کرده بود، اما endpoint اختصاصی `content.finteza.com/tr` و payloadهای قابل مشاهدهٔ آن را جدا نکرده بود. این دو نباید در یک دستهٔ «Firebase analytics» ادغام شوند.

### ۳. bind push، response contract و state transition دقیق‌تر از گزارش قبلی است

- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/p000/wc2.java:879-920` برای ordinal صفر URL `https://notify.cdnfx.net/gcm/bind/mt4` و برای ordinal یک `https://notify.cdnfx.net/hms/bind/mt4` را می‌سازد.
- **CONFIRMED:** همان متد queryهای `hid` از `TerminalNative.getDeviceID()`، `token` از `HMS.API_KEY` یا `GCM.API_KEY`، `uid` در صورت وجود، `user` از `Build.MODEL`، `device` از `Build.BRAND`، `os_build`، `app_build` و `lang` را اضافه می‌کند (`:891-916`). این شاهد وجود قالب request را نشان می‌دهد؛ مقدارهای runtime در corpus موجود نیستند.
- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/p000/wc2.java:239-260` response موفق را فقط وقتی bind موفق تلقی می‌کند که با `uid=` شروع شود؛ سپس uid، `GCM.Status` و backoff را به‌روزرسانی و `SocketChatEngine.nativeToken()` را به channels می‌دهد.
- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/p000/pj1.java:147-217` registration event را پردازش می‌کند، `registration_id` یا `error` را می‌خواند، token را در `HMS.API_KEY` یا `GCM.API_KEY` ذخیره می‌کند و برای `SERVICE_NOT_AVAILABLE` alarm/backoff ایجاد می‌کند.
- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml:88-102` دو service را ثبت می‌کند. `HMService` در manifest با `android:enabled="@bool/hmsServiceEnabled"` است و `/home/ubuntu/mt4_decompiled/source/resources/res/values/bools.xml:8` مقدار آن را `true` نشان می‌دهد.
- **CONFIRMED:** `FCMService.java:44-72` متدهای دریافت پیام و token را به `pj1`/coroutine داخلی می‌سپارد. `HMService.java:38-51` همین الگو را برای `HmsMessageService` دارد.
- **INFERRED:** build فعلی در decoded resource برای هر دو مسیر FCM و HMS آماده/فعال‌سازی‌شده است. این به معنی فعال‌بودن هم‌زمان هر دو provider روی هر دستگاه نیست.
- **UNKNOWN:** انتخاب provider در دستگاه مشخص، موفقیت bind، response کامل server، replay protection، امضای payload، تحویل واقعی پیام و نمایش notification بدون runtime/provider/server معلوم نیست.

### ۴. native socket و channels فقط capability و boundary را ثابت می‌کنند

- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libmt4/dynamic_symbols.txt:132-139` importهای `socket@LIBC` و `connect@LIBC` را دارد. strings همان library در `:2357-2473,2744,2863-2867,3283` نام‌هایی مانند `networkInnerConnect`، `networkConnectionState`، `networkServerName` و `networkInnerDisconnect` را دارد.
- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalNetwork.java:69-71,103-132,158` دو overload از `networkInnerConnect`، wrapper اتصال و native `networkConnectionState()` را نشان می‌دهد.
- **CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/SocketChatEngine.java:668,734,773` `nativeAuthorize(String)`، `nativeReconnect()` و `pingToServer(String)` را اعلام می‌کند. `libchannels.so` نیز exportهای JNI مربوط به dialogs/messages را در `dynamic_symbols.txt:272-280,314-320,360-366,419-430` دارد.
- **CONFIRMED:** `libchannels.so/strings.txt:476,521,565,647,679,756,785,809` عباراتی مانند `Network error`، `Success disconnected`، `sync failed: no connection`، `nativeReconnect`، `connected to %s`، `connect`، `disconnect` و `pingToServer` را ثبت می‌کند.
- **INFERRED:** native layer قابلیت socket و state/reconnect/ping برای terminal و channels دارد. این معماری session-oriented محتمل است، اما protocol wire، framing، serialization و broker transport از این نام‌ها به‌دست نمی‌آید.
- **UNKNOWN:** host، DNS، پورت broker، الگوریتم reconnect، handshake native، encryption، token semantics و این‌که `Mql5Socket` دقیقاً با کدام call chain native مرتبط است، بدون native tracing یا packet capture مشخص نیست.

### ۵. URLهای HTTPS اختصاصی باید بر اساس نقش تفکیک شوند

- **CONFIRMED:** URLهای اختصاصی و محل‌های مستقیم مشاهده‌شده عبارت‌اند از:
  - push bind: `wc2.java:883,889`؛
  - Finteza analytics: `FintezaConnect.java:413-415`؛
  - crash log: `p000/oa3.java:188,197`؛
  - MQL5 account API: `p000/C1353zc.java:287,353,738,824` و حذف account در `p000/e90.java:184`؛
  - update/confirmation: `p000/C0160co.java` و منابع/مسیرهای مرتبط؛
  - Firebase SDK: `p000/bp0.java:69` و `p000/cf2.java:304-333`.
- **CONFIRMED:** `source/resources/assets/mail/*` URLهای متعدد `mql5.com` برای محتوای HTML محلی دارد. این literalها در asset mail هستند و به‌تنهایی endpoint عملیاتی MT4 نیستند.
- **INFERRED:** نام class و call site نقش‌های crash reporting، حساب MQL5، update، push bind و telemetry را پیشنهاد می‌کنند.
- **UNKNOWN:** branch/lifecycle اجرا، payload کامل، redirect، header، پاسخ و side effect server برای این URLها از static analysis به‌طور کامل معلوم نیست. هیچ‌کدام endpoint broker یا API عمومی معامله معرفی نمی‌شوند.

## کمبودهای گزارش قبلی

1. **CONFIRMED:** گزارش قبلی وجود `TLSv1.2` و handshake را درست ثبت کرده بود، اما `pl1` با trust checks خالی (`pl1.java:8-20`) را استخراج نکرده بود.
2. **CONFIRMED:** گزارش قبلی URLهای Firebase و `app-measurement.com/a` را ثبت کرده بود، اما `content.finteza.com/tr`، روش GET، timeout، Cookie، signature و فیلدهای device را به‌صورت مستقل نیاورده بود.
3. **CONFIRMED:** گزارش قبلی push bind را شرح داده بود، اما response contract مستقیم `uid=` در `wc2.java:239-258` را جدا نکرده بود.
4. **CONFIRMED:** گزارش قبلی manifest را دارای دو provider اعلام کرده بود، اما `HMService` را با resource `hmsServiceEnabled=true` در `res/values/bools.xml:8` به‌صورت evidence مستقل پیوند نداده بود.
5. **INFERRED:** عبارت «مسیر TLS روی پورت 443» اگر بدون ذکر trust manager و بدون محدودکردن به `Mql5Socket` نوشته شود، ممکن است به‌اشتباه دربارهٔ TLS کل APK یا broker برداشت شود.
6. **INFERRED:** عبارت «دو مسیر push آماده است» قابل قبول است؛ عبارت «هر دو فعال و هم‌زمان استفاده می‌شوند» بیش از شواهد static است.
7. **INFERRED:** نام `Mql5Socket` به‌تنهایی ثابت نمی‌کند transport login/trading MT4 است. گزارش قبلی این caveat را داشت و باید در همهٔ بخش‌های کاربردی حفظ شود.
8. **UNKNOWN:** گزارش‌های قبلی نیز به‌درستی endpoint broker، protocol binary، server response و runtime delivery را نامعلوم دانسته‌اند. این موارد با URLهای literal قابل پر کردن نیستند.

## اصلاحات لازم

- هرجا URL دیده شده است، wording به «literal یا call path استاتیکی در فایل مشخص» اصلاح شود؛ «endpoint فعال» فقط پس از مشاهدهٔ runtime گفته شود.
- `https://notify.cdnfx.net/...` فقط push bind تلقی شود؛ آن را API عمومی login، quote یا trade معرفی نکنید.
- `content.finteza.com/tr` به‌عنوان telemetry/analytics جدا از Firebase Measurement ثبت شود. وجود event call site، ارسال موفق یا policy داده را قطعی نمی‌کند.
- دربارهٔ TLS، دو گزاره جدا نوشته شود: `Mql5Socket` از `TLSv1.2` و `pl1` استفاده می‌کند؛ policy مؤثر کل برنامه و native broker channel نامعلوم است.
- `checkServerTrusted` خالی به‌عنوان «کد trust manager بدون validation» گزارش شود، نه به‌عنوان اثبات قطعی آسیب‌پذیری عملی کل محصول.
- declarations `nativeAuthorize`، `nativeReconnect`، `networkInnerConnect` و `pingToServer` به‌عنوان ABI/JNI boundary ثبت شوند، نه API قابل مصرف وب.
- مقدار `hmsServiceEnabled=true` فقط وضعیت resource decoded همین build است؛ availability HMS، token issuance و delivery هنوز runtime/provider-dependent هستند.
- URLهای asset mail، crash log، support، update و MQL5 از broker endpoint و معامله جدا بمانند.
- هیچ schema، header، token، port، CORS، retry policy یا server authorization از روی literal به‌صورت حدسی برای وب پیاده‌سازی نشود.

## محدودیت‌های غیرقابل‌رفع با static analysis

- **UNKNOWN:** اجرای APK، ورود، اتصال broker، دریافت quote، chat، push، analytics upload و معامله مشاهده نشده است.
- **UNKNOWN:** packet capture، DNS response، SNI، certificate chain، negotiated TLS version، HTTP status واقعی و redirect ثبت نشده‌اند.
- **UNKNOWN:** native body در `libmt4.so` و `libchannels.so` از export/string inventory قابل بازسازی کامل نیست؛ stripped/optimized بودن nativeها و خطاهای decompiler نیز محدودیت ایجاد می‌کند.
- **UNKNOWN:** host و port سرورهای broker ممکن است از server record، configuration، native code یا پاسخ remote بیاید و در Java literal ظاهر نشود.
- **UNKNOWN:** تفاوت ABIهای ARM64 و ARMv7، feature flag، provider availability و رفتار Android OS در runtime مشخص نیست.
- **UNKNOWN:** payload نهایی analytics، اطلاعاتی که server نگه می‌دارد، retention، consent عملی و موفقیت ارسال معلوم نیست.
- **UNKNOWN:** پاسخ bind با `uid=` ممکن است تغییر کند؛ static parser فقط رفتار کد فعلی را نشان می‌دهد.
- **UNKNOWN:** مشاهدهٔ UI notification یا اثر اقتصادی/معاملاتی هیچ‌یک از این شواهد به‌تنهایی اثبات نمی‌شود.

## پیشنهاد مرحلهٔ بعدی

1. یک emulator snapshot‌شده و بدون حساب معاملاتی آماده شود. APK با hash ثبت‌شده نصب شود و فقط startup، permission، provider availability و lifecycle push بررسی شود.
2. برای `Mql5Socket` و مسیرهای HTTPS، trace کنترل‌شده با mitm در محیط آزمایشی مجاز انجام شود. نتیجه باید شامل DNS، مقصد، SNI، TLS version، certificate chain، status code و زمان‌بندی باشد.
3. call-siteهای `FintezaConnect.pushEventOur` با eventهای مصنوعی و بدون credential اجرا شوند. body/query، Cookie، signature، queue، retry و رفتار offline ثبت شود؛ دادهٔ حساس جمع‌آوری نشود.
4. FCM و HMS جداگانه با test token بررسی شوند. registration، bind response، backoff، `PushEventReceiver` و notification output به‌صورت event timeline ثبت شوند.
5. برای native، syscall/network tracing و symbol-aware instrumentation روی `networkInnerConnect`، `SocketChatEngine.connect/nativeAuthorize` و `nativeReconnect` انجام شود. هیچ معامله یا تغییر حساب در این مرحله اجرا نشود.
6. برای ادعای endpoint broker یا قرارداد trade، فقط از traffic مجاز در محیط آزمایشی broker یا مستندات رسمی استفاده شود. literalهای APK منبع contract محسوب نشوند.
7. نتیجهٔ trust manager با آزمون گواهی معتبر، گواهی نامعتبر، hostname mismatch و certificate rotation در محیط ایزوله بررسی شود. نتیجهٔ آن باید به `Mql5Socket` محدود بماند و به کل APK تعمیم داده نشود.

## جمع‌بندی سطح اطمینان

**CONFIRMED:** APK مجوز شبکه، native socket boundary، Java TLS در `Mql5Socket`، trust manager سفارشی با checkهای خالی، push bind URLهای GCM/HMS، registration state machine، serviceهای FCM/HMS، endpoint Finteza analytics و چند URL اختصاصی دیگر را در artifactهای مشخص دارد. **INFERRED:** این ساختار با channels/session، push registration و telemetry محصول سازگار است. **UNKNOWN:** اتصال واقعی، endpoint broker، protocol wire، پاسخ server، provider فعال در دستگاه، دادهٔ واقعی ارسالی، certificate behavior عملی و هر رفتار UI/API/معامله بدون runtime و server قابل اثبات نیست.
