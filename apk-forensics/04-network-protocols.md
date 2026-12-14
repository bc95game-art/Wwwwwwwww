# بررسی شبکه، پروتکل، نشست و پوش در MetaTrader 4

## نتیجه اصلی

**CONFIRMED:** این APK مجوز دسترسی اینترنت و وضعیت شبکه دارد، برای کانال اصلی MT4 از کد native دارای نمادهای `socket` و `connect` استفاده می‌کند، و در لایه Java یک مسیر TLS روی پورت 443 برای `Mql5Socket` دارد. همان APK دو مسیر push اندرویدی را در manifest ثبت کرده است: Firebase Cloud Messaging و Huawei Mobile Services. **UNKNOWN:** بدون اجرای APK، packet capture، لاگ runtime یا بررسی سمت سرور، endpoint واقعی broker، پروتکل wire اختصاصی MT4، handshake کامل، منطق reconnect در محیط واقعی، و این‌که کدام مسیر push در یک دستگاه مشخص فعال می‌شود قابل تعیین نیست.

## دامنه و روش

**CONFIRMED:** ورودی تحلیل `/home/ubuntu/Downloads/metatrader4.apk` با SHA-256 زیر بررسی شد:

```text
c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6  /home/ubuntu/Downloads/metatrader4.apk
```

**CONFIRMED:** بررسی ایستا روی این شاخه‌ها انجام شد: `/home/ubuntu/mt4_decompiled/source/resources`، `/home/ubuntu/mt4_decompiled/source/sources`، `/home/ubuntu/mt4_decompiled/smali`، `/home/ubuntu/mt4_decompiled/apk_unpacked` و `/home/ubuntu/mt4_decompiled/native_analysis`. روش شامل خواندن manifest decoded، جست‌وجوی رشته‌ها و URLها، بررسی Java-like و smali، و بررسی `readelf`، `dynamic_symbols` و `strings` برای ELFهای native بود.

**CONFIRMED:** hash کتابخانه‌های اصلی native به‌صورت زیر ثبت شد:

| ABI | فایل | SHA-256 |
|---|---|---|
| arm64-v8a | `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/arm64-v8a/libmt4.so` | `dec1eb8d8dc2b97d1860aa40e653ca2828438ac92a069c10fb4849ad305da772` |
| arm64-v8a | `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/arm64-v8a/libchannels.so` | `655837e1feb4903918fd115edd9859fe80b6a9dbdb745bfeda844fcdf96cdfcd` |
| armeabi-v7a | `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/armeabi-v7a/libmt4.so` | `1a2613e5fb613286082f81152e8dcbfcfe54289111625d1a7feda0460c1fbd0e` |
| armeabi-v7a | `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/armeabi-v7a/libchannels.so` | `5fa5fe796dc7fd10af881c051d6184fb5f1b46cff021680f260d9386f5e1607c` |

**CONFIRMED:** اجرای runtime انجام نشد. هیچ ادعایی درباره اتصال موفق، DNS پاسخ‌داده‌شده، ترافیک واقعی، پاسخ سرور، اعتبارسنجی گواهی در محیط عملیاتی یا رفتار پس از دریافت push از اجرای برنامه استخراج نشده است.

## مجوزها و اجزای شبکه در manifest

**CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml` در خطوط 13 تا 16 مجوزهای `android.permission.INTERNET` و `android.permission.ACCESS_NETWORK_STATE` را ثبت می‌کند. همان بخش مجوزهای `WAKE_LOCK` و `POST_NOTIFICATIONS` را نیز دارد.

**CONFIRMED:** manifest در خطوط 74 تا 85 سرویس اختصاصی `net.metaquotes.metatrader4.notification.FCMService` را با action `com.google.firebase.MESSAGING_EVENT` و سرویس `net.metaquotes.metatrader4.notification.HMService` را با action `com.huawei.push.action.MESSAGING_EVENT` ثبت می‌کند. هر دو `exported=false` هستند.

**CONFIRMED:** manifest در خطوط 122 تا 133 گیرنده `net.metaquotes.channels.PushEventReceiver` را با actionهای داخلی `ACTION_FIREBASE_ID`، `ACTION_FIREBASE_EVENT`، `CHAT_REPLY`، `REGISTRATION`، `BIND` و `SYNCHRONIZE` ثبت می‌کند. manifest همچنین `net.metaquotes.channels.PushJobService` را با `BIND_JOB_SERVICE` اعلام می‌کند.

**CONFIRMED:** manifest در خطوط 138 تا 159 اجزای Firebase شامل `FirebaseInstanceIdReceiver`، `FirebaseMessagingService` و `ComponentDiscoveryService` را دارد. در همان manifest، query برای `com.huawei.android.pushagent` و actionهای HMS دیده می‌شود.

**INFERRED:** وجود این اجزا نشان می‌دهد build برای دو provider پوش Android آماده شده است. از manifest به‌تنهایی نمی‌توان نتیجه گرفت که هر دو provider هم‌زمان یا در همه دستگاه‌ها فعال هستند.

## کانال اصلی MT4 و transport

**CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/Mql5Socket.java:20-37` کلاس `Mql5Socket` را نشان می‌دهد. کلاس یک `SSLSocketFactory` می‌سازد و `SSLContext.getInstance("TLSv1.2")` را درخواست می‌کند.

**CONFIRMED:** در همان فایل، متد `Mql5Socket.connect(String)` در خطوط 53 تا 72 اگر ورودی به `:443` ختم شود آن suffix را حذف می‌کند، سپس `createSocket(str, 443)` را فراخوانی می‌کند، handshake را با `startHandshake()` آغاز می‌کند و socket را برمی‌گرداند. این شاهد فقط وجود مسیر Java TLS روی پورت 443 را ثابت می‌کند؛ مقدار `str` در این فایل endpoint ثابت نیست.

**CONFIRMED:** `Mql5Socket` در خطوط 21 تا 25 timeout پیش‌فرض socket را `2000` میلی‌ثانیه می‌گذارد و در خطوط 103 تا 130 عملیات دریافت و ارسال روی stream را انجام می‌دهد.

**INFERRED:** نام `Mql5Socket` و package `net.metaquotes.channels` این مسیر را به قابلیت کانال/پیام‌رسانی MQL5 نسبت می‌دهد. این نام‌گذاری به‌تنهایی ثابت نمی‌کند که همان transport برای login/trading اصلی MT4 استفاده می‌شود.

**CONFIRMED:** native analysis برای `libmt4.so` وجود نمادهای unresolved `socket@LIBC` و `connect@LIBC` را ثبت کرده است. شواهد در `/home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libmt4/dynamic_symbols.txt:136-139` و `/home/ubuntu/mt4_decompiled/native_analysis/armeabi-v7a_libmt4/dynamic_symbols.txt:137-140` قرار دارد.

**CONFIRMED:** در native strings کتابخانه `libmt4.so` نام‌های `networkGetConnectionType`، `networkServerName`، `networkInnerConnect`، `networkInnerDisconnect`، `networkConnectionState`، `networkServerHash` و `getServerHash` دیده می‌شود. شواهد در `/home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libmt4/strings.txt:2357-2473,2744,2863-2867,3283` و همتای armeabi-v7a آن قرار دارد.

**CONFIRMED:** `TerminalNetwork.java:158` متد native `networkConnectionState()` را اعلام می‌کند. `TerminalServers` نیز در native symbols توابع `Java_net_metaquotes_metatrader4_terminal_TerminalServers_addServer` و `..._updateServer` را دارد.

**INFERRED:** معماری استاتیک نشان می‌دهد بخشی از مدیریت اتصال MT4، انتخاب/ذخیره server record و state در native پیاده‌سازی شده است. رشته‌ها و نمادها قالب packet، شماره پورت broker، روش DNS، احراز هویت یا الگوریتم reconnect را آشکار نمی‌کنند.

## کانال channels و نشست

**CONFIRMED:** `SocketChatEngine.java:700-785` APIهای native برای `nativeReconnect`، `nativeSync`، `nativeTick`، `pingToServer`، `nativeGetMessages`، `nativeLoadHistoryMessages`، `nativeLoadNewMessages` و `nativePostMessage` را اعلام می‌کند.

