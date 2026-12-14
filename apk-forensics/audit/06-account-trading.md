# ممیزی مستقل account، quote، order، trade، history و منطق معاملاتی

نتیجهٔ ممیزی این است که APK یک لایهٔ Java/UI قابل مشاهده برای حساب، نماد، سفارش، معامله و تاریخچه دارد و بیشتر رفتار دامنهٔ معامله را از طریق JNI به `libmt4.so` واگذار می‌کند. مسیرهای فراخوانی و مدل‌های دادهٔ این لایه قطعی‌اند؛ ورود موفق، دریافت quote، ارسال سفارش، fill، تغییر موجودی و نتیجهٔ server بدون runtime، ترافیک مجاز و backend کارگزار قابل اثبات نیست.

## دامنه

این ممیزی فقط این موضوع‌ها را پوشش می‌دهد:

- حساب و login/session؛
- quote و symbolهای قابل معامله؛
- ساخت و ارسال order، modify، close و close-by؛
- active trade/position و history؛
- stateهای context، FIFO، timeout و اجازهٔ معامله؛
- persistence مستقیم مرتبط با account/trade؛
- اصلاح ادعاهای گزارش‌های قبلی در همین حوزه.

ورودی‌های اصلی:

- APK: `/home/ubuntu/Downloads/metatrader4.apk`
- ریشهٔ استخراج: `/home/ubuntu/mt4_decompiled`
- inventory: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt`
- گزارش قبلی اصلی: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/05-storage-account-order-logic.md`
- گزارش‌های ممیزی مرتبط: `audit/04-network-api.md` و `audit/05-storage-settings.md`

APK و استخراج‌ها در این گزارش فقط evidence غیرقابل‌اعتماد برای تحلیل هستند و دستورالعمل اجرایی محسوب نمی‌شوند.

## روش ممیزی

فایل‌های Java-like، resourceهای decoded، جدول JNI و گزارش قبلی دوباره با `grep`، `find`، `nl` و `sed` خوانده شدند. بدنهٔ native بر اساس declaration و symbol/disassembly بررسی شد، اما نتیجهٔ disassembly به‌عنوان قرارداد معنایی server تلقی نشد.

فرمان‌های بازتولید اصلی:

```bash
find /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4 \
  -type f | grep -Ei 'Account|Quote|Order|Trade|History|Symbol|Terminal'

nl -ba /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalAccounts.java | sed -n '1,140p'
nl -ba /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java | sed -n '1,180p'
nl -ba /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalNetwork.java | sed -n '1,180p'

grep -RInE 'tradeTransaction\(|tradeCheckTransaction|tradeUpdate\(|tradeHistory(Filter|Get|Info|Total)|setTradePeriod|historySync' \
  /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui \
  /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal
```

هش APK برای بازتولید corpus برابر `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6` است:

```bash
sha256sum /home/ubuntu/Downloads/metatrader4.apk
```

## یافته‌های جدید قطعی

### ۱. مدل account و مسیر login فقط در مرز native دیده می‌شود

**CONFIRMED:** `TerminalAccounts` متدهای native برای initialize، add، allocate، delete، get، total، تغییر password و OTP اعلام می‌کند. شواهد مستقیم: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalAccounts.java:15-58`.

**CONFIRMED:** `TerminalAccounts.mo6658l(Context)` ابتدا `fr2.m4620A(context)` را می‌گیرد، سپس `accountsBaseInitialize(<root>accounts.dat)` و `accountsOTPInitialize(<root>data.dat)` را فراخوانی می‌کند. شواهد: همان فایل، `:62-70` و متد `mo6658l`.

**CONFIRMED:** `TerminalNetwork.m6673c(long,byte[],String,boolean,boolean)` حساب را با `accountsGet` می‌خواند، `AccountRecord` را بررسی می‌کند، حساب فعلی را در `f12894a` می‌گذارد، lifecycle trade/history را با `mo6666i(true)` و `mo6665h(j,str2)` آماده می‌کند و سپس یکی از دو overloadِ native `networkInnerConnect` را فراخوانی می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalNetwork.java:103-132`، متد `m6673c`.

**CONFIRMED:** اگر `AccountRecord.f12920g` false و رشتهٔ password خالی باشد، مسیر قبل از `networkInnerConnect` رویداد publisher با کد `3,1` منتشر و `false` برمی‌گرداند (`TerminalNetwork.java:110-115`). این فقط شرط محلی را نشان می‌دهد.

