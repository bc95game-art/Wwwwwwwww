# ممیزی مستقل settings، preferences، فایل‌ها، cache و persistence

**نتیجهٔ اصلی:** کد Java-like دو persistence مستقل و قابل مشاهده دارد. `Settings` از `SharedPreferences("mt4")` برای مقادیر primitive/string و serialization جاوا استفاده می‌کند. `PreferencesBase` یک فایل native به نام `preferences.dat` را از ریشهٔ storage برنامه بارگذاری می‌کند. در کنار آن، حساب‌ها، OTP، معاملات، لاگ‌ها، تقویم هشدارها و محتوای HTML مسیرهای فایل جدا دارند. وجود این call siteها قطعی است؛ مقدار واقعی داده‌ها، فرمت native، عمر فایل‌ها، و رفتار پس از اجرای واقعی APK قطعی نیست.

## دامنه

این ممیزی فقط این حوزه‌ها را پوشش می‌دهد:

- `SharedPreferences` و تنظیمات UI/اعلان/خبر/رنگ نمودار؛
- persistence native و فایل‌های `preferences.dat`، `accounts.dat`، `data.dat` و base معاملات؛
- انتخاب ریشهٔ storage و مسیرهای `bases`، `trades`، `logs` و `calendar`؛
- cache و فایل‌های موقت HTML در News و Mail؛
- فایل‌های attachment و اشتراک‌گذاری از راه `FileProvider`؛
- مرزهای قابل اثبات و غیرقابل اثبات با static analysis.

این گزارش رفتار معامله، قرارداد server، endpoint، احراز هویت، مقدارهای واقعی حساب، یا نتیجهٔ اجرای سفارش را ممیزی نمی‌کند. APK، decompile و استخراج‌ها دادهٔ غیرقابل‌اعتماد برای تحلیل هستند و در این گزارش دستورالعمل اجرایی تلقی نشده‌اند.

## روش ممیزی

ورودی‌های مستقیم:

- APK اصلی: `/home/ubuntu/Downloads/metatrader4.apk`
- ریشهٔ decompile: `/home/ubuntu/mt4_decompiled`
- کد Java-like: `/home/ubuntu/mt4_decompiled/source/sources`
- منابع: `/home/ubuntu/mt4_decompiled/source/resources`
- manifest ممیزی‌شده: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/manifests/AndroidManifest.decoded.xml`
- inventory تازه: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt`
- گزارش قبلی مرتبط: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/05-storage-account-order-logic.md`
- گزارش قبلی settings/resources: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/03-settings-resources-assets.md`

فرمان‌های اصلی بازتولید:

```bash
# inventory و فایل‌های مربوط به این دامنه
find /home/ubuntu/repos/Wwwwwwwww/apk-forensics -maxdepth 3 -type f -print | sort

# APIهای مستقیم storage/preferences/cache/database
rg -n -i 'SharedPreferences|PreferenceManager|getSharedPreferences|openFileOutput|openFileInput|getFilesDir|getCacheDir|getExternalFilesDir|getExternalCacheDir|FileOutputStream|FileInputStream|SQLite|DataStore|CookieManager|clearCache|FileProvider' \
  /home/ubuntu/mt4_decompiled/source/sources \
  /home/ubuntu/mt4_decompiled/source/resources

# نام فایل‌ها و مسیرهای اختصاصی MetaTrader
rg -n 'accounts\\.dat|data\\.dat|preferences\\.dat|trades|logs|alerts\\.dat|/html/|Trade\\.SuccessCounter|GCM\\.UID' \
  /home/ubuntu/mt4_decompiled/source/sources \
  /home/ubuntu/mt4_decompiled/source/resources/res
```

این بررسی static بود. APK روی emulator/device اجرا نشد، sandbox runtime خوانده نشد، مقدار preference مشاهده نشد، و network capture انجام نشد.

## یافته‌های جدید قطعی

### ۱. دو لایهٔ preference باید از هم جدا شوند