**CONFIRMED:** `/home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libchannels/dynamic_symbols.txt:272-280,314-320,360-366,419-430` و معادل armeabi-v7a، exportهای JNI مربوط به `SocketChatEngine_nativeGetDialogs`، `nativeGetMessages`، `nativeLoadHistoryMessages`، `nativeLoadNewMessages`، `nativeMessagesSearch` و `nativeSetLanguage` را ثبت می‌کنند. این library همچنین در strings عباراتی مانند `connected to %s`، `Disconnected`، `nativeReconnect`، `pingToServer` و `sync failed: no connection` دارد.

**CONFIRMED:** `SocketChatEngine.java:734` متد native `nativeReconnect()` و خط 773 متد native `pingToServer(String)` را اعلام می‌کند. `ConnectionState.java` و ارجاع‌های آن در `C0900d.java` و `b20.java` برای تصمیم‌های وابسته به state استفاده می‌شوند.

**INFERRED:** وجود state، reconnect، tick و ping نشان‌دهنده مدل نشست‌محور برای کانال channels است. از کد decompiled مشخص نمی‌شود stateهای عددی دقیق چه معنایی دارند، چه زمانی reconnect رخ می‌دهد، یا آیا این کانال persistent است.

**UNKNOWN:** endpoint، نام میزبان، شماره پورت غیر از مسیر صریح 443 در `Mql5Socket`، framing، serialization، compression، keepalive wire-level، token format و ترتیب handshake برای channels و MT4 اصلی در خروجی قابل تأیید نیست.

## پوش و registration

**CONFIRMED:** `wc2.java:879-915` در متد `m9456q()` دو URL bind را انتخاب می‌کند: `https://notify.cdnfx.net/gcm/bind/mt4` برای حالت ordinal صفر و `https://notify.cdnfx.net/hms/bind/mt4` برای حالت ordinal یک. این تنها endpoint اختصاصی bind پوش است که به‌صورت literal در کد اختصاصی دیده شد.

**CONFIRMED:** همان متد پارامترهای query را به‌صورت `hid` از `TerminalNative.getDeviceID()`، `token` از API key ذخیره‌شده، `uid` در صورت وجود، `user` از `Build.MODEL`، `device` از `Build.BRAND`، `os_build` از نسخه Android، `app_build` از build برنامه و `lang` از زبان سیستم اضافه می‌کند. شواهد مستقیم در `/home/ubuntu/mt4_decompiled/source/sources/p000/wc2.java:891-915` است.

**INFERRED:** نام endpoint و شاخه‌های `gcm`/`hms` نشان می‌دهد این درخواست برای bind کردن registration/token پوش به سرویس MetaQuotes طراحی شده است. محتوای سمت سرور، پاسخ، روش احراز endpoint و اثر هر پارامتر از این فایل ثابت نمی‌شود.

**CONFIRMED:** `pj1.java:147-217` رویدادهای registration را پردازش می‌کند. برای `ACTION_FIREBASE_ID` مقدار `registration_id` یا `error` خوانده می‌شود؛ در موفقیت token در `HMS.API_KEY` یا `GCM.API_KEY` ذخیره می‌شود و `GCM.Status` به‌روزرسانی می‌گردد. خطاهایی مانند `SERVICE_NOT_AVAILABLE`، `PHONE_REGISTRATION_ERROR`، `INVALID_PARAMETERS`، `ACCOUNT_MISSING` و `AUTHENTICATION_FAILED` نیز شاخه‌های جداگانه دارند.

**CONFIRMED:** در `pj1.java:202-205` برای `SERVICE_NOT_AVAILABLE` یک alarm داخلی برای action `net.metaquotes.channels.intent.REGISTRATION` و backoff افزایشی تنظیم می‌شود. این رفتار در کد decompiled موجود است و نیازمند اجرای runtime برای سنجش عملی آن نیست.

**CONFIRMED:** `cf2.java:304-333` در مسیر topic operation URL قالبی `https://fcmregistrations.googleapis.com/v1/projects/{project}/registrations/{registration}/topicSubscriptions/{topic}:{operation}` را می‌سازد و headerهای `x-goog-api-key` و `x-goog-firebase-installations-auth` را تنظیم می‌کند. این endpoint مربوط به SDK Firebase است، نه endpoint اختصاصی broker MT4.

