# گزارش بررسی native libraries، مرزهای JNI و امنیت — MetaTrader 4

**شناسه گزارش:** `06-native-jni-security`
**دامنه:** فقط کتابخانه‌های native، مرز Java/JNI و شواهد امنیتی قابل مشاهده از فایل‌ها
**APK ورودی:** `/home/ubuntu/Downloads/metatrader4.apk`
**SHA-256 APK:** `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6`
**ریشه شواهد:** `/home/ubuntu/mt4_decompiled`
**زمان/وضعیت:** تحلیل ایستا؛ اجرای APK، emulator، hook، packet capture و دیباگ runtime انجام نشده است.

## 1. دامنه و روش

[CONFIRMED] بررسی بر اساس APK، خروجی Smali/Java-like، manifest decoded و artefactهای آماده در `native_analysis` انجام شد. روش‌های بازتولیدشده شامل `sha256sum`، `find`، `grep -n`، `file` و `readelf` بود. راهنمای native صراحتاً می‌گوید کتابخانه‌ها stripped هستند و artefactها تحلیل deterministic هستند، نه source اصلی: `/home/ubuntu/mt4_decompiled/native_analysis/README.md:1-7`.

[CONFIRMED] ورودی ۱۶٬۸۱۴٬۶۱۲ بایت است و hash آن مطابق `SHA256SUMS.txt:1` است. دستور بازتولید: `sha256sum /home/ubuntu/Downloads/metatrader4.apk`.

[UNKNOWN] از این corpus نمی‌توان رفتار واقعی runtime، endpointهای شبکه، منطق سرور، مقداردهی آرگومان‌ها در اجرا، موفقیت handshake، یا exploitability را تعیین کرد. هیچ ادعایی در این گزارش درباره آن موارد مطرح نمی‌شود.

## 2. موجودی native و provenance

[CONFIRMED] APK برای دو ABI، سه نام کتابخانه native دارد: `libmt4.so`، `libchannels.so` و `libdatastore_shared_counter.so`. شش فایل در این مسیر موجودند: `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/{arm64-v8a,armeabi-v7a}/`. دستور بازتولید: `find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -name '*.so' -print`.

[CONFIRMED] hash کتابخانه‌ها:

| ABI / فایل | SHA-256 |
|---|---|
| `arm64-v8a/libmt4.so` | `dec1eb8d8dc2b97d1860aa40e653ca2828438ac92a069c10fb4849ad305da772` |
| `armeabi-v7a/libmt4.so` | `1a2613e5fb613286082f81152e8dcbfcfe54289111625d1a7feda0460c1fbd0e` |
| `arm64-v8a/libchannels.so` | `655837e1feb4903918fd115edd9859fe80b6a9dbdb745bfeda844fcdf96cdfcd` |
| `armeabi-v7a/libchannels.so` | `5fa5fe796dc7fd10af881c051d6184fb5f1b46cff021680f260d9386f5e1607c` |
| `arm64-v8a/libdatastore_shared_counter.so` | `d3e48717c9aa147e0ab21063ba0e8e0211cabf8bf40b222640829519edbf58e1` |
| `armeabi-v7a/libdatastore_shared_counter.so` | `716c5d8d2cac8ca0edf65da8f139c7886b726ac79d542a14edeb94994ba6d3dc` |

دستور بازتولید: `find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -name '*.so' -print0 | sort -z | xargs -0 sha256sum`.

[CONFIRMED] `file.txt` برای هر ABI نوع ELF را تأیید می‌کند: arm64، `ELF 64-bit LSB shared object, ARM aarch64`؛ ARMv7، `ELF 32-bit LSB shared object, ARM, EABI5`. همه با `stripped` گزارش شده‌اند. شواهد: `native_analysis/arm64-v8a_* /file.txt` و `native_analysis/armeabi-v7a_* /file.txt`.

## 3. مرزهای Java/JNI

### 3.1 بارگذاری کتابخانه

