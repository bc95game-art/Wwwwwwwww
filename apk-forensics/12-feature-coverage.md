# پوشش دامنه‌های اصلی MT4 در APK

این گزارش بر پایهٔ APK با package `net.metaquotes.metatrader4` و نسخهٔ `400.1494` تهیه شده است. داده‌ها از decoded resources، خروجی JADX، smali، manifest و تحلیل native استخراج شده‌اند. اسکن خام دامنه‌ها در [`evidence/inventory/feature-domain-scan.txt`](evidence/inventory/feature-domain-scan.txt) نگهداری می‌شود؛ آن فایل static-only است و match متنی را به‌تنهایی رفتار runtime محسوب نمی‌کند.

## نتیجهٔ پوشش

| دامنه | وضعیت static client | جمع‌بندی قابل استفاده برای وب | کمبود اصلی |
|---|---|---|---|
| Login، account، broker و server | `CONFIRMED` | مسیرهای UI، مدل‌های account/server، broker lookup، DNS و OTP قابل بازسازی هستند | wire format، احراز هویت واقعی و پاسخ broker ناشناخته است |
| Quote، symbol و tick | `CONFIRMED` | مدل symbol و پایگاه‌های terminal برای طراحی quote screen و watchlist evidence دارند | پروتکل tick زنده، ترتیب پیام‌ها و semantics کامل native مشخص نیست |
| Chart و indicator | `CONFIRMED` | renderer، chart windows، indicator browser و مدل‌های indicator وجود دارند | الگوریتم کامل renderer، تاریخچهٔ candle و محاسبهٔ همهٔ indicatorها در native است |
| Order، trade و history | `CONFIRMED` | فرم سفارش، close-by، trade transaction، پایگاه trade و history ثبت شده‌اند | رفتار broker مانند fill، requote، margin و reject قابل استخراج قطعی نیست |
| News، mail، journal و chat | `CONFIRMED` | terminal bases، صفحات UI و channel/chat surface وجود دارند | endpoint و schema wire سرویس‌ها کامل معلوم نیست |
| Push | `CONFIRMED` | FCM، HMS، receiver و categoryهای push در manifest و کد وجود دارند | delivery واقعی، payloadهای broker و lifecycle نیازمند runtime است |
| MQL5 community و Signals | `INFERRED` برای community؛ `UNKNOWN` برای موتور copy-trading داخلی | login و دسترسی به سرویس‌های MQL5 و chat در منابع دیده می‌شود | کلاس یا protocol مستقل Signals/copy-trading در namespace app-owned اثبات نشده است |

## سطح‌های شواهد

- `CONFIRMED`: declaration، resource، navigation یا native boundary مستقیم در APK وجود دارد.
- `INFERRED`: چند شاهد static به یک مسیر منطقی اشاره می‌کنند، اما اجرای واقعی یا مقصد نهایی از APK به‌تنهایی ثابت نیست.
- `UNKNOWN`: شواهد فعلی برای نتیجهٔ مثبت یا منفی کافی نیست و باید با runtime capture، broker test یا artifact بیشتر بررسی شود.

## Login، account، broker و server

صفحات و مدل‌های اصلی در مسیرهای زیر ثبت شده‌اند:

- `p016ui/accounts/LoginFragment.java:56`
- `p016ui/accounts/AccountsFragment.java:66`
- `p016ui/accounts/ServersListFragment.java:38`
- `p016ui/accounts/BrokerInfoFragment.java:46`
- `terminal/TerminalAccounts.java:14-17`
- `types/AccountRecord.java:10`
- `types/ServerRecord.java:9`
- `network/BrokerInfoAPI.java:36,46-49`
- `dns/DNSManager.java:9-15`
- `network/WhiteLabelsLoader.java:53,405`

`TerminalAccounts` مرز native برای initialize/shutdown و account base دارد. `BrokerInfoAPI` و `DNSManager` مسیرهای native برای broker metadata و resolution را نشان می‌دهند. `WhiteLabelsLoader` نشان می‌دهد که تنظیمات یا branding وابسته به broker/white-label می‌تواند از دادهٔ پردازش‌شده وارد برنامه شود.