**CONFIRMED:** `bp0.java:69` URL پایه `https://firebaseinstallations.googleapis.com/v1/` را می‌سازد. وجود آن بخشی از SDK Firebase داخل APK است.

**CONFIRMED:** `HMService.java` و `FCMService.java` در مسیرهای `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/notification/` وجود دارند و smali متناظرشان نیز در `smali/net/metaquotes/metatrader4/notification/` موجود است. manifest actionهای provider را به این کلاس‌ها متصل می‌کند.

**INFERRED:** مسیر پوش شامل دریافت token، ثبت token نزد endpoint bind، ارسال event داخلی به `PushEventReceiver` و پردازش payload برای notification/chat است. این نتیجه از اتصال manifest، `pj1.m7592b` و actionهای داخلی به‌دست می‌آید؛ اجرای واقعی provider یا notification نمایش‌داده‌شده انجام نشده است.

## URLهای دیگر که با کانال اصلی اشتباه نشوند

**CONFIRMED:** کد Java-like URLهای زیر را به‌صورت literal یا قالبی دارد: `https://updates.metaquotes.net/public/crashlogs/...` در `oa3.java:188,197`، `https://support.metaquotes.net/public/servicedesk/send/developers` در `wm3.java:131`، `https://www.mql5.com/api/users/auth` و مسیرهای `/api/users/status` و `/api/users/register` در `C1353zc.java:287,353,738,824`، و `https://download.terminal.free/cdn/mobile/mt4/android/confirm` در `C0160co.java:411`.

**CONFIRMED:** `qk3.java:154` و `ab3.java:258` مقدار `https://app-measurement.com/a` را برای Firebase/measurement نشان می‌دهند. `xu0.java:45` نیز URL `https://pagead2.googlesyndication.com/pagead/gen_204?id=gmob-apps` را دارد.

**INFERRED:** این URLها به crash log، پشتیبانی، حساب MQL5، confirmation/update، analytics یا advertising نسبت داده می‌شوند چون در نام کلاس و مسیر فراخوانی همین context دیده می‌شود. وجود رشته URL به‌تنهایی اجرای آن را در همه مسیرهای برنامه ثابت نمی‌کند.

**UNKNOWN:** برای URLهای فوق، زمان‌بندی، شرایط اجرا، payload کامل، داده‌های قابل ارسال و پاسخ سرور از تحلیل ایستا به‌طور کامل قابل تعیین نیست. URLهای SDK یا telemetry نباید به‌عنوان endpoint معاملاتی MT4 تلقی شوند.

## شواهد مستقیم و فرمان‌های بازتولید

**CONFIRMED:** فرمان‌های زیر نتایج کلیدی را بازتولید می‌کنند:

```bash
sha256sum /home/ubuntu/Downloads/metatrader4.apk
sed -n '1,180p' /home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml
nl -ba /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/Mql5Socket.java | sed -n '20,75p'
nl -ba /home/ubuntu/mt4_decompiled/source/sources/p000/wc2.java | sed -n '879,915p'
nl -ba /home/ubuntu/mt4_decompiled/source/sources/p000/pj1.java | sed -n '117,217p'
grep -nE 'socket@LIBC|connect@LIBC|networkInnerConnect|networkConnectionState' \
  /home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libmt4/{dynamic_symbols.txt,strings.txt}
grep -RInE 'https?://|wss?://|notify\.cdnfx|FirebaseMessaging|HmsMessaging' \
  /home/ubuntu/mt4_decompiled/source/sources /home/ubuntu/mt4_decompiled/smali
```

**CONFIRMED:** برای بررسی integrity کتابخانه‌ها می‌توان اجرا کرد:

```bash
find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -name '*.so' -print0 | xargs -0 sha256sum
```

## محدودیت‌ها

**CONFIRMED:** تحلیل حاضر ایستا است. APK اجرا نشده، emulator یا دستگاه واقعی در کار نبوده، ترافیک با tcpdump/Wireshark ثبت نشده، DNS و TLS با سرویس‌های واقعی آزمایش نشده و سمت سرور در دسترس تحلیل نبوده است.

