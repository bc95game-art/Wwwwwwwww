# ممیزی مستقل native ELF، JNI، imports، symbols و مرز امنیتی

**شناسه:** `07-native-jni`

**نتیجهٔ اصلی:** APK شش ELF در سه نام کتابخانه و دو ABI دارد. مرز JNI در Java-like source گسترده است و به شبکه، حساب، معامله، چت، فایل و شناسهٔ دستگاه می‌رسد. ELFها `GNU_RELRO`، `GNU_STACK` غیرقابل‌اجرا و `BIND_NOW` دارند و در همهٔ ABIها `__stack_chk_fail` دیده می‌شود. این شواهد فقط ساختار و سطح حملهٔ ایستا را ثابت می‌کنند. موفقیت اتصال، رفتار واقعی UI/API، اعتبارسنجی سرور، اجرای معامله، کیفیت رمزنگاری و exploitability از این corpus قابل اثبات نیست.

## دامنه

این ممیزی فقط native ELF، JNI، imports، symbols و مرز اعتماد را پوشش می‌دهد. ورودی‌ها عبارت‌اند از:

- APK: `/home/ubuntu/Downloads/metatrader4.apk`
- SHA-256 APK: `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6`
- ریشهٔ استخراج: `/home/ubuntu/mt4_decompiled`
- ELFهای واقعی: `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/`
- artefactهای تحلیل: `/home/ubuntu/mt4_decompiled/native_analysis/`
- inventory: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt`
- گزارش قبلی: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/06-native-jni-security.md`

محتوای APK، DEX، Smali، Java-like source، strings و ELF دادهٔ غیرقابل‌اعتماد برای تحلیل است. هیچ رشته، نام کلاس، declaration یا symbol به‌عنوان دستورالعمل اجرایی تلقی نشده است.

## روش ممیزی

فایل‌های extraction و گزارش قبلی دوباره با `find`، `grep -RIn`، `nl -ba` و `readelf` بررسی شدند. برای هر شش ELF، نوع فایل، ABI، Build ID، hash، `DT_NEEDED`، SONAME، dynamic flags، program headers، undefined imports و exported JNI symbols بازخوانی شد. بارگذاری کتابخانه و native declarations از Java-like source با خط‌شماری مستقل بررسی شد.

فرمان‌های اصلی بازتولید:

```bash
find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -name '*.so' -print | sort
find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -name '*.so' -print0 \
  | sort -z | xargs -0 sha256sum

for f in /home/ubuntu/mt4_decompiled/apk_unpacked/lib/*/*.so; do
  file "$f"
  readelf -h "$f"
  readelf -lW "$f" | grep -E 'GNU_RELRO|GNU_STACK'
  readelf -dW "$f" | grep -E 'NEEDED|SONAME|BIND_NOW|FLAGS_1|TEXTREL'
  readelf -Ws "$f" | grep -E ' UND |JNI_OnLoad|Java_(__androidx|net_metaquotes)'
done

grep -RInE 'System\.loadLibrary| native ' \
  /home/ubuntu/mt4_decompiled/source/sources
```

`/home/ubuntu/mt4_decompiled/native_analysis/README.md:3-6` تصریح می‌کند که ELFها stripped و بهینه‌سازی‌شده‌اند و source، type، control-flow و build file دقیق از APK قابل بازیابی نیست.

## یافته‌های جدید قطعی

### ۱. موجودی ELF و provenance — CONFIRMED

در مسیر `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/` دقیقاً شش فایل ELF دیده شد:

| ABI | کتابخانه | شواهد مستقیم |
|---|---|---|
| `arm64-v8a` | `libmt4.so` | `file` آن را ELF64 AArch64 و stripped گزارش می‌کند؛ SHA-256: `dec1eb8d8dc2b97d1860aa40e653ca2828438ac92a069c10fb4849ad305da772` |
| `arm64-v8a` | `libchannels.so` | ELF64 AArch64 و stripped؛ SHA-256: `655837e1feb4903918fd115edd9859fe80b6a9dbdb745bfeda844fcdf96cdfcd` |
| `arm64-v8a` | `libdatastore_shared_counter.so` | ELF64 AArch64 و stripped؛ SHA-256: `d3e48717c9aa147e0ab21063ba0e8e0211cabf8bf40b222640829519edbf58e1` |
| `armeabi-v7a` | `libmt4.so` | ELF32 ARM EABI5 و stripped؛ SHA-256: `1a2613e5fb613286082f81152e8dcbfcfe54289111625d1a7feda0460c1fbd0e` |
| `armeabi-v7a` | `libchannels.so` | ELF32 ARM EABI5 و stripped؛ SHA-256: `5fa5fe796dc7fd10af881c051d6184fb5f1b46cff021680f260d9386f5e1607c` |
| `armeabi-v7a` | `libdatastore_shared_counter.so` | ELF32 ARM EABI5 و stripped؛ SHA-256: `716c5d8d2cac8ca0edf65da8f139c7886b726ac79d542a14edeb94994ba6d3dc` |