منابع UI برای account، server، demo، investor، real و offline در drawableهای `ic_menu_account_*` و صفحات account موجود هستند. manifest دسترسی شبکه و state شبکه را اعلام می‌کند. خطاهای auth و OTP نیز در mappingهای استخراج‌شده و کلاس‌های account دیده می‌شوند. این شواهد برای طراحی flow وب کافی‌اند: انتخاب broker، جست‌وجوی server، ورود login/password، OTP در صورت درخواست، نمایش وضعیت اتصال و مدیریت چند account.

مقدار واقعی password یا account کاربر در APK وجود ندارد. hostname نهایی broker، قالب wire احراز هویت، token/session و علت دقیق خطاهای سمت server از static APK قابل تعیین نیست.

## Quote، symbol و tick

سطح terminal و مدل‌های داده در این فایل‌ها دیده می‌شود:

- `terminal/TerminalSymbols.java:13-16`
- `types/TradeSymbol.java:7`
- `types/SymbolRecord.java:8`
- `types/SelectedSymbol.java` و مدل‌های `Selected*` در همان package
- navigation مقصدهای `nav_quotes` و صفحات symbols در ledger navigation

`TerminalSymbols` از زنجیرهٔ native terminal استفاده می‌کند و `loadBase`/`shutdownBases` دارد. وجود `TradeSymbol` و `SymbolRecord`، به‌همراه منابع quote و symbol، نمایش watchlist و quote row را تأیید می‌کند. قیمت زنده، bid/ask، تغییرات و به‌روزرسانی tick از مسیر native و ارتباط broker عبور می‌کنند؛ static corpus نام فیلدها و مرز API را حفظ می‌کند، اما protocol frame و ترتیب رخدادها را نه.

برای نسخهٔ وب باید quote layer به‌صورت adapter طراحی شود. نام symbol، precision، digits، contract properties، tick size و session calendar نباید بدون capture از broker ثابت فرض شوند.

## Chart و indicator

شواهد مستقیم این دامنه عبارت‌اند از:

- `terminal/ChartRenderer.java:24,44-46`
- `p016ui/charts/ChartsFragment.java:87`
- `p016ui/charts/ChartWindowsFragment.java:42`
- `p016ui/indicators/IndicatorsFragment.java:36`
- `types/IndicatorInfo.java:10`
- `types/IndicatorDescription.java:5`
- `terminal/TerminalObject.java:10-13`

منابعی مانند `chart_button_selected`, `ic_chart_*`, `ic_add_indicator`, `ic_actionbar_indicators_*` و layoutهای chart/indicator نشان می‌دهند که انتخاب نوع نمودار، مدیریت پنجره‌های chart، افزودن indicator و نمایش objectهای chart در UI پیش‌بینی شده است. `ChartRenderer` یک مرز OpenGL/native دارد؛ بنابراین تبدیل مستقیم Java-like به JavaScript، الگوریتم rendering یا محاسبات داخلی را بازتولید نمی‌کند.

در وب، بخش قابل استخراج شامل stateهای chart، toolbar، symbol/timeframe، indicator selection و object interaction است. محاسبات candle aggregation، indicator values، drawing order و رفتار لمس باید با specification جداگانه یا runtime observation تکمیل شوند.

## Order، trade و history

کلاس‌ها و declarationهای مستقیم این دامنه عبارت‌اند از:

- `p016ui/trade/OrderFragment.java:75`
- `p016ui/trade/OrderSendFragment.java:56`
- `p016ui/trade/OrderCloseByFragment.java:32`
- `p016ui/trade/TradeFragment.java:83`
- `terminal/TerminalTrade.java:16-19`
- `types/TradeTransaction.java:13`
- `types/TradeRecord.java:7`
- `p016ui/history/HistoryFragment.java:84`
- `types/HistoryInfoRecord.java:5`

`TerminalTrade` native base را برای trade نگه می‌دارد. `OrderSendFragment` مسیر ساخت و ارسال سفارش را در UI تأیید می‌کند. `OrderCloseByFragment` وجود close-by را تأیید می‌کند. `TradeTransaction` و `TradeRecord` مدل‌های انتقال و نمایش معامله را فراهم می‌کنند. `HistoryFragment` و `HistoryInfoRecord` مسیر history را پوشش می‌دهند.

این corpus برای طراحی صفحات order ticket، position list، pending orders، close/modify، close-by و history مناسب است. اما margin check، leverage، spread، commission، execution mode، partial fill، requote، reject code، server time و نتیجهٔ نهایی معامله به broker و server وابسته‌اند و از APK به‌تنهایی قابل اثبات نیستند.