[CONFIRMED] `net.metaquotes.channels.ChatApi` در Java-like خروجی، `System.loadLibrary("channels")` را در `source/sources/net/metaquotes/channels/ChatApi.java:9` دارد و بلافاصله API native `initialize(Context,long,int)` در خط 12 اعلام شده است. Smali متناظر: `smali/net/metaquotes/channels/ChatApi.smali:15`.

[CONFIRMED] `net.metaquotes.metatrader4.MT4Application`، `System.loadLibrary("mt4")` را در `source/sources/net/metaquotes/metatrader4/MT4Application.java:114` دارد؛ همان کلاس متد native `initialize(Context)` را در خط 90 اعلام می‌کند و در خط 162 نتیجه initialize را بررسی می‌کند. Smali متناظر در `smali/net/metaquotes/metatrader4/MT4Application.smali:620` است.

[INFERRED] از نام‌گذاری `channels` و `mt4` و وجود native declarations می‌توان گفت Java به دو لایه native اصلی وابسته است؛ این فقط mapping نام کتابخانه/کلاس است و به‌تنهایی ترتیب بارگذاری در همه مسیرهای runtime یا موفقیت initialization را اثبات نمی‌کند.

### 3.2 JNI exported symbols

[CONFIRMED] در `native_analysis/arm64-v8a_libmt4/dynamic_symbols.txt:341,443` نمادهای `JNI_OnLoad` و `JNI_OnUnload` وجود دارند. در همان فایل، نمادهای exported برای `Java_net_metaquotes_metatrader4_MT4Application_initialize` در خط 910، `Java_net_metaquotes_metatrader4_terminal_TerminalNative_initialize` در خط 1580 و `Java_net_metaquotes_tools_BrokerSignature_generate` در خط 655 ثبت شده‌اند. برای ARMv7 نیز `JNI_OnLoad`/`JNI_OnUnload` در `dynamic_symbols.txt:561,1005` و نمادهای متناظر در خطوط 849، 1345 و 2080 موجودند.

[CONFIRMED] `libchannels.so` نیز JNI symbols آشکار دارد؛ نمونه‌ها در `native_analysis/arm64-v8a_libchannels/dynamic_symbols.txt` شامل `Java_net_metaquotes_channels_ChatApi_initialize`، `DeviceID_getId`، `ComplaintSignature_generate` و متدهای `SocketChatEngine` است. همین الگو در فایل dynamic symbols نسخه ARMv7 نیز ثبت شده است.

[CONFIRMED] مرزهای native در Smali گسترده‌اند: نمونه‌های مستقیم در `TerminalNetwork.smali:91-100,337-349,1261-1270` شامل `networkInnerConnect`، `networkAccountStorePassword`، `networkConnectionState` و `networkServerHash` هستند؛ در `ExceptionHandler.smali:2098-2104` نیز `dump`، `initialize` و `setScreenInfo` native اعلام شده‌اند.

[INFERRED] نام متدهای native مانند `networkInnerConnect`، `networkServerHash`، `TerminalTrade`، `TerminalHistory` و `SocketChatEngine` نشان می‌دهد native boundary مسئول بخشی از network/trading/history/chat و state است؛ اما نام متد، قرارداد کامل حافظه/مالکیت، validation ورودی، serialization و رفتار خطا را ثابت نمی‌کند.

[UNKNOWN] از خروجی stripped و dynamic symbols نمی‌توان mapping کامل همه متدهای private native به implementation داخلی، invariantهای حافظه، thread-safety، یا مدیریت lifetime اشیای Java را بازسازی کرد. source C/C++ و debug symbols در دسترس نیستند.

## 4. یافته‌های امنیتی native/ELF

### 4.1 سخت‌سازی قابل مشاهده

[CONFIRMED] هر سه کتابخانه در هر دو ABI دارای `GNU_RELRO`، `GNU_STACK` و `BIND_NOW`/`FLAGS_1: NOW` هستند. شواهد مستقیم:

- `native_analysis/arm64-v8a_libmt4/readelf.txt:100-104,123-132`
- `native_analysis/armeabi-v7a_libmt4/readelf.txt:66-67,85-94`
- `native_analysis/arm64-v8a_libchannels/readelf.txt` و `armeabi-v7a_libchannels/readelf.txt` در خطوط متناظر `GNU_RELRO`, `GNU_STACK`, `BIND_NOW`
- فایل‌های `readelf.txt` متناظر `libdatastore_shared_counter` نیز همین الگو را دارند.

[CONFIRMED] در کتابخانه‌ها reference به stack protector دیده می‌شود: `__stack_chk_fail` در dynamic symbols/readelf و برای ARMv7 `__stack_chk_guard` نیز وجود دارد؛ نمونهٔ دقیق برای `libmt4`: `arm64-v8a_libmt4/readelf.txt:5167` و `armeabi-v7a_libmt4/readelf.txt:3348,5197`.

[INFERRED] این موارد با hardening متداول ELF سازگارند و ریسک برخی کلاس‌های exploit را کاهش می‌دهند، اما وجود RELRO/NOW/stack protector نه معادل امن‌بودن کل برنامه است و نه اثبات فعال‌بودن همه کنترل‌ها در هر دستگاه/loader.

[UNKNOWN] از artefactهای فعلی نمی‌توان وجود/سطح PIE، CFI، MTE، FORTIFY مؤثر در همه مسیرها، یا پیکربندی linker و compiler را به‌صورت کامل نتیجه گرفت. خروجی حاضر فقط flags و relocationهای گزارش‌شده را ثابت می‌کند.

### 4.2 ptrace و ضدتحلیل

[CONFIRMED] فقط در `armeabi-v7a/libmt4.so` یک undefined dynamic symbol برای `ptrace@LIBC` ثبت شده است: `native_analysis/armeabi-v7a_libmt4/dynamic_symbols.txt:172` و relocation آن در `readelf.txt:5391`. رشتهٔ `ptrace` نیز در `native_analysis/armeabi-v7a_libmt4/strings.txt:239` دیده می‌شود.

[INFERRED] این شواهد با احتمال وجود code path مرتبط با trace/debug detection در variant ARMv7 سازگار است، اما call site، آرگومان، شرط اجرا و اثر آن در runtime از این خروجی‌ها ثابت نیست. برای arm64 صرفاً نبودن این نماد در فهرست جست‌وجوشده گزارش شده و نبود کامل هر روش ضدتحلیل ادعا نمی‌شود.

[UNKNOWN] نمی‌توان گفت برنامه واقعاً چه زمانی `ptrace` را فراخوانی می‌کند، آیا ضد-Frida/ضد-debug فعال است، یا این نماد از کدام مسیر کتابخانه استفاده می‌شود؛ اجرای runtime یا disassembly هدفمند call graph انجام نشده است.

### 4.3 رمزنگاری، هویت و دادهٔ حساس

[CONFIRMED] در `libmt4.so` نماد JNI `BrokerSignature_generate` وجود دارد (`arm64-v8a_libmt4/dynamic_symbols.txt:655`؛ ARMv7: `:1341`). در Java-like نیز `BrokerSignature.smali:7` متد native `generate([B)[B` را اعلام می‌کند. `ContactDevSignature` نیز متد native `getSignature(J)[B` دارد.

[CONFIRMED] در رشته‌های `libmt4.so` عبارات `Certificate`، `Secured login required`، `One-time password required`، `accountsOTPPassword`، `networkAccountStorePassword` و پیام‌های تغییر password وجود دارد؛ نمونه: `arm64-v8a_libmt4/strings.txt:2240-3298` و مشابه ARMv7 در بازهٔ `2240-3254`.

