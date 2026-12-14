# مشخصات بازسازی وب و خلأهای شواهد MetaTrader 4 Android

## نتیجه قابل استفاده برای بازسازی

**CONFIRMED:** APK بررسی‌شده یک برنامهٔ Android با بستهٔ `net.metaquotes.metatrader4`، نسخهٔ `400.1494` و `versionCode=1494` است. رابط آن دست‌کم حوزه‌های Quotes، Charts، Trade/History، News، Accounts، Channels/Chat، Mail، Journal و Settings را در منابع و کد اختصاصی ثبت کرده است. هستهٔ شبکه، حساب، نماد، معامله، تاریخچه و خبر از طریق JNI به `libmt4.so` متصل می‌شود. بنابراین وب‌سازی می‌تواند ساختار صفحه‌ها، مدل‌های نمایش و حالت‌های خطا را از شواهد محلی بازسازی کند؛ اما endpoint، قرارداد پیام، احراز هویت واقعی و رفتار server از این APK به‌تنهایی قابل تعیین نیست.

## دامنه و روش

**CONFIRMED:** ورودی بررسی `/home/ubuntu/Downloads/metatrader4.apk` و خروجی‌های استخراج‌شده در `/home/ubuntu/mt4_decompiled` هستند. مسیرهای مورد استفاده عبارت‌اند از:

- Java-like reconstruction: `/home/ubuntu/mt4_decompiled/source/sources`
- decoded resources: `/home/ubuntu/mt4_decompiled/source/resources`
- unpacked APK: `/home/ubuntu/mt4_decompiled/apk_unpacked`
- native analysis: `/home/ubuntu/mt4_decompiled/native_analysis`

**CONFIRMED:** هش SHA-256 APK برابر است با `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6`.

**CONFIRMED:** برای شمارش بازتولیدپذیر، خروجی استخراج‌شده شامل حدود ۵۷۷۵ فایل Java، ۲۹۹۱ فایل resource، ۶ کتابخانهٔ native و ۶ پوشهٔ analysis است. این اعداد با فرمان زیر بازتولید می‌شوند:

```bash
find /home/ubuntu/mt4_decompiled/source/sources -type f -name '*.java' | wc -l
find /home/ubuntu/mt4_decompiled/source/resources -type f | wc -l
find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -name '*.so' | wc -l
find /home/ubuntu/mt4_decompiled/native_analysis -mindepth 1 -maxdepth 1 -type d | wc -l
```

**CONFIRMED:** خروجی Java-like کد اصلی نیست. `COMPLETENESS_REPORT.md` می‌گوید DEX و ELF کامپایل‌شده بررسی شده‌اند، کتابخانه‌های ARM stripped هستند و JADX هفت خطای پردازش گزارش کرده است. این محدودیت در تفسیر متدهای decompiled اعمال شده است.

**UNKNOWN:** اجرای APK، تست UI، مشاهدهٔ ترافیک، اتصال به broker، trace کردن JNI و بررسی پاسخ‌های server در این کار انجام نشده است. هیچ ادعایی دربارهٔ رفتار runtime یا server از نبود این آزمون‌ها استخراج نمی‌شود.

## یافته‌های قطعی دربارهٔ shell برنامه و قرارداد رابط

### هویت، lifecycle و ورودی‌های Android

**CONFIRMED:** `source/resources/AndroidManifest.xml` نام برنامه را `net.metaquotes.metatrader4`، نسخه را `400.1494`، حداقل SDK را ۲۴ و target SDK را ۳۶ ثبت می‌کند. Activity اصلی `net.metaquotes.metatrader4.p016ui.MainActivity` است و با `MAIN/LAUNCHER` exported شده است.

**CONFIRMED:** manifest برای Activity اصلی deep link با scheme `metatrader4` و host wildcard، دریافت `SEND` برای `image/*`، `text/plain` و `video/*` و جست‌وجوی symbol با resource `@xml/symbol_searchable` ثبت کرده است. این شواهد برای وب به معنی پشتیبانی قطعی از همان URIها نیست؛ فقط ورودی‌های Android را مشخص می‌کند.