**CONFIRMED:** `net.metaquotes.metatrader4.tools.Settings.m6697f()` به‌صورت مستقیم `context.getSharedPreferences("mt4", 0)` را برمی‌گرداند. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/tools/Settings.java:78-84`، متد `m6697f()`.

**CONFIRMED:** `Settings` getterهای boolean، int، long و String دارد و setterهای متناظر را با `SharedPreferences.Editor.commit()` ذخیره می‌کند. شواهد: همان فایل، `m6692a` تا `m6698g` در خطوط `23-89` و `m6701j` تا `m6705n` در خطوط `114-163`.

**CONFIRMED:** `Settings.m6700i(Serializable)` با `ObjectOutputStream` serialize می‌کند و خروجی را Base64 می‌کند؛ `m6699h(String)` همان مقدار را با `Base64.decode` و `ObjectInputStream` می‌خواند. شواهد: `Settings.java:93-106`.

**CONFIRMED:** `Settings.f12913a` در `MT4Application.onCreate()` با `getApplicationContext()` مقداردهی می‌شود. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/MT4Application.java:130-132`.

**CONFIRMED:** یک persistence دوم در `PreferencesBase.m6657a()` وجود دارد. این متد singleton می‌سازد، `fr2.m4649u()` را می‌گیرد، جزء `preferences` را اضافه می‌کند و سپس `/preferences.dat` را به native `preferencesLoad(String)` می‌دهد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/PreferencesBase.java:16-31`، به‌ویژه `m6657a()` در خطوط `16-31`.

**CONFIRMED:** API native `PreferencesBase` شامل `getBoolean`، `getLong`، `getString`، `putBoolean`، `putLong`، `putString`، `preferencesLoad` و `preferencesBaseShutdown` است. شواهد: `PreferencesBase.java:34-48`.

**INFERRED:** `preferences.dat` به احتمال زیاد preferenceهای native ترمینال را نگه می‌دارد، اما نام کلیدها، schema، encoding و ارتباط هر کلید با UI از declarationها معلوم نیست. نام کلاس و متد مسیر را نشان می‌دهد؛ بدنهٔ واقعی در native است.

**UNKNOWN:** نمی‌توان از static evidence گفت `preferences.dat` رمزنگاری می‌شود، با `SharedPreferences("mt4")` همگام است، backup می‌شود، یا پس از crash به‌صورت اتمیک recover می‌شود.

### ۲. انتخاب ریشهٔ فایل در application با شواهد مستقیم مشخص است

**CONFIRMED:** `MT4Application.onCreate()` ابتدا `getFilesDir()` و `getExternalFilesDir(null)` را می‌گیرد. اگر external directory موجود، directory و قابل‌نوشتن باشد، `fr2.f8335z` به external files directory اشاره می‌کند؛ در غیر این صورت `getFilesDir()` انتخاب می‌شود. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/MT4Application.java:119-129`.

**CONFIRMED:** `fr2.m4620A(Context)` مستقل از انتخاب `fr2.f8335z`، `context.getFilesDir().getAbsolutePath() + "/"` را می‌سازد و وجود/ساخت موفق و directory بودن آن را بررسی می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/p000/fr2.java:123-135`.

**CONFIRMED:** `fr2.m4649u()` فقط در صورت non-null بودن `fr2.f8335z` یک `StringBuilder` از همان File می‌سازد. شواهد: `fr2.java:646-653`.

**INFERRED:** دو مسیر مبنا در کد وجود دارد: بعضی initializerهای account از `m4620A(context)` و در نتیجه internal `getFilesDir()` استفاده می‌کنند؛ مسیرهای ساخته‌شده از `m4649u()` به `fr2.f8335z` وابسته‌اند. بنابراین گزارش قبلی که همهٔ داده‌های native را یکسان به یک root نسبت می‌داد، بیش از حد کلی است.

**UNKNOWN:** در اجرای واقعی و روی نسخهٔ Android مشخص نیست external files directory واقعاً انتخاب می‌شود یا نه، و آیا اختلاف این دو root باعث پراکندگی داده بین account و trade می‌شود.

### ۳. حساب، OTP و معامله مسیرهای جدا دارند، اما فرمتشان مشاهده نشده است

**CONFIRMED:** `TerminalAccounts.mo6658l(Context)` پس از `fr2.m4620A(context)`، مسیر `accounts.dat` را به `accountsBaseInitialize` و مسیر `data.dat` را به `accountsOTPInitialize` می‌دهد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalAccounts.java:62-70`.

