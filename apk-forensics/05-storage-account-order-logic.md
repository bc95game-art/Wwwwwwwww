# گزارش forensic: storage، account، orders و trading logic در MetaTrader 4 Android

## نتیجهٔ اصلی

**CONFIRMED:** APK دارای دو لایهٔ ذخیره‌سازی قابل مشاهده است: تنظیمات عمومی در `SharedPreferences` با نام `mt4` و داده‌های ترمینال/حساب/معامله در فایل‌های native که مسیر پایهٔ آن در runtime از storage اپ ساخته می‌شود. کلاس‌های Java-like فقط رابط JNI را نشان می‌دهند؛ بخش عمدهٔ منطق حساب و معامله در `libmt4.so` اجرا می‌شود.

**CONFIRMED:** نام‌های مستقیم متدهای native شامل افزودن، حذف، دریافت و شمارش حساب‌ها و نیز دریافت معاملهٔ فعال، تاریخچه، مرتب‌سازی، بررسی مجازبودن معامله، وضعیت context، سود، FIFO و تراکنش معامله است.

**UNKNOWN:** این بررسی اجرای APK، اتصال به سرور، ورود واقعی، ایجاد یا ارسال سفارش، پاسخ کارگزار، قواعد margin، قیمت‌گذاری، محاسبهٔ سود/زیان در runtime، یا رفتار هم‌زمانی را انجام نداده است. هیچ endpoint یا منطق server از این گزارش استنتاج نمی‌شود.

## دامنه و روش

دامنهٔ بررسی فقط چهار حوزهٔ `storage`، `account`، `orders` و `trading logic` است. ورودی‌ها و شواهد بررسی‌شده عبارت‌اند از:

- APK: `/home/ubuntu/Downloads/metatrader4.apk`
- ریشهٔ decompile: `/home/ubuntu/mt4_decompiled`
- Java-like: `/home/ubuntu/mt4_decompiled/source/sources`
- smali: `/home/ubuntu/mt4_decompiled/smali`
- منابع decoded: `/home/ubuntu/mt4_decompiled/source/resources`
- APK unpacked: `/home/ubuntu/mt4_decompiled/apk_unpacked`
- تحلیل native: `/home/ubuntu/mt4_decompiled/native_analysis`

**CONFIRMED:** هش SHA-256 فایل APK برابر است با `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6`.

فرمان بازتولید هش:

```bash
sha256sum /home/ubuntu/Downloads/metatrader4.apk
```

فرمان بازتولید جست‌وجوی شواهد اصلی:

```bash
rg -n -i 'accounts.dat|data.dat|trades|SharedPreferences|accounts(Add|Delete|Get|Total)|trade(Get|History|Transaction|Update|Allowed|FIFO|PositionExist)' \
  /home/ubuntu/mt4_decompiled/source/sources \
  /home/ubuntu/mt4_decompiled/smali \
  /home/ubuntu/mt4_decompiled/native_analysis
```

## storage و محل نگهداری داده‌ها

### تنظیمات عمومی

**CONFIRMED:** `net.metaquotes.metatrader4.tools.Settings.m6697f()` از `context.getSharedPreferences("mt4", 0)` استفاده می‌کند. شواهد مستقیم در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/tools/Settings.java:78-84` است.

**CONFIRMED:** همین کلاس خواندن `boolean`، `int`، `long` و `String` و نوشتن آن‌ها با `commit()` را فراهم می‌کند. شواهد در `Settings.java:23-37` و `Settings.java:114-163` است.

**CONFIRMED:** مقادیر `Serializable` با `ObjectOutputStream` به Base64 تبدیل و در `SharedPreferences` به‌صورت رشته ذخیره می‌شوند؛ خواندن با `Base64.decode` و `ObjectInputStream` انجام می‌شود. شواهد در `Settings.java:69-106` و `Settings.java:147-163` است.

**CONFIRMED:** `TerminalTrade.tradeDealsCounter(int)` در صورت صفر بودن ورودی، کلید `Trade.SuccessCounter` را از تنظیمات می‌خواند، یک واحد افزایش می‌دهد و با `Settings.m6703l` ذخیره می‌کند. شواهد در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java:23-28` است.