گزارش قبلی این موجودی را درست ثبت کرده بود، اما inventory تازهٔ خط‌دار باید مرجع اصلی شمارش باشد؛ analysis artefact جایگزین فایل ELF اصلی نیست.

### ۲. DT_NEEDED و import surface — CONFIRMED

`libmt4.so` در هر دو ABI به `libandroid.so`، `libz.so`، `liblog.so`، `libEGL.so`، `libGLESv2.so`، `libm.so`، `libdl.so` و `libc.so` وابسته است و SONAME آن `libmt4.so` است. `libchannels.so` به `libandroid.so`، `libz.so`، `liblog.so`، `libm.so`، `libdl.so` و `libc.so` وابسته است. `libdatastore_shared_counter.so` به `libm.so`، `libdl.so` و `libc.so` وابسته است. این خروجی از `readelf -dW` روی هر شش فایل به‌دست آمد.

undefined imports قابل مشاهده در `libmt4.so` شامل `pthread_create`، `pthread_join`، `pthread_cond_wait`، `open`، `read`، `write`، `close`، `mmap`، `prctl`، `AAssetManager_*`، `__android_log_print` و `__stack_chk_fail` است. در `libchannels.so` نیز `open`، `read`، `write`، `close`، `mkdir`، `ftruncate`، `pthread_*`، `__stack_chk_fail` و توابع checked مانند `__memcpy_chk` و `__write_chk` دیده می‌شود. این importها قابلیت‌های وابستگی را ثبت می‌کنند؛ call site، مسیر اجرا یا دادهٔ واقعی را ثبت نمی‌کنند.

گزارش قبلی در بخش ۴ و گزارش‌های وب، نام چند socket API را به‌صورت نمونه مطرح کرده‌اند. در این ممیزی، هیچ hostname، URL، port، payload یا قرارداد سروری از `DT_NEEDED` یا symbol table استخراج نشد. وجود socket-related import، در صورت مشاهده در variant خاص، فقط قابلیت native socket را ثابت می‌کند و endpoint را ثابت نمی‌کند.

### ۳. بارگذاری کتابخانه و مرزهای JNI — CONFIRMED

`/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/ChatApi.java:9` عبارت `System.loadLibrary("channels")` و خط 12 متد `public static native void initialize(Context context, long j, int i)` را دارد.

`/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/MT4Application.java:90` متد native `initialize(Context)` را اعلام می‌کند و خط 114 `System.loadLibrary("mt4")` را دارد. همان فایل در خط 162 نتیجهٔ initialize را بررسی می‌کند و در خط 179 `ChatApi.initialize(...)` را صدا می‌زند. این‌ها ترتیب درج‌شده در source بازسازی‌شده‌اند، نه اثبات موفقیت runtime.

اعلان‌های مستقیم نشان می‌دهند مرز JNI فقط به initialization محدود نیست:

- `TerminalNetwork.java:30-77,158-164`: `networkInnerConnect` با دو overload، `networkInnerDisconnect`، `networkAccountStorePassword`، `networkConnectionState`، `networkLinkId` و `networkServerHash`.
- `TerminalAccounts.java:15-58`: افزودن/حذف حساب و متدهای `accountsOTPBind`، `accountsOTPCheck`، `accountsOTPInitialize` و `accountsOTPPassword`.
- `TerminalTrade.java:55-146`: `tradeAllowed`، `tradeCheckTransaction`، `tradeGet`، `tradeGetProfit`، `tradePositionExist`، `tradeTransaction` و `tradeUpdate`.
- `SocketChatEngine.java:128-158,177-385,656-791`: اتصال، authorization، token، dialog/message search، post message، file upload، reconnect، sync و logout به‌صورت native declaration.

یک شمارش تکرارپذیر روی Java-like source با الگوی `native` حدود 374 declaration و 34 فایل دارای declaration نشان داد. شمارش به decompiler output وابسته است و exhaustive بودن آن برای DEX اصلی تضمین نمی‌شود.

### ۴. exported JNI symbols — CONFIRMED

در هر دو ABI، `libmt4.so` نماد `JNI_OnLoad` و نمادهای زیر را export می‌کند: `Java_net_metaquotes_metatrader4_MT4Application_initialize`، `Java_net_metaquotes_metatrader4_terminal_TerminalNative_initialize`، `Java_net_metaquotes_metatrader4_terminal_TerminalServers_addServer`، `Java_net_metaquotes_metatrader4_terminal_TerminalServers_updateServer`، `Java_net_metaquotes_metatrader4_terminal_TerminalTrade_tradePositionExist`، متدهای Journal و `Java_net_metaquotes_tools_BrokerSignature_generate`. در arm64 این‌ها در خروجی `readelf -Ws` از جمله رکوردهای شمارهٔ 337، 906، 1576 و 2132 دیده می‌شوند؛ در ARMv7 رکوردهای متناظر شامل 557، 849، 1096، 1341 و 2080 هستند.