**INFERRED:** `data.dat` با OTP مرتبط است، چون مستقیماً به `accountsOTPInitialize` داده می‌شود. این نام‌گذاری فرمت، encryption یا محتوای واقعی فایل را ثابت نمی‌کند.

**CONFIRMED:** `TerminalTrade.mo6665h(long,String)` مسیر `bases/<server>/trades/<account-id>/` را با `fr2.m4647r(str, "trades")` و `fr2.m4630a(..., Long.toString(j))` می‌سازد و آن را به native `loadBase(String)` می‌دهد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java:30-43` و `/home/ubuntu/mt4_decompiled/source/sources/p000/fr2.java:614-620`.

**CONFIRMED:** `TerminalTrade.mo6666i(boolean)` `saveBase()` را اجرا می‌کند و در صورت true بودن آرگومان، `closeBase()` را نیز اجرا می‌کند. `mo6676s()` نیز `selectedSave()` و سپس `saveBase()` را اجرا می‌کند. شواهد: `TerminalTrade.java:45-53` و `78-82`.

**CONFIRMED:** هنگام حذف account، همین مسیر trade ساخته می‌شود و `fr2.m4644o(new File(path))` آن را به‌صورت recursive حذف می‌کند. شواهد: `TerminalTrade.java:57-74` و `fr2.java:580-598`.

**CONFIRMED:** `fr2.m4647r` فقط وقتی path root، رشتهٔ server و رشتهٔ kind از `m4630a` عبور کنند، `bases/<server>/<kind>/` را می‌سازد. شواهد: `fr2.java:613-620`.

**INFERRED:** وجود validation پیش از ساخت path نشان می‌دهد برنامه تلاش می‌کند جزءهای مسیر را محدود کند. نوع validation، امکان collision، canonicalization و مقاومت در برابر path traversal از این call site به‌تنهایی معلوم نیست.

**UNKNOWN:** schema، compression، encryption، lock، migration، recovery و قابل‌بازسازی‌بودن `accounts.dat`، `data.dat` و base معاملات از Java-like code قابل تعیین نیست؛ پیاده‌سازی در `libmt4.so` native است.

### ۴. cache HTML و WebView بیش از آنچه در گزارش قبلی آمده، مشخص است

**CONFIRMED:** `NewsFragment.m6825t0(Context)` مسیر `context.getCacheDir().getPath() + "/html/"` را می‌سازد، `File.deleteOnExit()` را ثبت می‌کند و با `exists()` یا `mkdir()` آن را آماده می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/news/fragments/NewsFragment.java:117-130`.

**CONFIRMED:** News برای محتوای HTML و متن، قبل از `loadDataWithBaseURL`، `WebView.clearCache(true)` را فراخوانی می‌کند و base URL را روی `file://` مسیر cache قرار می‌دهد. شواهد: `NewsFragment.java:340-378` و `517-529`، متدهای `m6827v0` و `m6829x0`.

**CONFIRMED:** `MailFragment.m6818t0(FragmentActivity)` همان الگو را با `getCacheDir() + "/html/"`، `deleteOnExit()` و `mkdir()` دارد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/mail/MailFragment.java:91-103`.

**CONFIRMED:** Mail محتوا را از native `mailViewGetText(long)` می‌گیرد و در صورت وجود placeholderهایی مانند `#LOGIN#`، `#BALANCE#`، `#EQUITY#` و `#MARGIN#` آن‌ها را با `AccountRecord` و `TradeInfoRecord` جایگزین می‌کند. شواهد: `MailFragment.java:260-315` و `320-505`.

**INFERRED:** cache مسیر HTML برای رندر محلی News/Mail است، نه evidence یک cache دائمی یا database مستقل. `deleteOnExit()` و `clearCache(true)` نشان‌دهندهٔ تلاش برای پاک‌سازی در برخی مسیرها هستند، اما زمان واقعی پاک شدن در Android تضمین نشده است.

**UNKNOWN:** عمر واقعی فایل‌های `/cache/html/`، تأثیر process kill، رفتار `deleteOnExit()` در Android، و اینکه WebView چه فایل‌های دیگری در cache داخلی خود می‌سازد، با static analysis اثبات نمی‌شود.