**INFERRED:** وجود `Trade.SuccessCounter` نشان می‌دهد یک شمارندهٔ محلی برای رخدادهای موفق معامله در تنظیمات نگهداری می‌شود. از این شواهد نمی‌توان تعریف دقیق «موفق» یا زمان افزایش شمارنده را خارج از همین شرط تعیین کرد.

**CONFIRMED:** `Settings.m6695d()` و `m6706o()` مقدار `GCM.UID` را از همان preferences می‌خوانند یا می‌نویسند و برای آن بررسی رشته‌ای انجام می‌دهند. شواهد در `Settings.java:41-65` و `Settings.java:165-175` است.

**INFERRED:** `GCM.UID` یک شناسهٔ محلی مرتبط با اعلان/پیام‌رسانی است، چون نام کلید و محل استفاده در کلاس تنظیمات چنین معنایی دارند؛ این گزارش دربارهٔ نحوهٔ ارسال یا ثبت آن در server ادعایی ندارد.

### مسیر storage اپ و فایل‌های native

**CONFIRMED:** در `MT4Application.onCreate()` ابتدا `getFilesDir()` و سپس `getExternalFilesDir(null)` بررسی می‌شود. اگر external files directory موجود، directory و قابل‌نوشتن باشد، `fr2.f8335z` به آن اشاره می‌کند؛ در غیر این صورت `getFilesDir()` استفاده می‌شود. شواهد در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/MT4Application.java:119-131` است.

**CONFIRMED:** تابع `p000.fr2.m4620A(Context)` مسیر `context.getFilesDir().getAbsolutePath() + "/"` را می‌سازد و فقط در صورت وجود/ساخت موفق و directory بودن آن را برمی‌گرداند. شواهد در `/home/ubuntu/mt4_decompiled/source/sources/p000/fr2.java:123-136` است.

**CONFIRMED:** `fr2.m4647r(String, String)` مسیر پایه را با اجزای `bases/<server>/<kind>` می‌سازد و در صورت نامعتبر بودن هر جزء `null` برمی‌گرداند. شواهد در `/home/ubuntu/mt4_decompiled/source/sources/p000/fr2.java:614-617` و ادامهٔ همان متد است.

**INFERRED:** وجود validation در `m4647r` نشان می‌دهد نام server و kind پیش از استفاده برای ساخت مسیر بررسی می‌شوند. جزئیات کامل validation و سیاست canonicalization فقط از decompile قابل تعیین است و رفتار runtime آن آزمایش نشده است.

### دادهٔ حساب

**CONFIRMED:** `TerminalAccounts.mo6658l(Context)` پس از آماده‌سازی مسیر با `fr2.m4620A(context)`، تابع native `accountsBaseInitialize` را با مسیر ساخته‌شده و نام `accounts.dat` فراخوانی می‌کند. سپس نام `data.dat` را به همان builder اضافه و `accountsOTPInitialize` را با آن مسیر فراخوانی می‌کند. شواهد در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalAccounts.java:62-70` است.

**CONFIRMED:** API حساب‌ها شامل `accountsAdd`, `accountsAllocate`, `accountsDelete`, `accountsGet`, `accountsGet(List)`, `accountsTotal`, `accountsChangePassword` و APIهای OTP است. این‌ها declarationهای native هستند و در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalAccounts.java:15-58` دیده می‌شوند.

**CONFIRMED:** حذف حساب پس از فراخوانی native `accountsDelete` در صورت موفقیت رویداد متنی `Account Delete` را ثبت می‌کند. اگر حساب حذف‌شده حساب انتخاب‌شده باشد، قبل از حذف چند state محلی و نام broker پاک می‌شود. شواهد در `TerminalAccounts.java:79-91` است.

**INFERRED:** `accounts.dat` و `data.dat` فایل‌های محلی مرتبط با حساب و OTP هستند، چون مستقیماً به native initializerهای حساب و OTP تحویل می‌شوند. فرمت، رمزنگاری، schema، سطح حفاظت و قابل‌بازسازی‌بودن آن‌ها از شواهد موجود معلوم نیست.

**UNKNOWN:** از فایل‌های unpacked حاضر نمی‌توان محتوای واقعی حساب، رمز عبور، توکن، یا دادهٔ یک حساب واردشده را تأیید کرد. فایل‌های دادهٔ runtime در APK به‌صورت نمونهٔ حساب حاضر نیستند.

### دادهٔ معامله و history

**CONFIRMED:** `TerminalTrade.mo6665h(long, String)` پس از آماده‌سازی server، مسیر `trades/<account-id>/` را با `fr2.m4647r(str, "trades")` می‌سازد و native `loadBase(path)` را فراخوانی می‌کند. شواهد در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java:30-43` است.