## News، mail، journal و chat

کلاس‌های app-owned و channels شامل موارد زیر هستند:

- `terminal/TerminalNews.java:11-12,33`
- `terminal/TerminalMail.java:17-20`
- `p016ui/news/fragments/NewsFragment.java:55`
- `p016ui/mail/MailFragment.java:50`
- `channels/SocketChatEngine.java:45,128-130`
- navigation مقصدهای `nav_news`, `nav_mailbox`, `nav_journal`, `nav_chat_dialogs_mt5` و `nav_chat_messages`

`TerminalNews` و `TerminalMail` پایگاه‌های native برای news و mail دارند. `NewsFragment` و `MailFragment` صفحات قابل مشاهده را نشان می‌دهند. `SocketChatEngine` مرز native برای invite و دریافت پیام‌های chat دارد. منابع `chat_*`, `ic_menu_*news*`, `ic_menu_*mail*` و layoutهای chat/mail/news نیز وجود دارند.

وجود این کلاس‌ها سطح UI و integration boundary را قطعی می‌کند. endpoint، authentication، message schema، pagination و ordering شبکه در این extraction کامل نیست.

## Push و رویدادهای پس‌زمینه

manifest این موارد را ثبت می‌کند:

- `notification.FCMService` با action `com.google.firebase.MESSAGING_EVENT` در `source/resources/AndroidManifest.xml:88-94`
- `notification.HMService` با action Huawei push در `:95-102`
- `channels.PushEventReceiver` با actionهای Firebase در `:155-167`
- `channels.PushJobService` در `:168-170`
- permissionهای push اختصاصی در `:66-75`

کلاس‌های اصلی نیز در این خطوط هستند:

- `notification/FCMService.java:22`
- `notification/HMService.java:19`
- `channels/PushEventReceiver.java:14`

drawableهای `ic_push_category_broker`, `ic_push_category_chat`, `ic_push_category_community`, `ic_push_category_hosting`, `ic_push_category_storage`, `ic_push_category_terminal` و `ic_push_category_other` نشان می‌دهند که pushها از نظر category تفکیک می‌شوند. این داده برای طراحی notification center وب مفید است. payload واقعی، retry، deduplication و رفتار زمان offline نیازمند اجرای برنامه یا capture شبکه است.

## MQL5 community، Algo Trading و Signals/copy-trading

منابع اصلی این نتیجه را پشتیبانی می‌کنند:

- `values/strings.xml:638` — `MQL5 Algo Trading`
- `values/strings.xml:651` — `Traders Community`
- `values/strings.xml:660-663` — authorization، registration و chat در MQL5.community
- `values/strings.xml:666` — متن صریح دربارهٔ دسترسی MQL5 account به trading app purchases، VPS، signals و chat/forum
- `values/strings.xml:675` — ارجاع به `mql5.com`
- `values/strings.xml:1084-1085` — `Signal` و `Signal line style` که در این context برای indicator/chart هم کاربرد دارند
- `values/public.xml:5516` — `drawer_item_traders_community`
- drawableهای `ic_menu_traders_community*`

این شواهد وجود integration یا ارجاع UI به MQL5 community را نشان می‌دهند. آن‌ها به‌تنهایی وجود یک موتور داخلی subscription، provider ranking، allocation، copier، signal subscription state یا copy-order replication را اثبات نمی‌کنند.

در namespace app-owned، کلاس‌ها و منابع اختصاصی با نام‌های `Signal`, `CopyTrading`, `Subscriber` یا `Strategy` که یک flow مستقل Signals را تعریف کنند، در corpus فعلی ثبت نشده‌اند. matchهای `signal` در Android/Google/Huawei credential، attributes، indicator string و متن عمومی MQL5 قرار دارند. بنابراین وضعیت صحیح این دامنه `UNKNOWN` برای implementation داخلی و `INFERRED` برای دسترسی community/MQL5 است، نه «نبود قطعی feature».

برای نسخهٔ وب، Signals باید تا زمان مشاهدهٔ runtime یا server/API evidence به‌صورت integration boundary با وضعیت نامعلوم ثبت شود. ساختن provider list، subscribe، unsubscribe، equity curve یا کپی خودکار سفارش به‌عنوان رفتار قطعی APK مجاز نیست.

## Storage و native boundary