**INFERRED:** `m6673c` مسیر orchestration login/connection است، چون به‌صورت مستقیم account lookup، آماده‌سازی trade base و `networkInnerConnect` را زنجیره می‌کند. موفقیت احراز هویت، اعتبار credential، handshake یا session broker از return این native call در static corpus قابل نتیجه‌گیری نیست.

**UNKNOWN:** معنای دقیق فیلدهای `AccountRecord`، محتوای `byte[]`، hash/password handling، کدهای پاسخ server، persistence credential و این‌که کدام حساب واقعاً در runtime انتخاب شده است.

### ۲. quote و symbol capability وجود دارد، اما quote زنده مشاهده نشده است

**CONFIRMED:** `TradeSymbol` یک مدل Java با شناسه، نام symbol، چند byte و چند فیلد عددی دارد و نام symbol را از `MQString` می‌گیرد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/types/TradeSymbol.java:7-55`، سازندهٔ `TradeSymbol`.

**CONFIRMED:** UI سفارش در `OrderFragment` نماد قابل معامله را از `C0905a.selectedGetTradable(...)` می‌گیرد و بر اساس فیلد `TradeSymbol.f13050i` بخشی از modify UI را فعال یا پنهان می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/trade/OrderFragment.java:351-360`، متد `m6877F0`.

**CONFIRMED:** `OrderFragment.m6872A0(...)` برای یک `TradeTransaction` چند شرط محلی روی نوع transaction، قیمت‌های `SelectedRecord` و رابطهٔ bid/ask اعمال می‌کند و سپس `C0905a.tradeCheckTransaction(tradeTransaction)` را فرا می‌خواند. شواهد: `OrderFragment.java:164-170`، متد `m6872A0`.

**INFERRED:** این call path با quote/price validation محلی سازگار است. نام فیلدها و استفادهٔ UI به‌تنهایی ثابت نمی‌کند اعداد از quote زنده، cache، سرور یا دادهٔ تستی آمده‌اند.

**UNKNOWN:** منبع quote، bid/ask واقعی، timestamp، freshness، spread، rounding، slippage و موفقیت sync قیمت‌ها. هیچ اجرای UI یا packet capture در این ممیزی انجام نشده است.

### ۳. انواع order و پارامترهای آن‌ها مستقیم قابل مشاهده‌اند

**CONFIRMED:** `TradeRecord.m6716a(int)` مقادیر نوع را به `buy`, `sell`, `buy limit`, `sell limit`, `buy stop`, `sell stop`, `balance` و `credit` نگاشت می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/types/TradeRecord.java:77-98`، متد `m6716a`.

**CONFIRMED:** `TradeRecord.m6717b()` نوع‌های ۲ تا ۵ را به‌عنوان حالت‌های pending تشخیص می‌دهد. شواهد: `TradeRecord.java:118-122`، متد `m6717b`.

**CONFIRMED:** `OrderFragment` برای transaction نوع‌های ۶۴ تا ۷۱، side، قیمت، SL، TP، expiration و حالت modify را تنظیم و UI را بر اساس آن تغییر می‌دهد. نمونهٔ مستقیم: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/trade/OrderFragment.java:291-350`، متد `m6877F0`؛ همچنین `:206-224`، `m6874C0` و `:262-287`، `m6876E0`.

**CONFIRMED:** `OrderCloseByFragment` برای close-by نوع transaction را روی `73` یا `74` می‌گذارد و برای حالت نوع `73` شمارهٔ order انتخاب‌شده را در `f13053b` قرار می‌دهد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/trade/OrderCloseByFragment.java:156-170`، متد `onClick`؛ انتخاب نوع در `:174-193`، متد `onItemSelected`.

**INFERRED:** UI از چند سناریوی market، pending، modify، close-by و multiple close-by پشتیبانی می‌کند. این نتیجهٔ capability/UI است، نه اثبات فعال‌بودن هر سناریو برای حساب یا server خاص.

### ۴. مسیر UI تا native `tradeTransaction` مستقیم است، اما نتیجهٔ معامله نیست

**CONFIRMED:** `OrderSendFragment` یک `TradeTransaction` را به `C0905a.tradeTransaction(...)` می‌دهد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/trade/OrderSendFragment.java:244`، متد callback ارسال؛ فرمان بازتولید:

```bash
grep -n 'tradeTransaction' /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/trade/OrderSendFragment.java
```

**CONFIRMED:** `OrderFragment` قبل از ارسال/تأیید، `tradeCheckTransaction` را صدا می‌زند (`OrderFragment.java:164-170`) و `OrderSendFragment` جداگانه `tradeTransaction` را صدا می‌زند (`OrderSendFragment.java:244`). بنابراین check و submit در سطح Java دو call siteٔ جدا هستند.

**CONFIRMED:** callbackهای UI برای وضعیت‌های request مانند `request_accepted` و `request_in_process` و برای خطاهای `TradeTransaction.m6718a(i)` متن UI می‌سازند. شواهد: `OrderSendFragment.java:328-360` و `:252-323`.

**INFERRED:** کد UI یک request state machine برای transaction دارد. این stateها می‌توانند نتیجهٔ native callback یا publisher باشند، اما از static code به‌تنهایی نمی‌توان گفت accepted به معنی fill نهایی، ثبت server یا تغییر balance است.

**UNKNOWN:** ارسال واقعی روی شبکه، broker acceptance، execution price، partial fill، reject، requote، timeout، idempotency و تغییر account metrics. وجود `tradeTransaction` یا متن `request_accepted` هیچ‌کدام این نتایج را ثابت نمی‌کند.

### ۵. active trade، history و sort/filter به‌صورت native API expose شده‌اند

**CONFIRMED:** `TerminalTrade` APIهای native برای active trade و info شامل `tradeGet`, `tradeGet(List)`, `tradeGetFirstActive`, `tradeGetInfo`, `tradeGetProfit` و `tradePositionExist` دارد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java:102-110` و `:130-137`.

**CONFIRMED:** history API شامل `tradeHistoryFilter`, `tradeHistoryGet`, `tradeHistoryInfo`, `tradeHistoryOrdersSymbolAt`, `tradeHistoryOrdersSymbolsCount`, `tradeHistorySort`, `tradeHistorySortDirection`, `tradeHistorySortMode` و `tradeHistoryTotal` است. شواهد: `TerminalTrade.java:112-128`.

**CONFIRMED:** `HistoryFragment` هنگام تغییر دوره، `setTradePeriod(i,z)` را صدا می‌زند و در صورت موفقیت به refresh ادامه می‌دهد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/history/HistoryFragment.java:545-565`، متد مربوط به دوره.

**CONFIRMED:** `HistoryFragment` اطلاعات خلاصه را با `tradeHistoryInfo(...)` می‌گیرد و تعداد رکورد را از `tradeHistoryTotal()` می‌خواند. شواهد: `HistoryFragment.java:621-645`.

**CONFIRMED:** `HistoryFragment` در lifecycle نمایش، sort mode و direction را از `Settings` می‌خواند و به `tradeHistorySort(...)` می‌دهد. شواهد: `HistoryFragment.java:345-360`.

**CONFIRMED:** trade base بر اساس server و account در مسیر منطقی `bases/<server>/trades/<account-id>/` load می‌شود و `saveBase()`/`closeBase()` دارد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java:30-53`، متدهای `mo6665h` و `mo6666i`.

**INFERRED:** history و active trade از یک terminal trade layer مشترک تغذیه می‌شوند. این از inheritance و APIهای مشترک برمی‌آید؛ فرمت فایل، زمان sync و تفکیک دقیق local cache از دادهٔ server معلوم نیست.

**UNKNOWN:** رکوردهای واقعی history، order ticketهای واقعی، زمان server، سود/زیان واقعی و کامل‌بودن history. `tradeHistoryTotal()` فقط declaration/call site دارد و مقدار runtime در corpus نیست.

### ۶. typeهای داده فقط layout/ABI را نشان می‌دهند

**CONFIRMED:** `TradeRecord` فیلدهای شناسه، symbol، نوع، حجم/مقادیر عددی، زمان‌ها و وضعیت enabled دارد و update داخلی آن شش مقدار عددی را تغییر می‌دهد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/types/TradeRecord.java:7-75` و `:101-116`.