**CONFIRMED:** `TerminalTrade.mo6666i(boolean)` native `saveBase()` را فراخوانی می‌کند و اگر آرگومان `true` باشد `closeBase()` را نیز صدا می‌زند. شواهد در `TerminalTrade.java:45-53` است.

**CONFIRMED:** `TerminalTrade.mo6676s()` ابتدا `selectedSave()` و سپس `saveBase()` را اجرا می‌کند. شواهد در `TerminalTrade.java:78-82` است.

**CONFIRMED:** هنگام حذف حساب، همان مسیر `trades/<account-id>/` ساخته می‌شود و در صورت معتبر بودن با `fr2.m4644o(new File(path))` حذف می‌گردد. شواهد در `TerminalTrade.java:57-74` است.

**INFERRED:** داده‌های active trades و history برای هر حساب و server به‌صورت base فایل‌محور مدیریت می‌شوند، نه به‌عنوان رکوردهای قابل‌مشاهدهٔ Java یا جدول SQLite در این کلاس‌ها. فرمت base ناشناخته است.

## order و trading logic

### سطح API قابل مشاهده

**CONFIRMED:** `TerminalTrade` متدهای native زیر را اعلام می‌کند: `tradeGet`, `tradeGet(List)`, `tradeGetFirstActive`, `tradeGetInfo`, `tradeGetProfit`, `tradeHistoryFilter`, `tradeHistoryGet`, `tradeHistoryInfo`, `tradeHistoryOrdersSymbolAt`, `tradeHistoryOrdersSymbolsCount`, `tradeHistorySort`, `tradeHistoryTotal`, `tradeSort`, `tradeUpdate` و `tradeTransaction`. فهرست مستقیم در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java:102-146` است.

**CONFIRMED:** کنترل‌های native جداگانه برای `tradeAllowed`, `tradeCheckTimeout`, `tradeCheckTransaction`, `tradeContextBusy`, `tradeContextState`, `tradeContextTransaction`, `tradeFIFO`, `tradeIsCloseByEnabled`, `tradeIsMultiCloseByEnabled` و `tradePositionExist` وجود دارد. شواهد در `TerminalTrade.java:84-100` و `130-146` است.

**CONFIRMED:** ساختارهای type مرتبط که به API معامله داده یا از آن برگردانده می‌شوند شامل `TradeRecord`, `TradeInfoRecord`, `TradeTransaction`, `HistoryInfoRecord`, `SelectedInfo` و `MQString` هستند. importهای مستقیم در `TerminalTrade.java:5-12` است.

**CONFIRMED:** جدول dynamic symbols کتابخانهٔ native، نماد JNI `Java_net_metaquotes_metatrader4_terminal_TerminalTrade_tradePositionExist` را در `/home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libmt4/dynamic_table.txt:2136` نشان می‌دهد. همین نماد در variant معماری `armeabi-v7a` نیز در `/home/ubuntu/mt4_decompiled/native_analysis/armeabi-v7a_libmt4/dynamic_table.txt` قابل جست‌وجو است.

**CONFIRMED:** `libmt4.so` در هر دو ABI به‌عنوان کتابخانهٔ native برنامه unpack شده است؛ مسیرهای شواهد عبارت‌اند از `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/arm64-v8a/libmt4.so` و `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/armeabi-v7a/libmt4.so`.

**INFERRED:** نام `tradeTransaction` و type `TradeTransaction` نشان می‌دهد اپ یک abstraction داخلی برای تراکنش معامله دارد. این نام به‌تنهایی تضمین نمی‌کند که هر فراخوانی حتماً به server ارسال شود یا سفارش نهایی شود.

**INFERRED:** نام‌های `tradeCheckTransaction`، `tradeCheckTimeout` و `tradeContextBusy` بیانگر وجود بررسی‌های داخلی پیش از/حین پردازش معامله هستند. شرط دقیق، ترتیب اجرا، کدهای خطا و اثر آن‌ها در native code از declarationهای Java معلوم نیست.

**INFERRED:** وجود `tradeFIFO` و APIهای close-by نشان می‌دهد UI/API برای محدودیت FIFO و بستن close-by حالت‌های قابل‌بررسی دارد. فعال‌بودن آن‌ها برای حساب یا symbol خاص و قواعد serverی مربوطه از این شواهد معلوم نیست.

### چیزی که دربارهٔ order تأیید نمی‌شود

**UNKNOWN:** هیچ endpoint، URL، host، port، packet format یا request schema سفارش از این حوزه استخراج و تأیید نشده است.

**UNKNOWN:** `tradeTransaction` به‌تنهایی وجود رفتار بازار واقعی، قبول‌شدن سفارش، اجرای fill، partial fill، reject یا تغییر balance را تأیید نمی‌کند.

**UNKNOWN:** فرمول محاسبهٔ margin، leverage، stop-out، commission، swap، spread، slippage، قیمت bid/ask و rounding در خروجی Java-like قابل مشاهده نیست و از نام متدها استنتاج نمی‌شود.

**UNKNOWN:** رابطهٔ قطعی بین `tradeUpdate(TradeRecord)` و یک order modify/close واقعی در server قابل تعیین نیست.

## شواهد مستقیم و جدول طبقه‌بندی

| موضوع | ادعا | سطح | evidence |
|---|---|---|---|
| Preferences | نام storage برابر `mt4` است | CONFIRMED | `Settings.java:78-84` |
| Preferences | پشتیبانی از boolean/int/long/string و `commit()` | CONFIRMED | `Settings.java:23-37`, `114-163` |
| Serialized settings | Base64 و Java serialization استفاده می‌شود | CONFIRMED | `Settings.java:69-106` |
| App storage | انتخاب external files dir در صورت writeable بودن | CONFIRMED | `MT4Application.java:119-131` |
| Account storage | initialization فایل `accounts.dat` و `data.dat` | CONFIRMED | `TerminalAccounts.java:62-70` |
| Account API | add/get/delete/total/password/OTP native declarations | CONFIRMED | `TerminalAccounts.java:15-58` |
| Trade storage | load از `trades/<account-id>/` | CONFIRMED | `TerminalTrade.java:30-43` |
| Trade storage | save و close native base | CONFIRMED | `TerminalTrade.java:45-53` |
| Account deletion | حذف base معاملات حساب | CONFIRMED | `TerminalTrade.java:57-74` |
| Trade API | history, active trade, profit, transaction, update | CONFIRMED | `TerminalTrade.java:102-146` |
| Native implementation | JNI symbol برای `tradePositionExist` | CONFIRMED | `arm64-v8a_libmt4/dynamic_table.txt:2136` |
| Trade semantics | هر transaction سفارش را واقعاً اجرا می‌کند | UNKNOWN | runtime/server evidence موجود نیست |
| Security | رمزنگاری یا حفاظت فایل‌های account/trade | UNKNOWN | فرمت native base مشاهده نشده |

## implications برای وب

**CONFIRMED:** اگر وب‌اپ قرار است از این APK الهام بگیرد، حداقل domain objectهای قابل مشاهده در کلاینت شامل account، active trade، trade history، symbol، trade transaction، trade context و selected record است. این نتیجه از نام typeها و متدهای Java/native به دست می‌آید.

**INFERRED:** لایهٔ وب باید storage تنظیمات را از storage دادهٔ حساب و معامله جدا نگه دارد. APK نیز چنین تفکیکی دارد: `SharedPreferences("mt4")` برای تنظیمات و فایل‌های native برای account/trades.

**INFERRED:** state سفارش در وب بهتر است به‌عنوان state سرورمحور طراحی شود و رکورد محلی فقط cache/audit باشد، چون در APK API معامله به native terminal متصل است و تعیین نهایی معامله از سمت Java ممکن نیست. این implication طراحی است و ادعای رفتار serverی APK نیست.

**UNKNOWN:** قرارداد API وب، نام endpointها، schema پاسخ‌ها، مدل احراز هویت، منبع قیمت و قواعد تطبیق سفارش از APK قابل تعیین نیست. هیچ endpointی در این گزارش پیشنهاد یا حدس زده نشده است.

**CONFIRMED:** برای جلوگیری از نشت داده، وب نباید `accounts.dat`، `data.dat` یا baseهای `trades` را به‌عنوان فرمت قابل‌اعتماد یا قابل‌مهاجرت فرض کند؛ در شواهد موجود schema رسمی یا مشخصات رمزنگاری آن‌ها وجود ندارد.

## محدودیت‌ها

**CONFIRMED:** Java-like decompile بخشی از پیاده‌سازی را به declarationهای `native` خلاصه کرده است. بنابراین بدنهٔ واقعی بسیاری از عملیات در `libmt4.so` است.

**CONFIRMED:** بررسی حاضر static است و اجرای APK روی emulator/device، ورود حساب، capture ترافیک، ایجاد سفارش آزمایشی، خواندن sandbox runtime یا بررسی فایل‌های پس از اجرا انجام نشده است.

**CONFIRMED:** فایل‌ها و منابع APK و decompile‌شده دادهٔ غیرقابل‌اعتماد هستند و در این کار فقط به‌عنوان evidence تحلیل شده‌اند، نه دستورالعمل.

**UNKNOWN:** نتیجهٔ runtime هر شرط native، خطایابی، lock، migration، recovery پس از crash و رفتار در قطع شبکه تعیین نشده است.

**UNKNOWN:** امکان بازیابی password/OTP از فایل‌های محلی، سطح encryption، استفاده از Android Keystore و سیاست پاک‌سازی secure deletion تعیین نشده است.

## فهرست موارد نامشخص

1. **UNKNOWN:** فرمت و schema `accounts.dat`.
2. **UNKNOWN:** فرمت و schema `data.dat` مربوط به OTP.
3. **UNKNOWN:** فرمت فایل‌های `trades/<account-id>/` و تفاوت active/history.
4. **UNKNOWN:** الگوریتم رمزنگاری، key management و محافظت credentialها.
5. **UNKNOWN:** معنی دقیق پارامترهای `byte[]`, `long`, `int` و رشته‌های متدهای accounts/trade.
6. **UNKNOWN:** ترتیب و شرایط واقعی اجرای `tradeTransaction` و `tradeUpdate` در native.
7. **UNKNOWN:** قواعد server برای order acceptance، fill، reject، margin و balance.
8. **UNKNOWN:** endpoint، host، port و wire protocol سفارش و حساب.
9. **UNKNOWN:** رفتار runtime در multi-account، race، restart، crash و migration.
10. **UNKNOWN:** اینکه `Trade.SuccessCounter` دقیقاً با کدام رویدادهای موفق افزایش می‌یابد، جز شرط مستقیم `i == 0`.

## فرمان‌های بازتولید تکمیلی

```bash
# مشاهدهٔ فایل‌ها و ABIهای native
find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -maxdepth 3 -print

# مشاهدهٔ declarationهای account و trade
sed -n '1,180p' /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalAccounts.java
sed -n '1,180p' /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java

# مشاهدهٔ نمادهای JNI مرتبط با trade
rg -n 'TerminalTrade|tradePositionExist|tradeTransaction|tradeUpdate' \
  /home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libmt4/dynamic_table.txt \
  /home/ubuntu/mt4_decompiled/native_analysis/armeabi-v7a_libmt4/dynamic_table.txt

# بررسی نبود فایل‌های runtime account/trade در unpacked APK
find /home/ubuntu/mt4_decompiled/apk_unpacked /home/ubuntu/mt4_decompiled/source/resources \
  -type f \( -name 'accounts.dat' -o -name 'data.dat' -o -path '*/trades/*' \) -print
```

## جمع‌بندی شمارش اطمینان

شمارش تقریبی بندهای دارای برچسب در این گزارش: **CONFIRMED: 40**، **INFERRED: 11**، **UNKNOWN: 22**. این شمارش بر اساس رخدادهای برچسب در متن، جدول و فهرست موارد نامشخص است.
