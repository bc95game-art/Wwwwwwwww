# بررسی screens، منابع UI، ناوبری و منوهای MetaTrader 4

## دامنه و روش

**CONFIRMED — دامنه:** این گزارش فقط رابط‌های صفحه، منابع تصویری و XML، toolbar، tab، drawer، bottom navigation، منوهای قابل مشاهده در منابع و مسیرهای ناوبری محلی را پوشش می‌دهد. endpoint، پروتکل، منطق server و رفتار runtime موضوع این گزارش نیست.

**CONFIRMED — ورودی اصلی:** فایل APK در `/home/ubuntu/Downloads/metatrader4.apk` با SHA-256 زیر بررسی شد:

```text
c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6  /home/ubuntu/Downloads/metatrader4.apk
```

**CONFIRMED — ورودی‌های استخراج‌شده:** شواهد از این مسیرها خوانده شد: `/home/ubuntu/mt4_decompiled/source/resources`، `/home/ubuntu/mt4_decompiled/source/sources` و `/home/ubuntu/mt4_decompiled/smali`. APK بازشده در `/home/ubuntu/mt4_decompiled/apk_unpacked` و تحلیل native در `/home/ubuntu/mt4_decompiled/native_analysis` قرار دارد.

**CONFIRMED — روش بازتولید:** فرمان‌های پایه برای تکرار بررسی:

```bash
sha256sum /home/ubuntu/Downloads/metatrader4.apk
find /home/ubuntu/mt4_decompiled/source/resources/res/layout -maxdepth 1 -type f | wc -l
find /home/ubuntu/mt4_decompiled/source/resources/res/drawable -maxdepth 1 -type f | wc -l
find /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui -type f -name '*.java' | wc -l
```

**CONFIRMED — شمارش تقریبی:** 331 فایل در `res/layout`، 540 فایل در `res/drawable` و 88 فایل Java در شاخهٔ `net/metaquotes/metatrader4/p016ui` دیده شد. در مسیر `res/menu` فایل XML مستقیمی وجود نداشت؛ بنابراین وجود منوی XML کلاسیک از این استخراج تأیید نمی‌شود.

**UNKNOWN — اجرا:** APK در این بررسی اجرا نشد و تست تعاملی، screenshot runtime، تست لمس، تست rotation و مشاهدهٔ navigation back stack انجام نشد. هر نتیجه دربارهٔ نمایش واقعی، ترتیب تغییر صفحه، وضعیت شبکه یا دادهٔ زنده ناشناخته است.

## یافته‌های طبقه‌بندی‌شده

### نقطهٔ ورود و پوستهٔ اصلی