[INFERRED] این رشته‌ها و APIها نشان‌دهندهٔ وجود قابلیت‌ها/مفاهیم نام‌گذاری‌شده برای signature، certificate و OTP/password هستند؛ آن‌ها الگوریتم، نحوهٔ نگهداری secret، pinning، یا تضمین end-to-end را ثابت نمی‌کنند.

[CONFIRMED] در لایه Java/Smali، `ChatUser` از `java.security.MessageDigest` استفاده می‌کند (`smali/net/metaquotes/metatrader4/types/ChatUser.smali:1162-1213`) و کدهای TLS/SSL شامل `SSLContext.getInstance("TLS")` در `smali/p7.smali:1659-1676` و handshake/`HostnameVerifier.verify` در `smali/s30.smali:4064-4113` هستند.

[INFERRED] وجود این APIها نشان می‌دهد بخشی از ارتباط Java از abstractionهای استاندارد TLS و digest استفاده می‌کند؛ اما از static grep نمی‌توان الگوریتم digest، trust anchor، pin set، نسخهٔ مؤثر TLS، یا اینکه این مسیر برای کدام endpoint است را قطعی کرد.

[UNKNOWN] هیچ نتیجه‌ای دربارهٔ plaintext بودن/نبودن ترافیک، اعتبارسنجی واقعی گواهی در محیط production، pinning، نشت token/password، یا کیفیت الگوریتم‌های native صادر نمی‌شود؛ این موارد نیازمند dynamic instrumentation، پیکربندی کامل و/یا آزمایش کنترل‌شده هستند.

## 5. شواهد manifest مرتبط با مرز و امنیت

[CONFIRMED] `source/resources/AndroidManifest.xml:80-84` application اصلی را `net.metaquotes.metatrader4.MT4Application` معرفی می‌کند، `android:allowBackup="false"` و `android:extractNativeLibs="false"` دارد. این‌ها شواهد تنظیم manifest هستند، نه آزمون رفتار runtime.

[CONFIRMED] manifest مجوزهای `INTERNET` و `ACCESS_NETWORK_STATE` را در `source/resources/AndroidManifest.xml:14-15` دارد؛ مجوزهای biometric/fingerprint نیز در خطوط 56-57 ثبت شده‌اند.

[UNKNOWN] در فایل manifest decoded مورد بررسی، attribute صریح `usesCleartextTraffic` یا `networkSecurityConfig` در جست‌وجوی انجام‌شده دیده نشد؛ این به‌تنهایی اثبات نمی‌کند cleartext مجاز یا ممنوع است، چون defaultهای Android، کتابخانه‌ها یا configuration دیگر می‌تواند مؤثر باشد.

## 6. شواهد مستقیم و فرمان‌های بازتولید

```bash
sha256sum /home/ubuntu/Downloads/metatrader4.apk
find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -name '*.so' -print0 \
  | sort -z | xargs -0 sha256sum

grep -RInE --include='*.smali' --include='*.java' \
  'loadLibrary|System;->load|System\.load' \
  /home/ubuntu/mt4_decompiled/smali \
  /home/ubuntu/mt4_decompiled/source/sources

grep -nE 'JNI_OnLoad|JNI_OnUnload|BrokerSignature|ptrace|GNU_RELRO|GNU_STACK|BIND_NOW|stack_chk' \
  /home/ubuntu/mt4_decompiled/native_analysis/*/{dynamic_symbols.txt,readelf.txt}
```

[CONFIRMED] خروجی‌های disassembly/dynamic symbols/readelf/strings در `/home/ubuntu/mt4_decompiled/native_analysis/{arm64-v8a_*,armeabi-v7a_*}/` موجودند. [UNKNOWN] این artefactها جایگزین source، symbol names کامل یا trace runtime نیستند.

## 7. محدودیت‌ها

[CONFIRMED] کتابخانه‌ها stripped و بهینه‌سازی‌شده‌اند؛ راهنمای موجود صریحاً بازیابی exact source names، comments، types، control-flow کامل و build files را ناممکن از APK تنها می‌داند: `native_analysis/README.md:3-7`.

