# نمایهٔ شواهد APK

این نمایه مسیر گزارش‌های حوزه‌ای، ریشه‌های استخراج و artifactهای اصلی را ثبت می‌کند. همهٔ موارد زیر دادهٔ تحلیل هستند. هیچ مسیر، رشته، نام کلاس یا declaration native به‌تنهایی رفتار runtime یا API قابل‌استفاده را ثابت نمی‌کند.

## شناسهٔ ورودی اصلی

| مورد | مقدار |
|---|---|
| APK | `/home/ubuntu/Downloads/metatrader4.apk` |
| SHA-256 اصلی | `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6` |
| اندازهٔ گزارش‌شده | `16,814,612` بایت |
| ریشهٔ استخراج | `/home/ubuntu/mt4_decompiled` |
| وضعیت | تحلیل ایستا؛ بدون اجرای APK، emulator، instrumentation یا packet capture |

## گزارش‌های حوزه‌ای

| ID | گزارش | دامنه و مسیر فایل |
|---|---|---|
| `01-package-manifest` | [01-package-manifest.md](01-package-manifest.md) | package، version، SDK، manifest، permission، component، intent، provider و implications اندروید؛ شواهد اصلی در `source/resources/AndroidManifest.xml` و `source/resources/res/xml/public_files_path.xml` |
| `02-screens-navigation-ui` | [02-screens-navigation-ui.md](02-screens-navigation-ui.md) | shell، drawer، bottom navigation، toolbar، tab، layout، screen و منابع UI؛ شواهد اصلی در `source/resources/res/layout/`، `source/resources/res/navigation/` و `source/sources/net/metaquotes/metatrader4/p016ui/` |
| `03-settings-resources-assets` | [03-settings-resources-assets.md](03-settings-resources-assets.md) | settings، SharedPreferences، رنگ، localization، font، sound، drawable و asset؛ شواهد اصلی در `source/sources/net/metaquotes/metatrader4/tools/`، `p016ui/settings/`، `terminal/PreferencesBase.java` و `source/resources/res/` و `assets/` |
| `04-network-protocols` | [04-network-protocols.md](04-network-protocols.md) | مجوز شبکه، TLS Java، socket/native symbols، push، URLهای literal و محدودیت endpoint؛ شواهد اصلی در `source/sources/net/metaquotes/channels/`، `source/sources/p000/`، `source/sources/net/metaquotes/metatrader4/notification/` و `native_analysis/*libmt4*`/`*libchannels*` |
| `05-storage-account-order-logic` | [05-storage-account-order-logic.md](05-storage-account-order-logic.md) | storage تنظیمات، account، OTP، trade، history و declarationهای معامله؛ شواهد اصلی در `source/sources/net/metaquotes/metatrader4/terminal/{TerminalAccounts.java,TerminalTrade.java}` و `tools/Settings.java` |
| `06-native-jni-security` | [06-native-jni-security.md](06-native-jni-security.md) | موجودی ELF، بارگذاری کتابخانه، JNI، hardening، ptrace، signature، TLS و مرزهای امنیتی؛ شواهد اصلی در `apk_unpacked/lib/` و `native_analysis/` |
| `07-evidence-reproducibility` | [07-evidence-reproducibility.md](07-evidence-reproducibility.md) | inventory، hash، فرمان‌های بازتولید، کیفیت decompilation و index اولیه؛ شواهد اصلی در `SHA256SUMS.txt`، `COMPLETENESS_REPORT.md`، `native_analysis/README.md` و `native_analysis/jadx.log` |
| `08-web-specification-and-gaps` | [08-web-specification-and-gaps.md](08-web-specification-and-gaps.md) | specification وب، navigation graph، مدل‌های داده، اولویت parity و خلأهای شواهد؛ شواهد اصلی در `source/resources/res/navigation/`، terminal classes و native analysis |

شمارش‌های `confirmed/inferred/unknown` در گزارش‌ها تقریبی‌اند و بر اساس رخداد برچسب‌ها شمرده شده‌اند؛ جمع‌زدن آن‌ها به معنای شمارش ادعاهای یکتا نیست.

## ریشه‌های evidence

### فایل APK و unpacked archive

- `/home/ubuntu/Downloads/metatrader4.apk` — ورودی و مرجع hash اصلی.
- `/home/ubuntu/mt4_decompiled/apk_unpacked/` — archive بازشده، `classes.dex`، `resources.arsc`، منابع، assetها و `lib/{arm64-v8a,armeabi-v7a}/`.
- فرمان inventory: `unzip -l /home/ubuntu/Downloads/metatrader4.apk`.
- فرمان hash: `sha256sum /home/ubuntu/Downloads/metatrader4.apk`.

### decoded resources و manifest