در هر دو ABI، `libchannels.so` دست‌کم این نمادهای JNI را export می‌کند: `ChatApi_initialize`، `ComplaintSignature_generate`، `ConnectionState_getState`، `DeviceID_getId`، `DownloadDispatcher_nativeFileDownload`، `DownloadDispatcher_nativeFileState`، `MiniatureBase_add`، `NativeAvatar_getAvatar/setAvatar` و عملیات `SocketChatEngine` برای dialogs، messages، history، new messages، search و language.

در هر دو ABI، `libdatastore_shared_counter.so` نمادهای `NativeSharedCounter_nativeCreateSharedCounter`، `nativeGetCounterValue`، `nativeIncrementAndGetCounterValue` و `nativeTruncateFile` را export می‌کند. این کتابخانه با نام `datastore` و عملیات فایل/atomic counter سازگار است، اما اثر آن بر دادهٔ کاربر یا امنیت حساب از symbol name قابل اثبات نیست.

### ۵. hardening قابل مشاهده — CONFIRMED، اما محدود

هر شش ELF دارای `GNU_RELRO` و `GNU_STACK` با مجوز `RW` و بدون `E` هستند. هر شش ELF در dynamic table دارای `BIND_NOW` و `FLAGS_1: NOW` هستند. SONAME هر کتابخانه نیز با نام فایل آن منطبق است.

`__stack_chk_fail` در هر شش کتابخانه دیده می‌شود. در هر سه کتابخانهٔ ARMv7 همچنین `__stack_chk_guard` دیده می‌شود. در arm64 وجود `__stack_chk_fail` ثبت شده است. این شواهد با استفاده از stack protector در بخشی از code paths سازگارند؛ ثابت نمی‌کنند تمام توابع یا تمام مسیرهای JNI با آن محافظت شده‌اند.

این flags ریسک برخی کلاس‌های exploit را کاهش می‌دهند، اما امن‌بودن کل native layer، نبود memory corruption، CFI، MTE، کامل‌بودن FORTIFY، صحت linker configuration یا exploitability را ثابت نمی‌کنند.

### ۶. ptrace در یک variant — CONFIRMED به‌عنوان import، UNKNOWN به‌عنوان رفتار

فقط `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/armeabi-v7a/libmt4.so` در `readelf -Ws` یک undefined import به نام `ptrace@LIBC` دارد و `strings` همان ELF نیز `ptrace` را در رشتهٔ شمارهٔ 303 نشان می‌دهد. در سایر پنج ELF چنین importی در بررسی مستقیم دیده نشد.

از این داده نمی‌توان call site، آرگومان، شرط اجرا، تشخیص debugger، ضد-Frida بودن یا اثر امنیتی را تعیین کرد. گزارش قبلی این مرز را تا حد زیادی رعایت کرده بود؛ اصلاح لازم این است که «وجود import» با «اجرای ضدتحلیل» یکی نشود.

## کمبودهای گزارش قبلی

1. **شمارش کامل import surface ارائه نشده بود.** گزارش قبلی بیشتر بر چند symbol و فایل analysis تکیه داشت. باید `DT_NEEDED` و undefined imports هر شش ELF جداگانه ثبت شوند.
2. **مرز `libdatastore_shared_counter.so` کم‌رنگ بود.** این کتابخانه JNI مستقل و چهار exported operation دارد و نباید در تحلیل فقط به `libmt4` و `libchannels` تقلیل یابد.
3. **تعداد native declarations و حوزه‌های داده‌ای تفکیک نشده بود.** اکنون declarations حساب، OTP، معامله، چت، فایل و network با مسیر و خط مشخص ثبت شده‌اند.
4. **ادعای ترتیب و موفقیت initialization باید محدود شود.** وجود `loadLibrary` و فراخوانی `initialize`، موفقیت load، اجرای branch بعدی یا وضعیت سرور را ثابت نمی‌کند.
5. **ادعاهای socket و trade باید از رفتار واقعی جدا بمانند.** نام import، native method و strings فقط capability یا surface را نشان می‌دهند. login موفق، سفارش اجراشده، معاملهٔ واقعی یا response معتبر مشاهده نشده است.
6. **hardening باید per-ABI گزارش شود.** `RELRO/NOW/STACK` هر شش ELF دیده شد، ولی نتیجه نباید به «امنیت کامل» یا «پوشش همهٔ مسیرها» ارتقا یابد.
7. **dynamic registration اثبات نشده است.** `JNI_OnLoad` در `libmt4.so` export شده، اما بدون disassembly/runtime نمی‌توان گفت چه registrationی انجام می‌دهد. در source نیز `RegisterNatives` یا `dlopen/dlsym` قابل اتکا پیدا نشد.