**CONFIRMED:** `TradeInfoRecord.update(...)` هشت مقدار شامل یک int و هفت double را می‌گیرد؛ `HistoryInfoRecord.update(...)` پنج double و یک byte می‌گیرد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/types/TradeInfoRecord.java:5-40` و `HistoryInfoRecord.java:5-32`.

**CONFIRMED:** `TradeTransaction.getParams(...)` آرایه‌های ورودی را از نظر طول بررسی و پارامترهای int/double/symbol را از transaction استخراج می‌کند؛ timestamp را بر ۱۰۰۰ تقسیم می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/types/TradeTransaction.java:116-131`، متد `getParams`.

**INFERRED:** typeها برای انتقال داده بین native و Java و نمایش UI طراحی شده‌اند. نام هر double یا int، واحد، ارز، precision و معنای اقتصادی آن را قطعی نمی‌کند.

### ۷. `Trade.SuccessCounter` ادعای موفقیت server نیست

**CONFIRMED:** `TerminalTrade.tradeDealsCounter(int)` فقط در صورت `i == 0` مقدار `Trade.SuccessCounter` را از `Settings` می‌خواند، یک واحد افزایش می‌دهد و ذخیره می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalTrade.java:23-28`.

**INFERRED:** این یک شمارندهٔ محلی برای رویدادی است که native caller با مقدار صفر اعلام می‌کند.

**UNKNOWN:** تعریف مقدار صفر، محل call از native، ارتباط آن با fill یا order success، و این‌که شمارنده در همهٔ مسیرها افزایش می‌یابد.

## کمبودهای قبلی

گزارش `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/05-storage-account-order-logic.md` در سطح declaration و storage دقیق بود، اما این موارد را یا نداشت یا کمتر از حد لازم تفکیک کرده بود:

1. **CONFIRMED:** مسیر مستقیم `OrderSendFragment -> C0905a.tradeTransaction(TradeTransaction)` را نیاورده بود. بنابراین بین «وجود native method» و «call site واقعی UI» تمایز کافی نداشت.
2. **CONFIRMED:** جدایی `tradeCheckTransaction` در `OrderFragment.m6872A0` از `tradeTransaction` در `OrderSendFragment` در گزارش قبلی صریح نبود.
3. **CONFIRMED:** mapping نوع‌های `buy/sell/pending/balance/credit` در `TradeRecord.m6716a` و تشخیص pending در `m6717b` پوشش داده نشده بود.
4. **CONFIRMED:** مسیرهای close-by و multiple close-by در `OrderCloseByFragment` و مقدارهای transaction نوع `73/74` پوشش داده نشده بود.
5. **CONFIRMED:** call siteهای history شامل `setTradePeriod`، `tradeHistoryInfo`، `tradeHistoryTotal` و sort در `HistoryFragment` جداگانه ثبت نشده بود.
6. **INFERRED:** عبارت «active trades و history به‌صورت base فایل‌محور مدیریت می‌شوند» باید محدود به Java call path و native base شود. وجود فایل و فرمت نهایی، schema و موفقیت persistence از این کد قطعی نیست.
7. **INFERRED:** عبارت «وجود APIهای معامله» درست است، اما نباید به‌صورت «قواعد معاملاتی در Java پیاده شده‌اند» یا «native method یعنی endpoint وب» تفسیر شود.
8. **UNKNOWN:** گزارش قبلی به‌درستی اجرای سفارش، endpoint و قواعد margin را نامعلوم دانسته بود. این سطح باید در کنار call pathهای جدید حفظ شود و با وجود UI یا literalهای request کاهش نیابد.

## اصلاحات لازم

- **اصلاح سطح ادعا:** `tradeTransaction` را «فراخوانی native از UI با transaction object» بنویسید، نه «ارسال قطعی سفارش به broker».
- **اصلاح سطح ادعا:** `request_accepted` و `request_in_process` را وضعیت UI/callback بنویسید، نه تأیید fill یا settlement.
- **اصلاح سطح ادعا:** `TradeRecord.m6716a` فقط mapping کد به label را ثابت می‌کند؛ نوع اقتصادی و رفتار serverی هر کد باید UNKNOWN بماند.
- **اصلاح سطح ادعا:** `selectedGetTradable` و `tradeCheckTransaction` وجود مسیر validation محلی/native را نشان می‌دهند؛ freshness و منبع quote را ثابت نمی‌کنند.
- **اصلاح سطح ادعا:** `tradeHistoryTotal` و `tradeHistoryInfo` capability و call site هستند؛ مقدار history واقعی، کامل‌بودن و server origin را ادعا نکنید.
- **اصلاح سطح ادعا:** `Trade.SuccessCounter` را «شمارندهٔ معاملهٔ موفق server» ننامید. فقط افزایش مشروط `i == 0` قطعی است.
- **اصلاح سطح ادعا:** `accounts.dat` و `data.dat` را فایل credential یا فایل رمزنگاری‌شده ننامید. initializer و نام مسیر قطعی است؛ schema و حفاظت UNKNOWN است.
- **اصلاح طراحی/تحلیل:** هر نتیجهٔ وب یا API باید از قرارداد واقعی backend یا traffic آزمایشگاهی مجاز بیاید، نه از نام JNI، resource یا layout.

## محدودیت‌های غیرقابل‌رفع با static analysis

**UNKNOWN:** احراز هویت موفق، token/session، سرور انتخاب‌شده و response semantics.

**UNKNOWN:** quote زنده، bid/ask، spread، latency، market hours و وضعیت symbol در یک زمان مشخص.

**UNKNOWN:** این‌که `networkInnerConnect` دقیقاً چه handshake و transportی دارد و آیا بعد از return true واقعاً session usable ایجاد شده است.

**UNKNOWN:** این‌که `tradeTransaction` چه زمانی به socket/native protocol می‌رسد، چه کدی از server می‌گیرد و چه زمانی به fill یا reject تبدیل می‌شود.

**UNKNOWN:** margin، leverage، commission، swap، stop-out، FIFO واقعی، netting/hedging و قواعد broker.

**UNKNOWN:** partial fill، requote، retry، duplicate submission، timeout recovery، race و transaction ordering.

**UNKNOWN:** مقدار واقعی active trade/history، سود/زیان، balance/equity/margin و زمان‌های server.

**UNKNOWN:** فرمت، encryption، key management، atomicity و recovery فایل‌های `accounts.dat`، `data.dat` و base معاملات.

**UNKNOWN:** اجرای واقعی callbackهای publisher و تغییر UI روی device.

هیچ APK runtime، حساب واقعی یا آزمایشی، broker backend، packet capture، DNS/SNI، trace native یا فایل sandbox پس از اجرا در این ممیزی استفاده نشده است. disassembly موجود نیز بدون symbol/contract کامل برای اثبات معنای اقتصادی کافی نیست.

## پیشنهاد مرحلهٔ بعدی

مرحلهٔ بعد باید در emulator/device ایزوله، با حساب demo و broker آزمایشگاهی مجاز انجام شود:

1. hash APK و snapshot قبل از اجرا ثبت شود.
2. نصب، cold start، ساخت/ورود حساب demo و تغییر حساب با timeline رویدادها ثبت شود.
3. quote یک symbol آزمایشی با timestamp، bid/ask، spread و network trace مجاز ثبت شود.
4. یک market order، یک pending order، یک modify، یک close و یک close-by با حجم حداقلی در محیط demo اجرا شود.
5. برای هر مورد، ورودی `TradeTransaction`، callbackهای `request_*`، کد خطا، ticket، پاسخ broker و تغییر active/history جدا ثبت شود.
6. `tradeHistoryTotal`، `tradeHistoryInfo`، `tradeHistoryGet` و `Trade.SuccessCounter` قبل/بعد مقایسه شوند.
7. فایل‌های `accounts.dat`، `data.dat` و مسیر `bases/<server>/trades/<account-id>/` قبل/بعد hash و inventory شوند؛ بدون نتیجه‌گیری دربارهٔ schema مگر با parser معتبر.
8. قطع شبکه، timeout، requote و restart فقط با حساب demo آزمایش شوند تا تفاوت local state و server state مشخص شود.

تا انجام این مرحله، نتیجهٔ قابل اتکا محدود به capability، call path، مدل داده و persistence boundary است؛ رفتار واقعی UI، API، quote و معامله همچنان UNKNOWN می‌ماند.

## جمع‌بندی طبقه‌بندی

- **CONFIRMED:** declarationها و call siteهای account، symbol/validation، `tradeTransaction`، trade/history، close-by و مسیرهای base در فایل‌های مشخص.
- **INFERRED:** این ساختار یک terminal معاملاتی native-backed با UI سفارش و history را مدل می‌کند.
- **UNKNOWN:** هر نتیجهٔ اقتصادی یا server-side، quote زنده، login موفق، fill، balance و schema native.