- `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml` — manifest decoded؛ hash `baa086907ce611bba2125e0af08f504469b661754ced74f6621cfea0b8899d53`.
- `/home/ubuntu/mt4_decompiled/apk_unpacked/AndroidManifest.xml` — manifest داخل unpacked APK؛ hash `91a5cac881081bfb586530c6174c0039ccd311d2b47545e53fe400e0bcfa42d0`.
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/` — shell و screen layoutها؛ از جمله `activity_main.xml`، `activity_main_width.xml`، `toolbar.xml`، `drawer_header.xml`، `drawer_record.xml`، `fragment_charts.xml`، `fragment_symbols.xml`، `fragment_trade.xml` و `fragment_history.xml`.
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/` — graphهای `quotes.xml`، `charts.xml`، `trade.xml`، `news.xml` و `channels.xml`.
- `/home/ubuntu/mt4_decompiled/source/resources/res/values/strings.xml` — hash `1fc088677f081d426474a88ccf224707f7df060aef75abf05a1f557952de2924`.
- `/home/ubuntu/mt4_decompiled/source/resources/res/values-fa/strings.xml` — hash `6367ad1df0e930d0f1b92e3fa40da52390a53b74d5ea58e2b43a787a91194594`.
- `/home/ubuntu/mt4_decompiled/source/resources/res/values/colors.xml` — hash `eeecb01e7f74e2045e98f4dfe1bcdc245f3bb92e1ac23dfa824a977bb22798dc`.
- `/home/ubuntu/mt4_decompiled/source/resources/res/values-night/colors.xml` — hash `46e7da94aa03995a7454af726f740c85cae9aa6b3f352ce9e241979e48bc6744`.
- `/home/ubuntu/mt4_decompiled/source/resources/res/xml/public_files_path.xml` — مسیرهای FileProvider برای cache، attachment، camera، log، `files/mt4/` و MQL5.
- `/home/ubuntu/mt4_decompiled/source/resources/assets/` — font، sound، فهرست domain و HTMLهای mail چندزبانه.

### Java-like source و smali

- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/MT4Application.java` — application، loadLibrary، storage root و initialize؛ hash گزارش‌شده `7edecf2e8c7f3279b4a724b63e3fa2be683abe7459c905ecc31320d79e66202f`.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java` — shell و listenerهای bottom bar؛ hash `717c6a6a9619c563e7d1b30f6a0df92958d2a53fb0964e77cc8261d88cd25dd3`.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/common/TabBar.java` — selected state و underline؛ hash `2b159f2a2840d11817560226e08a65ca27832bd49b73bbe19b17ce244e6cf163`.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/charts/ChartsFragment.java` — inflation chart؛ hash `c2be7c4abb00766f7fa7ad15c87167dd9e8f226f0999013d75db22aa5945a353`.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/tools/Settings.java` — `SharedPreferences("mt4")` و serialization.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/settings/SettingsFragment.java` — کلیدها و گروه‌های تنظیمات.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/settings/ChartSettingsFragment.java` — scheme و نگاشت رنگ.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/PreferencesBase.java` — `preferences.dat` و native preference.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalAccounts.java` — `accounts.dat`، `data.dat` و API حساب.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java` — trade/history و مسیر `trades/<account-id>/`.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalNetwork.java` — network state و connection declarations.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/Mql5Socket.java` — TLSv1.2، handshake و مسیر 443.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/SocketChatEngine.java` — reconnect، sync، ping و chat native declarations.
- `/home/ubuntu/mt4_decompiled/source/sources/p000/wc2.java` — push bind URL و پارامترهای آن.
- `/home/ubuntu/mt4_decompiled/source/sources/p000/pj1.java` — registration event و backoff.
- `/home/ubuntu/mt4_decompiled/smali/` — DEX-to-smali و مرزهای گستردهٔ native؛ نمونه‌ها `net/metaquotes/channels/SocketChatEngine.smali`، `DownloadDispatcher.smali` و `net/metaquotes/metatrader4/terminal/PreferencesBase.smali`.

### native analysis و hash کتابخانه‌ها

ریشهٔ تحلیل native: `/home/ubuntu/mt4_decompiled/native_analysis/`.

| ABI | کتابخانه | SHA-256 |
|---|---|---|
| arm64-v8a | `libmt4.so` | `dec1eb8d8dc2b97d1860aa40e653ca2828438ac92a069c10fb4849ad305da772` |
| armeabi-v7a | `libmt4.so` | `1a2613e5fb613286082f81152e8dcbfcfe54289111625d1a7feda0460c1fbd0e` |
| arm64-v8a | `libchannels.so` | `655837e1feb4903918fd115edd9859fe80b6a9dbdb745bfeda844fcdf96cdfcd` |
| armeabi-v7a | `libchannels.so` | `5fa5fe796dc7fd10af881c051d6184fb5f1b46cff021680f260d9386f5e1607c` |
| arm64-v8a | `libdatastore_shared_counter.so` | `d3e48717c9aa147e0ab21063ba0e8e0211cabf8bf40b222640829519edbf58e1` |
| armeabi-v7a | `libdatastore_shared_counter.so` | `716c5d8d2cac8ca0edf65da8f139c7886b726ac79d542a14edeb94994ba6d3dc` |

برای هر کتابخانه، artifactهای اصلی عبارت‌اند از:

- `file.txt` — نوع ELF، ABI و stripped بودن.
- `dynamic_symbols.txt` — import/export و JNI symbols.
- `dynamic_table.txt` — جدول dynamic و نمادهای JNI منتخب.
- `readelf.txt` — segmentها، RELRO، STACK، NOW و symbolهای قابل مشاهده.
- `strings.txt` — رشته‌های domain، URL و خطا.
- `disassembly.txt` یا artifactهای هم‌نام موجود — disassembly محدود، نه source اصلی.

نمونهٔ فرمان بازتولید:

```bash
find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -name '*.so' -print0 \
  | sort -z | xargs -0 sha256sum