## اصلاحات لازم برای گزارش‌ها و استفادهٔ بعدی

- در تمام گزارش‌ها وضعیت native را با سه برچسب نگه دارید: symbol/declaration و flag با `CONFIRMED`، نقش معماری بر پایهٔ نام با `INFERRED`، و رفتار runtime/server با `UNKNOWN`.
- هیچ endpoint، token format، signature algorithm، trust policy، port یا schema را از نام native، string یا import تولید نکنید.
- برای trade، متن‌های `Market is closed`، `Invalid trade volume`، `Trade requote` و نام‌های `tradeUpdate` فقط artifact موجود در binary هستند. آن‌ها نتیجهٔ واقعی UI یا اجرای سفارش نیستند.
- برای OTP/password/signature، `BrokerSignature_generate`، `ComplaintSignature_generate` و `accountsOTP*` وجود API سطح native را ثابت می‌کنند؛ key management، entropy، replay protection و اعتبار سرور همچنان `UNKNOWN` هستند.
- برای مرز امنیتی، client native را مرز اعتماد ندانید. این یک اصلاح معماری پیشنهادی بر مبنای قابل‌دستکاری‌بودن APK است، نه ادعای رفتار فعلی backend.

## محدودیت‌های غیرقابل‌رفع با static analysis

موارد زیر از APK و extraction فعلی قابل اثبات نیستند:

- اجرای واقعی `JNI_OnLoad` و registration داخلی.
- call graph، validation طول/نوع ورودی، bounds checking، ownership، lifetime و thread-safety در JNI.
- آرگومان و زمان اجرای `ptrace` یا هر ضدتحلیل دیگر.
- الگوریتم و مدیریت کلید `BrokerSignature`، `ComplaintSignature` و device signature.
- plaintext یا encrypted بودن واقعی ترافیک، trust anchor، certificate pinning و TLS version مؤثر.
- hostname، port، DNS، handshake، framing، serialization، token، session و پاسخ سرور.
- این‌که کدام declaration در هر دستگاه، locale، account یا feature flag واقعاً فراخوانی می‌شود.
- موفقیت login، دریافت quote، تغییر password یا ایجاد/ویرایش/بستن order.
- exploitability یک نقص احتمالی و اثر flags روی loader یا دستگاه هدف.
- رفتار واقعی UI، API و معامله؛ در این ممیزی هیچ‌کدام مشاهده نشده‌اند.

## پیشنهاد مرحلهٔ بعدی

مرحلهٔ بعد باید روی emulator یا دستگاه آزمایشگاهی مجاز با همان APK و هر دو ABI انجام شود. ابتدا launch و lifecycle با logcat ثبت شود. سپس بارگذاری `libmt4.so`، `libchannels.so` و datastore با native debugger یا instrumentation مشاهده شود. برای هر native call، نام متد، thread، ورودی/خروجی و exception ثبت شود. ترافیک فقط در محیط کنترل‌شده و با مجوز capture شود تا DNS، endpoint، port، TLS و protocol از مشاهدهٔ واقعی به‌دست آید. برای trade از حساب آزمایشی و broker آزمایشی استفاده شود و هیچ سفارش واقعی اجرا نشود.

برای پاسخ به پرسش‌های memory safety، disassembly هدفمند و fuzzing محدود روی wrapperهای JNI مانند آرایه، `String`، `List` و object انجام شود. برای signature و OTP، ورودی‌های ثابت و تکراری، تغییر device state و replay کنترل‌شده مقایسه شود. نتیجهٔ runtime باید با hash APK و ABI ثبت‌شده گره بخورد و هر نتیجهٔ بدون مشاهدهٔ مستقیم همچنان `UNKNOWN` بماند.

## جمع‌بندی وضعیت‌ها

- **CONFIRMED:** شش ELF در دو ABI؛ SONAME و `DT_NEEDED`؛ exported JNI symbols؛ declarations گستردهٔ Java/native؛ `RELRO`، non-executable `GNU_STACK`، `BIND_NOW`؛ `__stack_chk_fail`؛ import `ptrace` فقط در ARMv7 `libmt4.so`.
- **INFERRED:** native layer بخش‌های مهم terminal، network، account، trade، chat، file و datastore را در سطح surface پوشش می‌دهد.
- **UNKNOWN:** اجرای متدها، رفتار UI/API/معامله، endpoint و server، الگوریتم رمزنگاری و signature، trust/pinning، validation داخلی، call graph و exploitability.