**CONFIRMED:** مجوزهای `INTERNET` و `ACCESS_NETWORK_STATE` وجود دارند. مجوزهای notification، wake lock، دریافت push، biometric، boot و storage محدودشده به SDKهای قدیمی نیز در manifest دیده می‌شوند.

**INFERRED:** وجود `FCMService`، `HMService`، `PushEventReceiver` و `PushJobService` نشان می‌دهد نسخهٔ Android برای push و کارهای پس‌زمینه طراحی شده است. این نام‌ها زمان‌بندی، payload یا تضمین تحویل را ثابت نمی‌کنند.

**Evidence:** `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml`، بخش‌های `manifest`، `uses-permission`، `application`، `MainActivity` و سرویس‌های notification. هش فایل: `baa086907ce611bba2125e0af08f504469b661754ced74f6621cfea0b8899d53`.

### معماری ناوبری و صفحه‌ها

**CONFIRMED:** گراف `res/navigation/quotes.xml` صفحه‌های `SelectedFragment`، `SymbolsFragment`، `SymbolInfoFragment`، `SymbolsFoldersFragment` و `SelectedEditFragment` را ثبت می‌کند. این شواهد مستقیماً یک سطح وب برای watchlist/quotes، فهرست symbol، جزئیات symbol و ویرایش selected symbols پیشنهاد می‌دهد.

**CONFIRMED:** گراف `res/navigation/charts.xml` شامل `ChartsFragment`، `ChartSettingsFragment`، `ChartWindowsFragment`، `IndicatorsFragment`، `IndicatorParamsFragment`، `IndicatorLevelsFragment`، `ObjectsFragment`، `ObjectInfoFragment`، `ObjectAddFragment` و `ObjectLevelsFragment` است. اتصال‌های ثبت‌شده بین chart و تنظیمات، indicators و objects نیز در XML وجود دارد.

**CONFIRMED:** گراف `res/navigation/trade.xml` شامل `TradeFragment`، `HistoryFragment`، `OrderFragment`، `OrderCloseByFragment`، `OrderSendFragment` و `RiskWarningDisclaimerDialog` است.

**CONFIRMED:** گراف `res/navigation/news.xml` شامل `NewsListFragment`، `NewsCategoriesFragment` و `NewsFragment` است.

**CONFIRMED:** گراف `res/navigation/channels.xml` انواع chat/dialog، login، create، messages، search، push messages، انتخاب channel و banned users را نام‌گذاری کرده است. برخی deep linkهای Android آن با `app://net.metaquotes.channels/...` ثبت شده‌اند.

**INFERRED:** برای وب، shell مناسب یک layout چندناحیه‌ای با navigation اصلی و workspace قابل تغییر است: Quotes به‌عنوان ورودی سریع، Chart به‌عنوان workspace تحلیلی، Trade/History برای عملیات و سابقه، و News/Channels/Mail/Journal به‌عنوان محتوای جانبی. این پیشنهاد از گروه‌بندی navigation و نام کلاس‌ها می‌آید و ترتیب یا layout پیکسلی را اثبات نمی‌کند.

**Evidence:**

- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/quotes.xml`، هش `f4df3907a71490bf664a295dc26e4f872639072aa6e32b1a0c778a5bc0cd3fcd`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/charts.xml`، هش `58cbc9705b94c93c33a645fb0113ebc754b9610893f73dcb41d45e72e0414079`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/trade.xml`، هش `b7b25cbead8f113abdd18e7981400632cef09741325aa2fb7fc63dc9c53b970d`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/news.xml`، هش `c66636d249ba6e90b189e18ac4644dfeec79e26bd9ce4586ccbd356685094b7d`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/channels.xml`

### layout و widgetهای اختصاصی

**CONFIRMED:** resource layoutها کلاس‌های اختصاصی `MetaTraderSpinner`، `TradeRecordView`، `TradeInfoViewWide`، `SelectedTradeView`، `TickChartView` و `OrderEditList` را instantiate می‌کنند. نمونه‌های مستقیم در `fragment_order.xml`، `fragment_order_close_by.xml`، `record_trade_order.xml`، `record_trade_summary.xml` و `fragment_selected_symbols_edit.xml` هستند.

**CONFIRMED:** `fragment_charts.xml` و `fragment_charts_fullscreen.xml` styleهای `ChartInfoText`، `ChartProgressBar` و `ChartToolbar` دارند. این امر وجود toolbar، وضعیت loading/progress و متن اطلاعات روی chart را در UI اصلی ثابت می‌کند.

**INFERRED:** معادل وب باید برای order form، انتخاب symbol، price/amount controls، tick chart کوچک، chart fullscreen، indicator/object dialogs و حالت loading اجزای جدا داشته باشد. اندازه، رنگ، typography، gestureها و ترتیب دقیق کنترل‌ها از resource names به‌تنهایی معلوم نیست.

## مدل‌های داده و هستهٔ native

### پل lifecycle و هسته

**CONFIRMED:** `MT4Application.java` در خط ۱۱۴ `System.loadLibrary("mt4")` را اجرا می‌کند. همان فایل در خط ۹۰ متد native `initialize(Context)` و در خط ۱۶۲ فراخوانی `initialize(this)` را دارد.

**CONFIRMED:** `TerminalNative.java` متدهای native `getAndroidID`، `getDeviceID`، `getBuildVersion`، `getSyncTime`، `initialize`، `setUnixTimeDelta` و `shutdown` را اعلان می‌کند.

**INFERRED:** بخشی از منطق اصلی نمودار، شبکه و معامله خارج از Java و در `libmt4.so` است. این نتیجه از اعلان‌های JNI و نام کتابخانه به دست می‌آید؛ معادل دقیق الگوریتم‌ها از native strings یا symbol names قابل بازسازی نیست.

**Evidence:**

- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/MT4Application.java`، هش `7edecf2e8c7f3279b4a724b63e3fa2be683abe7459c905ecc31320d79e66202f`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalNative.java`
- `/home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libmt4/file.txt` که ELF 64-bit stripped و BuildID را ثبت می‌کند.

### شبکه و حساب

**CONFIRMED:** `TerminalNetwork.java` متدهای native `networkInnerConnect` با دو overload، `networkInnerDisconnect`، `networkPointName`، `networkServerName`، `networkConnectionState`، `networkLinkId`، `networkServerHash` و `networkSetAvailable` را اعلان می‌کند. متد Java در خطوط ۱۰۳ تا ۱۳۲ مسیر اتصال را به `networkInnerConnect` می‌رساند.

**CONFIRMED:** `TerminalAccounts.java` و typeهای `AccountRecord`، `ServerRecord` و `ServerLabelInfo` بخشی از مدل محلی استخراج‌شده هستند. `TerminalServers.java` نیز `serversFind`، `serversGet`، `serversFilter`، `serversGetLabelInfo` و متدهای add/update سرور را اعلان می‌کند.

**INFERRED:** وب باید stateهای disconnected، connecting، connected، server selection، login error و account summary را به‌صورت صریح مدل کند. نام متدها و رشته‌های خطا این stateها را محتمل می‌کنند، اما transition دقیق و شکل پیام server ثابت نشده است.

**UNKNOWN:** هیچ hostname، endpoint HTTP، endpoint WebSocket، port، schema احراز هویت، token format یا قرارداد binary از این بررسی به‌طور قابل اتکا استخراج نشده است. وجود `getaddrinfo`، `socket` و `connect` در dynamic symbols فقط استفادهٔ native از APIهای socket را نشان می‌دهد و endpoint نیست.

### نمادها و Quotes

**CONFIRMED:** `TerminalSymbols.java` متدهای `symbolsGet` با دو overload، `symbolsGetGroups` و `symbolsInfo` با دو overload را اعلان می‌کند. typeهای `SymbolRecord`، `SymbolInfo` و `SymbolsGroupRecord` در مسیر `net/metaquotes/metatrader4/types` حاضرند.

**CONFIRMED:** navigation و layoutها symbol search، selected symbols، symbol folders و symbol info را ثبت می‌کنند.

**INFERRED:** watchlist وب باید گروه‌بندی symbol، افزودن/حذف selected symbols، نمایش quote و بازکردن symbol info را پشتیبانی کند. فرمت quote، polling frequency، precision و freshness در شواهد static تعیین نشده‌اند.

### معامله و تاریخچه

**CONFIRMED:** `TerminalTrade.java` متدهای native `tradeAllowed`، `tradeCheckTimeout`، `tradeCheckTransaction`، `tradeContextBusy`، `tradeGet`، `tradeGetInfo`، `tradeGetProfit`، `tradeHistoryGet`، `tradeHistoryInfo`، `tradeHistoryFilter`، `tradeHistorySort`، `tradeIsCloseByEnabled`، `tradePositionExist`، `tradeTransaction` و `tradeUpdate` را اعلان می‌کند.

**CONFIRMED:** typeهای `TradeInfoRecord`، `TradeRecord`، `TradeSymbol` و `TradeTransaction` وجود دارند. navigation و layoutها order send، order close by، risk warning، trade records، amount/price spinner و tick chart را ثبت می‌کنند.

**CONFIRMED:** رشته‌های native شامل پیام‌هایی مانند `Trade context is busy`، `Trade timeout`، `Market is closed`، `Insufficient funds for trade`، `Invalid trade volume`، `Invalid trade prices`، `Trade requote`، `Trade is disabled`، `Order is accepted` و `Order is locked` هستند. این‌ها متن‌های موجود در binary هستند.

**INFERRED:** وب باید قبل و بعد از submit معامله، stateهای validation، pending/in-process، accepted، rejected، requote، timeout، market closed، insufficient funds و disabled را در نظر بگیرد. این‌ها specification رابط و خطا هستند، نه اثبات کدهای server یا semantics دقیق هر وضعیت.

**UNKNOWN:** منطق محاسبهٔ margin، commission، slippage، FIFO، اجازهٔ close-by، rounding، اجرای partial fill و mapping پیام‌ها به کدهای داخلی در این بررسی تعیین نشده است.

### نمودار، اندیکاتور و object

**CONFIRMED:** `ChartRenderer.java` وجود دارد و `libmt4.so` در strings نام `net/metaquotes/metatrader4/terminal/ChartRenderer` و رشته‌های `historyChartOHLC`، `historyChartPeriod`، `historyChartSymbol`، `historyChartMode`، `historyChartVolumes`، `historyChartTrade` و `historyChartWindows` دارد.

**CONFIRMED:** typeهای `ChartColorInfo`، `ChartWindowInfo`، `IndicatorDescription`، `IndicatorInfo`، `ObjectInfo` و `ObjectInfoLight` وجود دارند. navigation نمودار مسیرهای indicator و object را ثبت می‌کند.

**INFERRED:** مدل وب باید chart با OHLC، period/timeframe، volumes، trade markers، windows، color scheme، indicators و drawing objects را جدا نگه دارد. روش render، data aggregation و فهرست کامل اندیکاتورها از extraction حاضر مشخص نیست.

**UNKNOWN:** رزولوشن داده، تعداد candle اولیه، timezone، رفتار zoom/pan، فرمول اندیکاتورها و export تصویر در runtime مشاهده نشده‌اند.

### خبر، Mail و Channels

**CONFIRMED:** `TerminalNews.java` متدهای native `newsGetCategories`، `newsGetByCategoriesOrFavorites`، `newsBodyGet`، `newsBodyGetText`، `newsAddToFavorites`، `newsRemoveFromFavorites`، `newsDelete`، `newsSetCategories`، `newsShowFavorites` و `newsTotal` را اعلان می‌کند. typeهای `NewsCategory` و `NewsMessage` حاضرند.

**CONFIRMED:** `MailMessage`، `MailAddress` و fragmentهای Mail در Java-like sources وجود دارند. Channels classes شامل `ChatLoginDialog`، `ChatDialogsFragmentMt5`، `ChatMessagesFragment`، `ChatSearchFragment` و `PushMessagesFragment` هستند.

**INFERRED:** وب می‌تواند News list/category/article/favorites، inbox/mail و chat login/dialogs/messages/search را به‌عنوان ماژول‌های جدا طراحی کند. وجود URLهای `mql5.com` در HTMLهای welcome/virtualhosting فقط محتوای تبلیغاتی/راهنمایی embedded را نشان می‌دهد و endpoint عملیاتی MT4 محسوب نمی‌شود.

**UNKNOWN:** منبع خبر، API chat، authorization، pagination، attachment behavior و سیاست cache مشخص نیست.

## مشخصات پیشنهادی وب با مرزبندی اطمینان

**CONFIRMED:** حداقل route یا viewهای هم‌نام زیر مستقیماً در navigation/resources ثبت شده‌اند: `quotes/selected`، `quotes/symbols`، `quotes/symbol-info`، `charts`، `chart-settings`، `indicators`، `objects`، `trade`، `history`، `order`، `order-send`، `order-close-by`، `news`، `news-categories` و `news-view`.

**INFERRED:** برای بازسازی اولیه، هر route باید یک state محلی مستقل داشته باشد و selection فعلی account، symbol، timeframe و chart window را در یک workspace مشترک نگه دارد. این یک تصمیم specification وب است که از تفکیک fragmentها الهام گرفته شده، نه گزارش رفتار قطعی Android.

**INFERRED:** componentهای قابل اولویت برای parity عبارت‌اند از:

1. shell ناوبری و bottom/tab bar؛
2. symbol search، گروه‌ها و watchlist؛
3. chart workspace با toolbar، progress، indicators و objects؛
4. account/server/login و وضعیت اتصال؛
5. trade/order/history و نمایش خطا؛
6. news categories/article/favorites؛
7. mail/chat/push به‌عنوان ماژول‌های ثانویه.

**UNKNOWN:** هیچ تصویری از اجرای واقعی، snapshot UI، اندازه‌گیری spacing، رنگ‌های نهایی در حالت‌های مختلف یا رفتار responsive در اختیار این گزارش نیست. بازسازی pixel-perfect نیازمند screenshot/runtime capture است.

## شواهد native و فرمان بازتولید

**CONFIRMED:** `libmt4.so` برای حداقل ABIهای `arm64-v8a` و `armeabi-v7a` در unpacked APK حاضر است. analysis شامل ELF file report، dynamic symbols، dynamic table، readelf، disassembly و strings است.

**CONFIRMED:** dynamic symbols کتابخانهٔ `arm64-v8a/libmt4.so` شامل importهایی مثل `socket`، `connect`، `getaddrinfo`، `poll`، `sendto` و `recvfrom` است. این فقط قابلیت ارتباط socket در native را ثبت می‌کند.

**CONFIRMED:** strings native نام‌های JNI مانند `Java_net_metaquotes_metatrader4_terminal_TerminalTrade_tradePositionExist`، `Java_net_metaquotes_metatrader4_terminal_TerminalServers_addServer` و `Java_net_metaquotes_metatrader4_network_WhiteLabelsLoader_processLabels` را ثبت می‌کند. همین فایل رشته‌های domain-specific مربوط به accounts، servers، symbols، charts، news و trade را نیز دارد.

**Evidence hashes:**

- `native_analysis/arm64-v8a_libmt4/strings.txt`: `5d66c02ac765921829b2e0c662aea7a4b53f7d359e31ebdc2b6c608d51af6c58`
- `native_analysis/arm64-v8a_libmt4/dynamic_symbols.txt`: `dd78188bb2f38177c680e3112eec5fc374c0e4ce9c852670fa02f4a587145567`
- فرمان بازتولید: `sha256sum /home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libmt4/strings.txt /home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libmt4/dynamic_symbols.txt`
- فرمان بررسی رشته‌های endpoint و domain: `grep -Ein -E 'https?://|wss?://|socket|trade|chart|quote|symbol|account|login|order|position|market|news|server|terminal|MetaTrader|MetaQuotes' /home/ubuntu/mt4_decompiled/native_analysis/arm64-v8a_libmt4/strings.txt`

## محدودیت‌ها و موارد نامشخص

**UNKNOWN:** runtime و instrumentation انجام نشده است؛ نتیجه دربارهٔ server، endpoint، handshake، session، token، retry، reconnect و push payload ندارد.

**UNKNOWN:** decompilation کامل و buildable نیست. هفت خطای JADX و stripped native binaries می‌توانند نام‌ها، control flow و typeها را ناقص کرده باشند.

**UNKNOWN:** manifest unpacked به‌صورت binary XML است؛ manifest decoded در `source/resources` مبنای خواندن متن قرار گرفت.

**UNKNOWN:** از resource name یا native string نمی‌توان وجود قطعی هر feature در همهٔ حساب‌ها، brokerها، localeها یا وضعیت‌های مجوز را نتیجه گرفت.

**UNKNOWN:** هیچ قرارداد مستقیمی برای REST/GraphQL/WebSocket یا schema دادهٔ وب در APK آشکار نشده است. ساخت endpoint جایگزین بر اساس حدس، خارج از شواهد این گزارش است.

**UNKNOWN:** معلوم نیست کدام قابلیت‌های Channels/MT5 در build MT4 فعال، آزمایشی یا dead code هستند؛ نام‌گذاری `ChatDialogsFragmentMt5` به‌تنهایی activation runtime را ثابت نمی‌کند.

## implications برای وب

**CONFIRMED:** وب باید با یک backend مجاز و مستقل از حدس دربارهٔ broker protocol ساخته شود. APK فقط client-side surface و native bridge را نشان می‌دهد.

**INFERRED:** قرارداد backend وب باید از ابتدا برای providerهای قابل تعویض طراحی شود: account/session، symbols/quotes، chart history، trade validation/submit، history، news، mail و chat. این جداسازی با مرزبندی کلاس‌های `TerminalNetwork`، `TerminalSymbols`، `TerminalTrade` و `TerminalNews` هم‌راستاست.

**INFERRED:** UI باید خطاهای قابل مشاهدهٔ trade و connection را به‌صورت typed states نگه دارد و متن نمایشی را از transport error جدا کند. این کار از شواهد خطاهای native پشتیبانی می‌گیرد، ولی mapping دقیق باید با قرارداد واقعی backend تعیین شود.

**UNKNOWN:** بدون runtime capture نمی‌توان ادعا کرد که وب باید parity کامل با gestures، lifecycle، background sync یا push داشته باشد. این موارد در backlog validation باقی می‌مانند.

## فهرست مواردی که برای تکمیل specification باید بررسی شوند

- **UNKNOWN:** screenshot یا video از هر route در حالت connected و disconnected.
- **UNKNOWN:** trace مجاز network در login، quote update، chart history، news و trade submit.
- **UNKNOWN:** schema و کدهای خطای broker/server.
- **UNKNOWN:** قواعد precision، lot step، stop level، margin و partial fill.
- **UNKNOWN:** فهرست واقعی timeframeها و indicatorها در build حاضر.
- **UNKNOWN:** persistence دقیق watchlist، chart windows، objects و settings.
- **UNKNOWN:** رفتار push برای trade state، news، chat و notification permissions.
- **UNKNOWN:** قابلیت‌های فعال در brokerهای مختلف و تفاوت white-labelها.
- **UNKNOWN:** دسترس‌پذیری، localization، RTL و responsive layout در runtime.

## فرمان‌های بازتولید اصلی

```bash
sha256sum /home/ubuntu/Downloads/metatrader4.apk
sha256sum /home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml
find /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4 -type f | sort
sed -n '1,220p' /home/ubuntu/mt4_decompiled/source/resources/res/navigation/charts.xml
sed -n '1,180p' /home/ubuntu/mt4_decompiled/source/resources/res/navigation/trade.xml
sed -n '1,180p' /home/ubuntu/mt4_decompiled/source/resources/res/navigation/quotes.xml
sed -n '1,140p' /home/ubuntu/mt4_decompiled/source/resources/res/navigation/news.xml
grep -nE 'System.loadLibrary|initialize\(|networkInnerConnect|networkConnectionState|tradeAllowed|tradeTransaction|symbolsGet|newsGetByCategoriesOrFavorites' /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/{MT4Application.java,terminal/TerminalNetwork.java,terminal/TerminalTrade.java,terminal/TerminalSymbols.java,terminal/TerminalNews.java}
```

## شمارش تقریبی بندهای اطمینان

در این گزارش حدود **۳۱ بند CONFIRMED**، **۱۴ بند INFERRED** و **۲۴ بند UNKNOWN** ثبت شده است. شمارش بر اساس بندهای دارای برچسب در متن است و تقریبی است.