**CONFIRMED:** بخشی از منطق در `libmt4.so` و `libchannels.so` به‌صورت stripped native است. exportها، strings و JNI signatures قابل مشاهده‌اند، اما بدنه کامل منطق native از Java-like output به‌طور قابل اعتماد بازسازی نمی‌شود.

**UNKNOWN:** mapping دقیق obfuscated classها، مقادیر واقعی تنظیمات `GCM.API_KEY`/`HMS.API_KEY` در runtime، tokenهای device، hostهای server record، certificate pinning احتمالی در مسیرهای native، و سیاست retry سرور مشخص نیست.

**UNKNOWN:** از وجود package query برای Huawei یا Firebase receiver نمی‌توان availability یا موفقیت اتصال provider را استنتاج کرد. همین‌طور از وجود `INTERNET` نمی‌توان نتیجه گرفت همه endpointهای فهرست‌شده در یک اجرای مشخص فراخوانی می‌شوند.

## implications برای وب

**INFERRED:** اگر وب‌اپ قرار است با MT4 تعامل کند، نباید از endpointهای `notify.cdnfx.net`، Firebase یا HMS به‌عنوان API عمومی معامله یا login استفاده کند. این مسیرها در APK برای push registration/provider integration دیده شده‌اند.

**INFERRED:** برای قابلیت‌های session و chat، وب به قرارداد رسمی و احراز هویت مستقل نیاز دارد. وجود `SocketChatEngine`، `nativeToken`، ping و reconnect در APK، قرارداد WebSocket یا endpoint قابل استفاده در مرورگر ارائه نمی‌کند.

**CONFIRMED:** فقط مسیرهای HTTPS literal و مشخص‌شده در این گزارش در کد Java-like قابل مشاهده‌اند. endpoint broker و پروتکل wire اصلی MT4 در خروجی موجود به‌صورت literal تعیین نشده است.

**UNKNOWN:** امکان استفاده مستقیم مرورگر از transport native، نیاز به proxy، CORS، cookie/header contract، token exchange، rate limit و semantics پیام‌های push از شواهد فعلی قابل تعیین نیست.

## فهرست موارد نامشخص

1. **UNKNOWN:** hostname و port واقعی serverهای broker که native `libmt4.so` به آن‌ها وصل می‌شود.
2. **UNKNOWN:** packet framing، serialization و encryption/authentication wire-level در کانال اصلی MT4.
3. **UNKNOWN:** معنای دقیق اعداد `ConnectionState` و `networkConnectionState` در همه مسیرها.
4. **UNKNOWN:** ترتیب handshake و lifecycle کامل `SocketChatEngine` و `Mql5Socket` در runtime.
5. **UNKNOWN:** این‌که در دستگاه و build مشخص، FCM یا HMS انتخاب می‌شود و bind موفق چه پاسخ‌هایی دارد.
6. **UNKNOWN:** schema کامل request/response برای `/gcm/bind/mt4` و `/hms/bind/mt4`.
7. **UNKNOWN:** payload نهایی push، امضای آن، replay protection و قواعد server-side delivery.
8. **UNKNOWN:** مقدار runtime توکن‌ها، API keyها، device ID و user ID و محل نگهداری واقعی آن‌ها.
9. **UNKNOWN:** رفتار واقعی reconnect، backoff، timeout و keepalive در قطع شبکه.
10. **UNKNOWN:** policy گواهی، pinning یا trust customization در native و مسیرهای SDK.
11. **UNKNOWN:** شرایط اجرای URLهای analytics، crash log، support، update و MQL5 در یک session معین.

## جمع‌بندی سطح اطمینان

شمارش تقریبی بندهای ادعایی این گزارش: **CONFIRMED: 32 بند، INFERRED: 9 بند، UNKNOWN: 17 بند**. این شمارش تقریبی است و ردیف‌های جدول، زیر‌بندهای فهرست و فرمان‌های بازتولید را جداگانه به‌عنوان بند ادعایی نشمرده است.