[UNKNOWN] تحلیل حاضر شامل نصب/اجرای APK، emulator یا دستگاه واقعی، native debugger، Frida/ptrace observation، syscall trace، TLS interception، packet capture، fuzzing، بررسی signing certificate، یا مقایسهٔ نسخه‌های دیگر نیست.

[UNKNOWN] به علت نبود runtime، هیچ claim دربارهٔ endpoint، پورت، DNS، سرور broker، توالی login، response validation، failure mode واقعی یا منطق backend معتبر نیست.

## 8. Implications برای وب و سرویس‌های پیرامونی

[INFERRED] اگر وب‌سایت یا backend با این اپ تعامل دارد، باید قراردادهای native-facing مانند signature/device identifier، session/token و خطاهای login را به‌عنوان قراردادهای حساس و versioned در نظر بگیرد؛ نام‌های مشاهده‌شده در binary به‌تنهایی schema قابل اتکا نیستند.

[INFERRED] لایه وب نباید به client-side signature، device ID یا هر status گزارش‌شده از APK به‌عنوان تنها مرز اعتماد تکیه کند؛ احراز هویت، authorization، replay protection، rate limiting و اعتبارسنجی سمت سرور باید مستقل اعمال شوند. این توصیه از ماهیت قابل‌دستکاری کلاینت ناشی می‌شود و ادعای رفتار فعلی سرور نیست.

[INFERRED] هر API وبی که خطاهای native مانند OTP/password/certificate را نمایش می‌دهد باید از افشای جزئیات اضافی، token، stack trace یا نام داخلی کلاس/متد جلوگیری کند؛ وجود چنین رشته‌هایی در binary، خروجی واقعی UI یا server را اثبات نمی‌کند.

[UNKNOWN] هیچ endpoint، header، payload، الگوریتم signature، TTL توکن، یا mapping دقیق native-to-web از این بررسی استخراج نشده است و نباید برای پیاده‌سازی endpoint بر اساس حدس استفاده شود.

## 9. فهرست موارد نامشخص

1. [UNKNOWN] call graph واقعی `JNI_OnLoad` و registration احتمالی native methods.
2. [UNKNOWN] رفتار و آرگومان‌های `ptrace` در ARMv7 و وجود مسیر معادل در ARM64.
3. [UNKNOWN] الگوریتم‌ها و key management مربوط به `BrokerSignature`, `ContactDevSignature` و `ComplaintSignature`.
4. [UNKNOWN] trust store/pinning و نسخهٔ TLS مؤثر در هر مسیر شبکه.
5. [UNKNOWN] endpointها، پورت‌ها، DNS، backend protocol و منطق server.
6. [UNKNOWN] اینکه `networkAccountStorePassword` چگونه و کجا credential را ذخیره می‌کند.
7. [UNKNOWN] validation، bounds checking و ownership حافظه در JNI برای object/array/stringها.
8. [UNKNOWN] رفتار واقعی exported components و اینکه کدام ورودی خارجی به native boundary می‌رسد.
9. [UNKNOWN] اثر `allowBackup=false` و `extractNativeLibs=false` در دستگاه/نسخهٔ Android هدف، فراتر از ثبت manifest.

## جمع‌بندی

[CONFIRMED] APK شامل دو ABI و سه کتابخانهٔ native است؛ `libmt4.so` و `libchannels.so` مرزهای JNI گسترده و symbols آشکار دارند، و ELFها شواهدی از RELRO، NOW و stack protector نشان می‌دهند. [INFERRED] native layer بخش‌های مهم terminal/network/trading/chat و signature/device-related را پوشش می‌دهد. [UNKNOWN] رفتار runtime، امنیت واقعی TLS، endpointها و منطق سرور از فایل‌های موجود قابل تعیین نیستند؛ برای آن‌ها باید بررسی کنترل‌شدهٔ runtime و شواهد مستقل انجام شود.