در corpus قبلی فایل‌های `preferences.dat`، `accounts.dat`، `data.dat` و trade bases ثبت شده‌اند. `TerminalAccounts`, `TerminalSymbols`, `TerminalTrade`, `TerminalNews`, `TerminalMail`, `TerminalObject` و `ChartRenderer` مرزهای native را تشکیل می‌دهند. native libraryهای ثبت‌شده شامل دو ABI برای `libmt4.so`، `libchannels.so` و `libdatastore_shared_counter.so` هستند.

مدل وب باید storage را به دو گروه جدا تقسیم کند: state قابل مشاهدهٔ client مانند selected symbol، layout و تنظیمات؛ و دادهٔ حساس یا broker-owned مانند credential، token، trade state و history. schema باینری native، encryption و semantics کامل فایل‌ها از static APK قابل بازیابی کامل نیست.

## Network و API boundary

شواهد Java برای TLS 1.2، `Mql5Socket` و پورت 443 در corpus قبلی ثبت شده‌اند. `BrokerInfoAPI`, `DNSManager`, `WhiteLabelsLoader`, account terminalها و channel socket، نقاط اتصال اصلی هستند. hostname واقعی broker، login/password wire format، session token، quote/tick frame، chart-data protocol و Signals provider API در APK به‌صورت قطعی آشکار نشده‌اند.

این تفکیک برای ساخت وب مهم است: UI و state machine قابل مستندسازی‌اند، اما backend باید با broker/API رسمی یا adapter مورد تأیید ساخته شود. حدس‌زدن protocol از نام کلاس‌ها باعث تولید محصولی می‌شود که ظاهر آن شبیه MT4 است ولی به broker واقعی متصل نمی‌شود.

## Backlog شواهد برای رسیدن به پوشش بالاتر

1. اجرای APK در emulator/device با حساب demo مجاز و ثبت screen recording برای login، server search، quote، chart، order، history، news، mail، chat و push.
2. capture کنترل‌شدهٔ DNS/TLS metadata و endpointهای broker بدون ثبت credential واقعی.
3. استخراج و تحلیل دقیق‌تر `accounts.xml`, `mailbox.xml`, `mt4.xml` و `channels.xml` در variantهای portrait، landscape، tablet و RTL.
4. مقایسهٔ مستقیم native JNI declarations با `libmt4.so` و `libchannels.so` برای تفکیک نام library از فایل ELF و ثبت signature هر ABI.
5. بررسی runtime مسیرهای `drawer_item_algo_trading` و `drawer_item_traders_community` برای تعیین اینکه مقصد داخلی، browser intent یا Channels integration است.
6. ثبت payloadهای push آزمایشی و lifecycle مربوط به FCM/HMS در محیط کنترل‌شده.

## برآورد پوشش

با توجه به ledgerهای static و این گزارش، پوشش قابل پیگیری **static client** در حدود **۸۵ تا ۹۰ درصد** است. این درصد شامل استخراج کامل source اصلی یا اثبات رفتار runtime نیست؛ منظور، پوشش ساختاری صفحات، resourceها، navigation، class surface، storage hitها و native boundaries است.

شناخت **کل محصول شامل broker/server، پروتکل wire، runtime و رفتار واقعی معامله** حدود **۴۰ تا ۵۰ درصد** باقی می‌ماند. APK به‌تنهایی برای رساندن این بخش به ۹۰ درصد کافی نیست.

## منابع داخلی

- [`evidence/inventory/feature-domain-scan.txt`](evidence/inventory/feature-domain-scan.txt) — اسکن خام دامنه‌ها، static-only.
- [`evidence/ledgers/navigation-destinations.tsv`](evidence/ledgers/navigation-destinations.tsv) — ledger navigation.
- [`evidence/ledgers/jni-declaration-ledger.tsv`](evidence/ledgers/jni-declaration-ledger.tsv) — ledger مرزهای JNI/native.
- [`evidence/ledgers/resource-file-ledger.tsv`](evidence/ledgers/resource-file-ledger.tsv) — ledger resources.
- [`10-completeness-audit.md`](10-completeness-audit.md) — ممیزی کامل‌بودن.
- [`11-missing-evidence-and-next-steps.md`](11-missing-evidence-and-next-steps.md) — backlog شواهد مفقود.
- APK اصلی: [`evidence/original/metatrader4.apk`](evidence/original/metatrader4.apk)، SHA-256: `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6`.