### ۵. FileProvider و staging فایل‌های قابل اشتراک قبلاً کم‌پوشش بوده است

**CONFIRMED:** manifest یک `androidx.core.content.FileProvider` غیرقابل export با authority `net.metaquotes.metatrader4` و `grantUriPermissions="true"` ثبت می‌کند. شواهد: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/manifests/AndroidManifest.decoded.xml:171-179`.

**CONFIRMED:** `res/xml/public_files_path.xml` برای FileProvider مسیرهای `cache/attaches/`، `cache/chat_attaches/`، `cache/camera/`، `cache/logs/`، `files/mt4/` و `Download/MQL5` در external/internal path را تعریف می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/xml/public_files_path.xml:1-24`.

**CONFIRMED:** `SendDescriptionFragment` اگر فایل journal خارج از root انتخاب‌شده باشد، آن را به مسیر متناظر زیر `getCacheDir()` تبدیل می‌کند؛ سپس فایل را با `mkdirs()`، delete و stream copy در staging قرار می‌دهد و `FileProvider.m515c(...)` را به‌عنوان `Intent.EXTRA_STREAM` می‌فرستد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/journal/SendDescriptionFragment.java:161-188`.

**CONFIRMED:** همان متد journal را flush می‌کند و با `Intent.ACTION_SEND` به `mobile@metaquotes.net`، subject، متن توضیح و stream attachment یک chooser می‌سازد. شواهد: `SendDescriptionFragment.java:161-205`.

**INFERRED:** فایل journal ممکن است هنگام share از storage اصلی به cache staging کپی شود و URI موقت با grant به مقصد داده شود. این شواهد ارسال موفق ایمیل، پاک‌شدن staging، یا دریافت توسط مقصد را ثابت نمی‌کند.

**UNKNOWN:** سیاست retention برای فایل‌های `attaches`، `chat_attaches`، `camera` و `logs`، گیرندهٔ واقعی URI، و پاک‌سازی پس از share runtime مشاهده نشده است.

### ۶. manifest دربارهٔ backup و permission فقط محدودیت‌های بسته‌بندی را ثابت می‌کند

**CONFIRMED:** application در manifest `android:allowBackup="false"` دارد. شواهد: `AndroidManifest.decoded.xml:76-87`.

**CONFIRMED:** permissionهای external storage با `maxSdkVersion="32"` تعریف شده‌اند و application `requestLegacyExternalStorage="true"` دارد. شواهد: `AndroidManifest.decoded.xml:21-23` و `76-87`.

**INFERRED:** تنظیم `allowBackup=false` نشان می‌دهد application backup framework را در manifest غیرفعال اعلام کرده است. این موضوع به‌تنهایی ثابت نمی‌کند همهٔ فایل‌ها، credentialها یا داده‌های device-level خارج از backupهای Android قرار می‌گیرند.

**UNKNOWN:** نتیجهٔ واقعی backup/restore در هر vendor، Android release، cloud service و ابزار forensic بدون اجرای device-level قابل اثبات نیست.

## کمبودهای گزارش‌های قبلی

گزارش `/05-storage-account-order-logic.md` وجود `SharedPreferences("mt4")` و account/trade files را ثبت کرده بود، اما برای این ممیزی این کمبودها داشت:

1. **CONFIRMED:** `PreferencesBase` و `preferences.dat` در آن گزارش storage account/trade دیده نشده بود و باید به‌عنوان persistence مستقل اضافه شود.
2. **CONFIRMED:** cache HTML در `NewsFragment` و `MailFragment`، `WebView.clearCache(true)` و `deleteOnExit()` در گزارش قبلی پوشش داده نشده بود.
3. **CONFIRMED:** manifest `allowBackup=false` و XML مسیرهای FileProvider در گزارش قبلی به‌صورت مستقل تحلیل نشده بود.
4. **CONFIRMED:** staging و copy فایل journal به cache قبل از `FileProvider` در `SendDescriptionFragment` از قلم افتاده بود.
5. **INFERRED:** عبارت «دو لایهٔ ذخیره‌سازی» در گزارش قبلی برای account/trade بیش از حد فشرده بود، چون لایهٔ native preference، SharedPreferences و cacheهای WebView را از هم جدا نکرده بود.
6. **INFERRED:** عبارت کلی دربارهٔ «مسیر پایهٔ آن در runtime از storage اپ ساخته می‌شود» باید به تفاوت `m4620A(context)` و `m4649u()/fr2.f8335z` اصلاح شود.
7. **UNKNOWN:** گزارش قبلی دربارهٔ رمزنگاری یا حفاظت credentialها محتاط بود، اما باید صریحاً اضافه کند که هیچ مسیر `Android Keystore` یا API رمزنگاریِ مرتبط با این فایل‌ها در شواهد این ممیزی اثبات نشده است؛ نبودن call site، نبودن استفاده در native را ثابت نمی‌کند.
8. **UNKNOWN:** وجود `SQLiteDatabase` و Room در inventory و dependencyها نباید به‌عنوان database اصلی حساب/معامله گزارش شود؛ call siteهای دیده‌شده عمدتاً کتابخانه‌ها و telemetry هستند. database اصلی native از Java declaration قابل تعیین نیست.

## اصلاحات لازم در ادعاهای قبلی

- **اصلاح ۱ — سطح CONFIRMED:** فقط این ادعا قطعی است: `Settings` از `SharedPreferences("mt4")` استفاده می‌کند و `PreferencesBase` مسیر `preferences.dat` را به native load می‌دهد. ادعای همگام‌بودن این دو منبع باید حذف یا UNKNOWN شود.
- **اصلاح ۲ — سطح INFERRED:** `accounts.dat` را «فایل credential» ننامید. call site فقط initializer حساب را نشان می‌دهد و محتوای credential، token و encryption ناشناخته است.
- **اصلاح ۳ — سطح INFERRED:** `Trade.SuccessCounter` را «شمارندهٔ معاملات موفق server» ننامید. تنها شواهد قطعی، افزایش آن در `tradeDealsCounter(0)` است: `TerminalTrade.java:23-28`. تعریف `i==0` در native caller و معنای موفقیت UNKNOWN است.
- **اصلاح ۴ — سطح CONFIRMED/UNKNOWN:** `clearCache(true)` فراخوانی می‌شود؛ پاک‌سازی کامل همهٔ WebView data و فایل‌های HTML در disk قطعی نیست.
- **اصلاح ۵ — سطح CONFIRMED/UNKNOWN:** `allowBackup=false` در manifest قطعی است؛ عدم بازیابی داده در همهٔ سازوکارهای backup و vendorها UNKNOWN است.
- **اصلاح ۶ — سطح INFERRED:** `bases/<server>/<kind>` مسیر منطقی ساخته‌شده در Java است؛ وجود نهایی directory، نام canonical روی filesystem و موفقیت write فقط با runtime قابل تأیید است.
- **اصلاح ۷ — سطح UNKNOWN:** از `FileProvider` و `EXTRA_STREAM` نمی‌توان ارسال موفق attachment یا share با مقصد خاص را نتیجه گرفت.

## محدودیت‌های غیرقابل‌رفع با static analysis

**UNKNOWN:** مقدار فعلی و مقدار پس از restart همهٔ کلیدهای `SharedPreferences("mt4")` مشخص نیست.

**UNKNOWN:** فرمت، schema، encryption، key management، atomicity و recovery برای `preferences.dat`، `accounts.dat`، `data.dat` و base معاملات مشخص نیست؛ بدنهٔ native در `libmt4.so` است.

**UNKNOWN:** انتخاب واقعی internal یا external files directory روی device، permissionهای اعطاشده، رفتار scoped storage و تفاوت vendorها مشخص نیست.

**UNKNOWN:** آیا `deleteOnExit()` در Android process lifecycle مورد انتظار را اجرا می‌کند، و آیا فایل HTML پس از crash باقی می‌ماند، مشخص نیست.

**UNKNOWN:** اندازه، تعداد، محتوای واقعی و retention فایل‌های cache، logs، attachments و WebView database مشخص نیست.

**UNKNOWN:** اجرای واقعی `preferencesBaseShutdown()`، `saveBase()`، `closeBase()`، lockها و ترتیب persistence در pause/stop/crash مشخص نیست.

**UNKNOWN:** موفقیت share، مصرف URI در mail client، پاک‌شدن staging و نشت داده از attachmentها بدون runtime و تست receiver مشخص نیست.

**UNKNOWN:** backup/restore واقعی، مهاجرت نسخه‌ای، multi-process consistency و recovery پس از قطع برق یا kill process مشخص نیست.

**UNKNOWN:** رفتار server، sync بین دستگاه‌ها، account login، OTP validation، order submission و نتیجهٔ معامله خارج از این ممیزی است و از فایل‌ها استنتاج نمی‌شود.

## پیشنهاد مرحلهٔ بعدی

مرحلهٔ بعد باید روی یک emulator/device ایزوله و بدون حساب واقعی انجام شود. ابتدا APK با hash ثبت‌شده نصب شود و قبل از هر سناریو snapshot گرفته شود. سپس این سناریوها با `adb shell run-as net.metaquotes.metatrader4` یا ابزار معادل مجاز اجرا و بعد از هر گام از sandbox برنامه inventory گرفته شود:

1. cold start و restart برای مقایسهٔ `shared_prefs`، `files`، `cache` و `databases`؛
2. تغییر چند setting، تغییر chart color و بررسی XML preference با قبل/بعد؛
3. فعال‌سازی مسیرهای News/Mail و ثبت ایجاد/حذف `cache/html`؛
4. ایجاد دادهٔ آزمایشی account/trade فقط با backend آزمایشگاهی و بررسی فایل‌های `accounts.dat`، `data.dat`، `preferences.dat` و `bases`؛
5. حذف account و مقایسهٔ recursive deletion مسیر trade؛
6. ارسال journal/attachment به receiver آزمایشی و بررسی grant URI و باقی‌ماندن staging؛
7. kill process، reboot، کمبود فضا و restore snapshot برای بررسی persistence و recovery؛
8. در صورت مجاز بودن، trace سطح فایل و native با Frida/strace روی build آزمایشی، بدون استخراج یا استفاده از credential واقعی.

خروجی این مرحله باید شامل مسیر absolute واقعی، timestamp قبل/بعد، hash فایل‌های ایجادشده، نتیجهٔ هر سناریو و تفکیک دادهٔ محلی از پاسخ server باشد. تا آن زمان، فرمت و امنیت فایل‌های native و رفتار واقعی persistence UNKNOWN باقی می‌ماند.

## جدول خلاصهٔ شواهد

| موضوع | سطح | شواهد مستقیم |
|---|---|---|
| `SharedPreferences("mt4")` | CONFIRMED | `Settings.java:78-84` |
| primitive/string و `commit()` | CONFIRMED | `Settings.java:23-37,114-163` |
| Java serialization و Base64 | CONFIRMED | `Settings.java:93-106` |
| `preferences.dat` و native preference API | CONFIRMED | `PreferencesBase.java:16-48` |
| root انتخابی external/internal | CONFIRMED | `MT4Application.java:119-129` |
| root internal در `m4620A` | CONFIRMED | `fr2.java:123-135` |
| `accounts.dat` و `data.dat` initializer | CONFIRMED | `TerminalAccounts.java:62-70` |
| trade `loadBase/saveBase/closeBase` | CONFIRMED | `TerminalTrade.java:30-82` |
| مسیر `bases/<server>/trades/<account>` | CONFIRMED | `TerminalTrade.java:36-42`; `fr2.java:614-620` |
| cache HTML News | CONFIRMED | `NewsFragment.java:117-130,340-378` |
| cache HTML Mail | CONFIRMED | `MailFragment.java:91-103` |
| FileProvider roots | CONFIRMED | `public_files_path.xml:2-24` |
| journal staging به cache و URI share | CONFIRMED | `SendDescriptionFragment.java:161-188` |
| `allowBackup=false` | CONFIRMED | `AndroidManifest.decoded.xml:76-87` |
| schema/encryption/credential content | UNKNOWN | native body و runtime data موجود نیست |
| retention و پاک‌سازی واقعی cache | UNKNOWN | اجرای Android مشاهده نشده |
| backup/restore واقعی روی device | UNKNOWN | static manifest کافی نیست |