**CONFIRMED — manifest:** package برابر `net.metaquotes.metatrader4`، نسخهٔ نمایشی `400.1494` و `MainActivity` برابر `net.metaquotes.metatrader4.p016ui.MainActivity` است. `MainActivity` به‌عنوان launcher و برای `SEARCH` ثبت شده و در `singleTask` اجرا می‌شود. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml:3-13,76-87,109-120`.

**CONFIRMED — ورودی‌های Android:** همان activity برای `VIEW` با scheme `metatrader4` و host wildcard و برای `SEND` از نوع‌های `image/*`، `text/plain` و `video/*` intent-filter دارد. این فقط ثبت component در manifest است و نتیجه‌ای دربارهٔ payload یا مقصد بعدی در runtime ارائه نمی‌کند. شواهد: `AndroidManifest.xml:121-146`.

**CONFIRMED — پوستهٔ تلفن:** `activity_main.xml` یک `DrawerLayout` ریشه دارد. محتوای اصلی یک `FragmentContainerView` با `NavHostFragment` و `defaultNavHost=true` است. پایین آن `bottom_bar` با ارتفاع 49dp قرار دارد. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main.xml:1-26`.

**CONFIRMED — پوستهٔ widescreen/tablet:** `MainActivity.onCreate` در `MainActivity.java:1005-1009` بر اساس فلگ داخلی `gb2.f8639l` بین `R.layout.activity_main_width` و `R.layout.activity_main` انتخاب می‌کند. layout widescreen یک NavHost تمام‌صفحه دارد و bottom bar و drawer تلفنی را ندارد. شواهد XML: `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main_width.xml:1-22`.

### bottom navigation و drawer

**CONFIRMED — آیتم‌های bottom bar:** `activity_main.xml` شش نقطهٔ UI با شناسه‌های `bottom_bar_quotes`، `bottom_bar_chart`، `bottom_bar_trade`، `bottom_bar_history`، `bottom_bar_news` و `bottom_bar_chat` تعریف می‌کند. آیکن‌ها به‌ترتیب از `ic_menu_quotes`، `ic_menu_chart`، `ic_menu_trade`، `ic_menu_history`، `ic_menu_news` و `ic_menu_messages` می‌آیند. شواهد: `activity_main.xml:22-100`.

**CONFIRMED — اتصال listenerها:** `MainActivity.onCreate`، viewهای همان شش شناسه را پیدا می‌کند و برای هرکدام `setOnClickListener(gf1Var)` می‌گذارد. نام فیلدها و کلاس واسط از decompiler مبهم است، اما اتصال listener مستقیم در شواهد وجود دارد. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java:1018-1062`.

**INFERRED — معنای تب‌های پایین:** از نام شناسه‌ها و drawableها می‌توان استنباط کرد که bottom bar برای Quotes، Chart، Trade، History، News و Chat طراحی شده است. این نگاشت از نام resourceهاست؛ ترتیب یا مقصد قطعی پس از لمس، بدون اجرای runtime تأیید نشده است.

**CONFIRMED — drawer:** layout اصلی یک drawer با `layout_gravity="start"`، عرض خودکار و `maxWidth="280dp"` دارد. header از `drawer_header.xml` include می‌شود و فهرست تک‌انتخابی `menu_list` از نوع `MQListView` است. شواهد: `activity_main.xml:110-127`.

**CONFIRMED — وضعیت header drawer:** `drawer_header.xml` یک `ViewSwitcher` با دو حالت `drawer_header_no_account` و `drawer_header_account` و یک جداکنندهٔ پایین تعریف می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/layout/drawer_header.xml:1-20`.

**CONFIRMED — ردیف drawer:** `drawer_record.xml` برای هر ردیف icon، نام پررنگ، numeric indicator و right icon دارد. numeric indicator از drawable `messages_unread` استفاده می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/layout/drawer_record.xml:1-49`.

**CONFIRMED — footer drawer:** `menu_footer_items.xml` دو کنترل تصویری برای `settings` و `about` دارد که از `ic_menu_settings_gray` و `ic_menu_about_gray` استفاده می‌کنند. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/layout/menu_footer_items.xml:1-18`.

**INFERRED — منوی drawer به‌صورت resource سفارشی/برنامه‌ای:** نبود فایل در `res/menu` و وجود `menu_list`، `drawer_record` و `menu_footer_items` نشان می‌دهد منوی اصلی احتمالاً با viewهای سفارشی و adapter/کد activity ساخته می‌شود. این گزاره دربارهٔ الگوی پیاده‌سازی است و ترتیب یا منطق انتخاب آیتم را قطعی نمی‌کند.

### toolbar، tab و کنترل‌های صفحه

**CONFIRMED — toolbar مشترک:** `toolbar.xml` ارتفاعی برابر `?android:attr/actionBarSize` دارد و بخش‌های action mode، دکمهٔ done، ناحیهٔ back، title، subtitle و `left_menu` را تعریف می‌کند. دکمهٔ back از `ic_actionbar_back` استفاده می‌کند. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/layout/toolbar.xml:1-113`.

**CONFIRMED — tab selector:** `TabBar` از `LinearLayout` ارث می‌برد. `setSelected(int)` وضعیت selected فرزندان را تغییر می‌دهد، callback آیتم انتخاب‌شده را فراخوانی می‌کند و view را invalidate می‌کند. انتخاب اولیه در `m6796b()` روی index صفر است. شواهد: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/common/TabBar.java:16-16,66-81,97-140`.

**CONFIRMED — ظاهر tab:** `TabBar` برای selected tab خط زیرین رسم می‌کند و رنگ‌های `tabbar_selected`، `tabbar_separator` و `tabbar_underline` را از resources می‌خواند. `TabBottomBar` همین منطق را با رسم منحنی/نشانگر پایین توسعه می‌دهد. شواهد: `TabBar.java:42-80` و `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/common/TabBottomBar.java:47-72`.

**INFERRED — الگوی واکنش tab:** چون callback از `setSelected` به listener سفارشی واگذار می‌شود، tabها برای تغییر محتوای صفحه یا حالت view آماده شده‌اند. مقصد مشخص هر tab از این کلاس به‌تنهایی معلوم نیست.

### screens اصلی و منابع مستقیم

**CONFIRMED — charts screen:** `fragment_charts.xml` شامل toolbar مخفی‌شونده، `chart_container`، پنل چپ 48dp با `period_list`، پنل راست 48dp با `toolbar_list`، کنترل crosshair، متن اطلاعات chart، progress و پیام `chart_loading_data` است. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/layout/fragment_charts.xml:1-96`.

**CONFIRMED — chart fragment:** `ChartsFragment.onCreateView` در `ChartsFragment.java:1015`، `R.layout.fragment_charts` را inflate می‌کند. کلاس همچنین در `ChartsFragment.java:991` وضعیت selected کنترل crosshair را تغییر می‌دهد. شواهد: مسیر کامل کلاس و SHA-256 آن `c2be7c4abb00766f7fa7ad15c87167dd9e8f226f0999013d75db22aa5945a353`.

**CONFIRMED — symbols screen:** `fragment_symbols.xml` toolbar، `symbols_list`، progress جست‌وجو و empty state با متن `all_symbols_added` و drawable `ic_background_add_symbol` دارد. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/layout/fragment_symbols.xml:1-44`.

**CONFIRMED — trade screen:** `fragment_trade.xml` toolbar، header مخفی، divider، `HeaderListView` با شناسهٔ `trades` و `EmptyDataStub` در `no_content` دارد. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/layout/fragment_trade.xml:1-58`.

**CONFIRMED — history screen:** `fragment_history.xml` toolbar و `ViewFlipper` دارد. یک child برای empty state و child دیگر برای فهرست history در `SwipeRefreshLayout` تعریف شده است. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/layout/fragment_history.xml:1-60`.

**CONFIRMED — news و mail:** فایل‌های `fragment_news.xml`، `fragment_news_list.xml`، `fragment_news_categories.xml`، `fragment_mail.xml`، `fragment_mails_list.xml` و `fragment_send_mail.xml` در resources وجود دارند. کلاس‌های متناظر `NewsFragment`، `NewsListFragment`، `NewsCategoriesFragment`، `MailFragment`، `MailListFragment` و `SendMailFragment` نیز در source و smali دیده می‌شوند. شواهد فهرست فایل‌ها و مسیرهای کلاس در `/home/ubuntu/mt4_decompiled/source/resources/res/layout` و `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/news` و `/mail`.

**CONFIRMED — screen inflation در چند حوزه:** شواهد source نشان می‌دهد `AccountsFragment.java:127`، `ChartsFragment.java:1015`، `TradeFragment.java:326`، `HistoryFragment.java:251`، `SymbolsFragment.java:94`، `IndicatorsFragment.java:77` و `ObjectsFragment.java:108` layoutهای اختصاصی خود را inflate می‌کنند. فرمان بازتولید:

```bash
grep -RInE 'inflate\(R\.layout\.(fragment_|tablet_|record_)' \
  /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui
```

### نام‌های منو و resourceهای تصویری

**CONFIRMED — رشته‌های منوی قابل مشاهده در منابع:** `strings.xml` شامل `menu_accounts`، `menu_chart`، `menu_chart_period`، `menu_chart_scale`، `menu_journal`، `menu_mail`، `menu_new_order`، `menu_news`، `menu_selected_edit`، `menu_settings`، `menu_symbol_info`، `menu_tradays`، `menu_traders_community` و `menu_about` است. شواهد: `/home/ubuntu/mt4_decompiled/source/resources/res/values/strings.xml:635-651`.

**CONFIRMED — گزینه‌های chart و indicator/object:** همان strings resource، `indicators`، گروه‌های `Trend`، `Oscillators`، `Volumes` و `Bill Williams` و نیز خانواده‌های object برای Fibonacci، Gann، Elliott، channels، lines و shapes را تعریف می‌کند. شواهد: `strings.xml:508-518,792-845`.

**CONFIRMED — drawableهای UI:** resourceهایی با نام‌های `ic_chart_bars`، `ic_chart_candles`، `ic_chart_cross`، `ic_chart_indicator`، `ic_chart_period`، `ic_chart_order`، `ic_chart_refresh`، `ic_menu_period_day`، `ic_menu_period_week`، `ic_menu_period_month`، `ic_menu_period_custom`، `ic_objects`، `ic_navigation` و `popup_menu_background` وجود دارند. فرمان بازتولید:

```bash
find /home/ubuntu/mt4_decompiled/source/resources/res/drawable -maxdepth 1 -type f -printf '%f\n' | \
  grep -Ei 'chart|menu|navigation|period|indicator|object|trade|history|news|mail|account' | sort
```

**INFERRED — مدل بصری وب:** برای بازسازی وب می‌توان از یک shell با bottom navigation شش‌گزینه‌ای در موبایل، drawer سمت start با سقف 280dp، toolbar مشترک و tab indicator استفاده کرد. این پیشنهاد از ساختار resourceها استخراج شده و ادعای تطابق pixel-perfect یا تجربهٔ runtime نیست.

## شواهد مستقیم و hashهای نماینده

| مورد | مسیر | شواهد | SHA-256 |
|---|---|---|---|
| APK | `/home/ubuntu/Downloads/metatrader4.apk` | فایل ورودی | `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6` |
| MainActivity | `source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java` | `onCreate:968-1113`، listenerهای bottom bar: `1018-1062` | `717c6a6a9619c563e7d1b30f6a0df92958d2a53fb0964e77cc8261d88cd25dd3` |
| activity shell | `source/resources/res/layout/activity_main.xml` | Drawer، NavHost، bottom bar: `1-127` | با فرمان `sha256sum` قابل بازتولید |
| charts | `source/resources/res/layout/fragment_charts.xml` | chart container و پنل‌های چپ/راست: `1-96` | `f4ce1958adae1686ece7ed9e62012fa5237e5acdc7745946053c44f20ca52b2b` |
| symbols | `source/resources/res/layout/fragment_symbols.xml` | toolbar، list و empty state: `1-44` | `54afad85366e6babedd1202003d6d09ecb723cd049efd0e5d4647d7f14b281f3` |
| trade | `source/resources/res/layout/fragment_trade.xml` | trade list و empty state: `1-58` | `f1a4b9c778cc8fe1d4474681b150158c3898538d73b404288d7af73fa347f085` |
| history | `source/resources/res/layout/fragment_history.xml` | ViewFlipper و SwipeRefresh: `1-60` | `4982ac455f723b618d0e17de4586887f360904af3fe751eb6b17d02fc71392b3` |
| toolbar | `source/resources/res/layout/toolbar.xml` | back/title/action mode: `1-113` | `99cd8871feb8ebebf3759a383d3e68b57083427f8fde16f4d2a20f02f249513d` |
| TabBar | `source/sources/net/metaquotes/metatrader4/p016ui/common/TabBar.java` | selected state و underline: `42-140` | `2b159f2a2840d11817560226e08a65ca27832bd49b73bbe19b17ce244e6cf163` |
| strings | `source/resources/res/values/strings.xml` | menu و labels: `508-518,635-651,792-845` | `1fc088677f081d426474a88ccf224707f7df060aef75abf05a1f557952de2924` |

## محدودیت‌ها

**UNKNOWN — نمایش واقعی:** هیچ نتیجه‌ای دربارهٔ رنگ نهایی، فونت نهایی، اندازهٔ واقعی در device، clipping، accessibility tree یا وضعیت‌های hover/pressed در runtime ثبت نشده است.

**UNKNOWN — ناوبری اجرایی:** وجود `NavHostFragment` و نام کلاس‌ها ساختار ناوبری را نشان می‌دهد، اما graph، مقصد هر action، back stack و deep-link resolution از روی این گزارش تأیید نشده‌اند.

**UNKNOWN — منطق انتخاب:** وجود listener یا callback نشان می‌دهد کنترل تعاملی در کد پیش‌بینی شده است، اما نتیجهٔ هر کلیک، خطا، redirect یا تغییر داده بدون اجرا ناشناخته است.

**UNKNOWN — محتوای پویا:** اخبار، mailbox، quotes، حساب‌ها، chart data و notificationها می‌توانند به دادهٔ خارجی یا state محلی وابسته باشند. این بررسی هیچ دادهٔ runtime را مشاهده نکرده است.

**CONFIRMED — منبع decompiler:** sourceهای Java-like و smali خروجی decompilation هستند. نام‌های مبهم مانند `gf1`، `ey1` و `m6729r` نباید به‌عنوان API عمومی یا نام مفهومی قطعی تفسیر شوند.

**CONFIRMED — عدم اتکا به native برای UI:** کتابخانه‌های native در `/home/ubuntu/mt4_decompiled/native_analysis` وجود دارند، اما این گزارش رفتار آن‌ها را به UI یا navigation نسبت نمی‌دهد؛ فقط شواهد Java/XML ذکرشده مبنا قرار گرفته‌اند.

## implications برای وب

**INFERRED — shell responsive:** نسخهٔ وب باید دو shell جداگانه داشته باشد: موبایل با bottom navigation و drawer و عرض محدود، و دسکتاپ/tablet با محتوای تمام‌صفحه و navigation کمتر مزاحم. این نتیجه از دو layout `activity_main.xml` و `activity_main_width.xml` گرفته شده است.

**INFERRED — معماری صفحه:** screenها را می‌توان به route/viewهای مستقل برای Quotes، Chart، Trade، History، News، Chat، Accounts، Symbols، Settings، Mail و Journal تقسیم کرد. نام کلاس‌ها و layoutهای متناظر این تقسیم را پشتیبانی می‌کنند؛ ترتیب واقعی routeها معلوم نیست.

**INFERRED — chart toolbar:** chart وب باید جای مشخصی برای periodicity، ابزار chart، indicator، object، crosshair و refresh داشته باشد، چون برای آن‌ها layout panel و drawable مستقل وجود دارد. تعاملات، محدودیت‌ها و دادهٔ پشت این کنترل‌ها از این APK review تعیین نمی‌شود.

**CONFIRMED — empty/loading states در قرارداد UI:** layoutهای chart، symbols، trade و history همگی عنصر empty/loading یا هر دو را دارند. وب باید این stateها را در سطح UI مدل کند، بدون نسبت‌دادن علت شبکه یا server به آن‌ها.

**INFERRED — منوی قابل دسترس:** labels استخراج‌شده نشان می‌دهند مواردی مانند New order، Symbol properties، Chart periodicity، Chart scale، Indicators، Objects، News، Mailbox، Settings و About در مدل محتوایی UI جای دارند. این فهرست نباید به‌عنوان مجوز یا endpoint اجرایی تلقی شود.

## فهرست موارد نامشخص

1. **UNKNOWN:** مقصد نهایی هر یک از شش bottom-bar item پس از لمس.
2. **UNKNOWN:** ترتیب واقعی آیتم‌های drawer در زمان اجرا.
3. **UNKNOWN:** navigation graph و همهٔ action IDها.
4. **UNKNOWN:** رفتار deep link با scheme `metatrader4`.
5. **UNKNOWN:** تفاوت دقیق layout phone و tablet در تمام screenها.
6. **UNKNOWN:** اینکه کدام گزینه‌های menu در هر account state یا orientation نمایش داده می‌شوند.
7. **UNKNOWN:** محتوای واقعی quotes، news، mail، chat و chart data.
8. **UNKNOWN:** endpointها، پروتکل‌ها، احراز هویت و منطق server.
9. **UNKNOWN:** عملکرد واقعی back، rotation، process death و restore state.
10. **UNKNOWN:** وضعیت accessibility، localization کامل و اندازه‌گیری pixel-level در دستگاه‌های مختلف.

## مراجع محلی و فرمان‌های بازتولید

- `/home/ubuntu/Downloads/metatrader4.apk`
- `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main_width.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/fragment_charts.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/fragment_symbols.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/fragment_trade.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/fragment_history.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/toolbar.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/drawer_record.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/drawer_header.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/menu_footer_items.xml`
- `/home/ubuntu/mt4_decompiled/source/resources/res/values/strings.xml`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/charts/ChartsFragment.java`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/common/TabBar.java`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/common/TabBottomBar.java`

فرمان نمونه برای مشاهدهٔ خطوط و hash:

```bash
nl -ba /home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main.xml
nl -ba /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java | sed -n '968,1140p'
sha256sum /home/ubuntu/mt4_decompiled/source/resources/res/layout/*.xml
sha256sum /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/{MainActivity.java,common/TabBar.java,charts/ChartsFragment.java}
```