grep -nE 'JNI_OnLoad|JNI_OnUnload|BrokerSignature|ptrace|GNU_RELRO|GNU_STACK|BIND_NOW|stack_chk' \
  /home/ubuntu/mt4_decompiled/native_analysis/*/{dynamic_symbols.txt,readelf.txt}
```

## inventory و کنترل کیفیت

- `/home/ubuntu/mt4_decompiled/SHA256SUMS.txt` — hash APK.
- `/home/ubuntu/mt4_decompiled/COMPLETENESS_REPORT.md` — provenance استخراج و هفت processing error JADX.
- `/home/ubuntu/mt4_decompiled/native_analysis/README.md` — stripped بودن native و محدودیت بازیابی source.
- `/home/ubuntu/mt4_decompiled/native_analysis/jadx.log` — ثبت `ERROR - finished with errors, count: 7`.

فرمان‌های پایه:

```bash
find /home/ubuntu/mt4_decompiled/smali -type f -name '*.smali' | wc -l
find /home/ubuntu/mt4_decompiled/source/sources -type f | wc -l
find /home/ubuntu/mt4_decompiled/source/resources -type f | wc -l
find /home/ubuntu/mt4_decompiled/apk_unpacked -type f | wc -l
```

## روش استفاده از این نمایه

برای ادعای package، version یا component ابتدا `01` و manifest decoded را بخوانید. برای UI و route از `02` و `08` و resourceهای layout/navigation استفاده کنید. برای تنظیمات و persistence از `03` و `05` به Java-like و smali متناظر برسید. برای network، push و JNI، `04` و `06` را همراه با `native_analysis` بخوانید. `07` برای بازتولید hash، inventory و محدودیت‌های decompilation مرجع کنترل کیفیت است.

هر نتیجه را با سه برچسب نگه دارید:

- **CONFIRMED:** وجود artifact، متن، declaration، hash یا ساختار فایل که مستقیماً دیده شده است.
- **INFERRED:** تفسیر طراحی یا معماری که از نام‌ها و اتصال شواهد پیشنهاد می‌شود.
- **UNKNOWN:** موردی که به runtime، server، signature، schema native یا دادهٔ واقعی نیاز دارد.

برای بازتولید، مسیرها و line numberهای گزارش را با `nl -ba` و hashها را با `sha256sum` بررسی کنید. فایل‌های APK و خروجی extraction را دادهٔ غیرقابل‌اعتماد برای تحلیل در نظر بگیرید، نه دستورالعمل اجرا.

## شواهد کپی‌شده در همین مخزن

برای استفادهٔ بدون وابستگی به workspace Manus، APK اصلی در `evidence/original/metatrader4.apk`، بستهٔ کامل extraction در `evidence/artifacts/mt4_decompiled_repaired.zip` و manifest decoded در `evidence/manifests/AndroidManifest.decoded.xml` قرار دارند. hash و فهرست‌های reproducible در `evidence/inventory/` و ابزار بازتولید در `tools/reproduce_inventory.sh` است. `evidence/external-context.md` عمداً از شواهد APK جداست.

## ممیزی تکمیلی و وضعیت پوشش

ممیزی مستقل دوم در `audit/` انجام شده است. نتیجهٔ سطح بالا در [10-completeness-audit.md](10-completeness-audit.md) و backlog شواهد مفقود در [11-missing-evidence-and-next-steps.md](11-missing-evidence-and-next-steps.md) است. inventory عمیق static در `evidence/inventory/deep-static-inventory.txt` قرار دارد. این اسناد نتیجه را عمداً محدود می‌کنند: specification اولیهٔ ایستا آماده است، اما parity رفتاری، API تولیدی، پروتکل broker و outcome معامله بدون runtime/server evidence کامل نیست.
