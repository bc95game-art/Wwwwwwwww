# گزارش بررسی settings، strings، colors، assets و resources در MetaTrader 4

این گزارش فقط حوزهٔ تنظیمات، رشته‌ها، رنگ‌ها، assetها و منابع APK را پوشش می‌دهد. نتیجه‌ها از فایل APK و خروجی‌های استخراج‌شده به دست آمده‌اند. محتوای APK و فایل‌های استخراج‌شده دادهٔ غیرقابل اعتماد است و در این گزارش فقط به‌عنوان شواهد تحلیل شده است.

## دامنه و روش

**[CONFIRMED]** ورودی اصلی این بررسی `/home/ubuntu/Downloads/metatrader4.apk` است. اندازهٔ فایل 16,814,612 بایت و SHA-256 آن `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6` است.

**[CONFIRMED]** منابع از مسیر `/home/ubuntu/mt4_decompiled/source/resources`، کد Java-like از `/home/ubuntu/mt4_decompiled/source/sources`، smali از `/home/ubuntu/mt4_decompiled/smali` و unpacked APK از `/home/ubuntu/mt4_decompiled/apk_unpacked` بررسی شد. تحلیل native موجود در `/home/ubuntu/mt4_decompiled/native_analysis` نیز برای تشخیص مرز Java/smali و native مرور شد.

**[CONFIRMED]** روش بازتولید شامل `find` برای inventory، `grep -nE` برای استخراج کلیدها و نام resourceها، `sha256sum` برای hash، و خواندن مستقیم فایل‌های Java-like، smali و XML بود. هیچ APK در emulator یا دستگاه اجرا نشد و هیچ تعامل runtime، network capture یا مشاهدهٔ مقدار واقعی preference انجام نشد.

**[CONFIRMED]** شمارش تکرارپذیر در خروجی decoded برابر است با 2,690 فایل در `res` و 144 فایل در `assets`. بر اساس مسیر فایل‌ها، 1,638 فایل drawable، 17 فایل mipmap، 342 فایل layout، 299 فایل color و 268 فایل values شمارش شد. این شمارش‌ها شامل resourceهای کتابخانه‌ای و AndroidX نیز می‌شود و به‌تنهایی نشان‌دهندهٔ استفادهٔ مستقیم همهٔ آن‌ها توسط منطق MetaTrader نیست.

فرمان بازتولید شمارش:

```bash
R=/home/ubuntu/mt4_decompiled/source/resources
find "$R/res" -type f | wc -l
find "$R/assets" -type f | wc -l
for prefix in drawable mipmap layout color values; do
  find "$R" -type f | awk -v p="/$prefix" 'index($0,p)>0 {n++} END{print p, n+0}'
done
```

## یافته‌های تنظیمات

### لایهٔ SharedPreferences و کلیدهای مشاهده‌شده

**[CONFIRMED]** کلاس `net.metaquotes.metatrader4.tools.Settings` از `context.getSharedPreferences("mt4", 0)` استفاده می‌کند. شواهد مستقیم در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/tools/Settings.java:78` و smali متناظر در `/home/ubuntu/mt4_decompiled/smali/net/metaquotes/metatrader4/tools/Settings.smali` است. این کلاس getter/setterهای boolean، int، long و string دارد و setterها با `commit()` ذخیره می‌کنند.

**[CONFIRMED]** `SettingsFragment` در `net.metaquotes.metatrader4.p016ui.settings.SettingsFragment` گروه‌ها و گزینه‌های تنظیمات را می‌سازد. در `SettingsFragment.java:182-212` گزینه‌های quotes، صدا، تنظیمات نمودار، اعلان push، خبر، قفل صفحه، رابط تبلت و تم به resource IDها و string IDها متصل شده‌اند.

**[CONFIRMED]** کلید `MarketWatch.ViewMode` با مقدار پیش‌فرض `1` خوانده و با `Settings.m6702k` نوشته می‌شود. شواهد در `SettingsFragment.java:254` است. از همین شواهد فقط نام کلید، نوع int و مقدار پیش‌فرض در این مسیر معلوم است؛ معنای کامل runtime آن ثبت نشده است.

**[CONFIRMED]** کلید `Trade.Sound` با مقدار پیش‌فرض `true` خوانده و با `Settings.m6701j` نوشته می‌شود. شواهد در `SettingsFragment.java:257` است.

**[CONFIRMED]** کلید `GCM.Sound` به‌صورت string برای URI صدای اعلان خوانده و در callback انتخاب ringtone با URI یا رشتهٔ خالی نوشته می‌شود. شواهد در `SettingsFragment.java:97-99` و `335-348` است.

**[CONFIRMED]** کلید `GCM.Vibration` به‌صورت int خوانده و مقدار انتخابی آن حداکثر به `2` محدود می‌شود. شواهد در `SettingsFragment.java:291-321` و `353-383` است.

**[CONFIRMED]** کلید `Chat.DownloadPolicy` به‌صورت int خوانده و مقدار انتخابی آن حداکثر به `2` محدود می‌شود. شواهد در `SettingsFragment.java:313` و `353-375` است.

**[CONFIRMED]** کلید `News.LoadEnabled` برای فعال یا غیرفعال کردن دریافت خبر با پیش‌فرض `true` استفاده می‌شود. شواهد در `SettingsFragment.java:395` و `Settings.java:102-104` است. این مدرک فقط تنظیم محلی و label را نشان می‌دهد و endpoint یا رفتار شبکه را تأیید نمی‌کند.

**[CONFIRMED]** کلیدهای `LockScreen`، `UI.TabletScreen`، `UI.DefaultFragmentKey` و `UI.Theme` در مسیر تنظیمات رابط استفاده شده‌اند. شواهد در `SettingsFragment.java:405-464` و `479-493` است. برای `UI.Theme` مقدار پیش‌فرض خوانده‌شده `-1` است.

**[INFERRED]** بر اساس نام کلیدها و stringها، `UI.Theme` احتمالاً انتخاب تم سیستم/روشن/تیره را نگه می‌دارد و `UI.TabletScreen` احتمالاً انتخاب رابط تبلت را نگه می‌دارد. این تفسیر از نام‌گذاری و مسیر UI است و بدون اجرای runtime یا مشاهدهٔ مقدار ذخیره‌شده، تأیید رفتاری محسوب نمی‌شود.

### لایهٔ native preferences

**[CONFIRMED]** کلاس `net.metaquotes.metatrader4.terminal.PreferencesBase` یک singleton می‌سازد، مسیر را با `fr2.m4649u()` پایه‌گذاری می‌کند، نام `preferences` را اضافه می‌کند و فایل `/preferences.dat` را به `preferencesLoad` می‌دهد. شواهد مستقیم در `PreferencesBase.java:14-30` و `/home/ubuntu/mt4_decompiled/smali/net/metaquotes/metatrader4/terminal/PreferencesBase.smali:55-126` است.

**[CONFIRMED]** `PreferencesBase` متدهای native برای `getBoolean`، `getLong`، `getString`، `putBoolean`، `putLong`، `putString` و بارگذاری/خاموش‌سازی preference دارد. این امضاها در `PreferencesBase.java:32-48` دیده می‌شوند.

**[UNKNOWN]** فرمت دقیق `preferences.dat`، محل نهایی resolve‌شدهٔ آن، نام کلیدهای native، رمزگذاری احتمالی و مقدارهای runtime از این فایل‌ها تعیین نشده است. وجود `libmt4.so` به‌تنهایی هیچ‌کدام از این موارد را تأیید نمی‌کند.

## یافته‌های chart و رنگ

**[CONFIRMED]** `ChartSettingsFragment` از `C0905a.historyChartGetCurrentColors()` یک `ChartColorInfo` می‌گیرد و فهرست قابل ویرایش را برای background، foreground، grid، bar up/down، bull/bear candle، chart line، volume، bid، ask، last و stop levels می‌سازد. شواهد در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/settings/ChartSettingsFragment.java:58-79` است.

**[CONFIRMED]** `ChartColorInfo` دوازده فیلد رنگی و فیلد `type` دارد. ثابت‌های طرح شامل `SCHEME_GREEN_ON_BLACK = 1`، `SCHEME_BLACK_ON_WHITE = 2`، `SCHEME_CUSTOM = 3` و `SCHEME_COLOR_ON_WHITE = 4` هستند. شواهد در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/types/ChartColorInfo.java:3-19` است.

**[CONFIRMED]** هنگام تأیید تنظیم رنگ، `ChartSettingsFragment` برای طرح custom مقادیر را در یک `SharedPreferences` ناشناس با کلیدهای کوتاه `v` و `0` تا `13` می‌نویسد. نگاشت مستقیم در `ChartSettingsFragment.java:94-98` ثبت شده است: `0` foreground، `1` grid، `2` volume، `3` chartUp، `4` chartDown، `5` bullCandle، `6` bearCandle، `7` chartLine، `8` bid، `9` ask، `10` last، `11` stopLevel، `12` background و `13` type؛ `v` برابر `1` نوشته می‌شود.

**[CONFIRMED]** `ChartSettingsFragment` چهار label طرح رنگ را از resource stringها می‌سازد: `chart_color_scheme_light`، `chart_color_scheme_black`، `chart_color_scheme_white` و `chart_color_scheme_custom`. شواهد در `ChartSettingsFragment.java:141-162` و `res/values/strings.xml:182-188` است.

**[CONFIRMED]** کلاس `ColorsPallet` یک palette ثابت 60 رنگی را در آرایهٔ `f13324h` دارد و آن را در شبکهٔ 6 ستون در 10 ردیف رسم می‌کند. شواهد در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/indicators/view/ColorsPallet.java:24-91` است.

**[CONFIRMED]** `ColorsPallet` برای انتخاب رنگ از `R.drawable.ic_check_color` استفاده می‌کند و با `Color.red/green/blue` نزدیک‌ترین رنگ palette را برای نمایش selection پیدا می‌کند. شواهد در `ColorsPallet.java:55-91` و `184-213` است.

**[CONFIRMED]** منابع رنگی XML شامل رنگ‌های عمومی و نمودار هستند. نمونه‌های مستقیم در `/home/ubuntu/mt4_decompiled/source/resources/res/values/colors.xml:32-45,164-174,258-281,813-853,888-891` شامل `blue_0` تا `blue_9`، رنگ‌های buy/sell، grayها، رنگ‌های separator، و `tick_chart_ask=#f84444`، `tick_chart_bid=#419cff`، `tick_chart_sl=#e21d1d` و `tick_chart_tp=#7caf00` است.

**[CONFIRMED]** منابع night برای برخی رنگ‌ها تعریف جدا دارند. نمونه‌های مستقیم در `/home/ubuntu/mt4_decompiled/source/resources/res/values-night/colors.xml:22-27,147-186` شامل separatorها، رنگ متن، پس‌زمینهٔ tick chart و volume است. این فایل رنگ‌های night را با hash `46e7da94aa03995a7454af726f740c85cae9aa6b3f352ce9e241979e48bc6744` دارد.

**[INFERRED]** وجود `values-night` و stringهای `settings_theme_system/light/dark` نشان می‌دهد بسته برای تفاوت‌های روشن/تیره resource دارد. این موضوع وجود resource variant را تأیید می‌کند، اما انتخاب نهایی theme در هر دستگاه یا همهٔ تغییرات runtime را تأیید نمی‌کند.

## یافته‌های strings و localization

**[CONFIRMED]** فایل انگلیسی `/home/ubuntu/mt4_decompiled/source/resources/res/values/strings.xml` شامل labelها و توضیح‌های chart است؛ از جمله `chart_show_ohlc`، `chart_show_datawindow`، `chart_show_volumes`، `chart_trade_levels`، `chart_separators`، `ask_line` و labelهای رنگ. hash فایل `1fc088677f081d426474a88ccf224707f7df060aef75abf05a1f557952de2924` است.

**[CONFIRMED]** فایل فارسی `/home/ubuntu/mt4_decompiled/source/resources/res/values-fa/strings.xml` وجود دارد و labelهای تنظیمات نمودار، تم، اعلان، خبر، قفل صفحه و رابط تبلت را شامل می‌شود. نمونه‌ها در `values-fa/strings.xml:140-178,387-399,502-506,973-986` دیده می‌شوند. hash فایل `6367ad1df0e930d0f1b92e3fa40da52390a53b74d5ea58e2b43a787a91194594` است.

**[CONFIRMED]** تعداد directoryهای locale با الگوی `values*` برابر 137 است. این عدد شامل variantهای density، night، orientation و اندازهٔ صفحه نیز می‌شود و بنابراین تعداد زبان‌ها نیست.

**[INFERRED]** وجود `values-fa` و چندین directory زبان/منطقه‌ای نشان می‌دهد برنامه برای localization گسترده بسته‌بندی شده است. تعداد زبان‌های واقعی، fallback هر string و کیفیت ترجمه از شمارش directoryها قابل استنتاج قطعی نیست.

**[UNKNOWN]** هیچ نتیجه‌ای دربارهٔ stringهای تولیدشده از server، متن‌هایی که فقط در native یا resourceهای فشرده هستند، یا تفاوت کامل همهٔ localeها ارائه نمی‌شود؛ این موارد در دامنهٔ این بررسی به‌طور کامل قابل تعیین نبودند.

## assetها و منابع تصویری/صوتی

**[CONFIRMED]** assetهای مستقیم شامل چهار فونت در `assets/fonts`: `Roboto-Regular.ttf`، `Roboto-Bold.ttf`، `RobotoCondensed-Regular.ttf` و `RobotoCondensed-Bold.ttf`؛ چهار فایل صوتی در `assets/sound`: `alert.wav`، `err.wav`، `ok.wav` و `timeout.wav`؛ یک `bad_domains.txt` در `assets/lists`؛ و 125 فایل HTML چندزبانه در `assets/mail` است.

**[CONFIRMED]** hash فونت‌ها به‌ترتیب عبارت‌اند از: `Roboto-Regular.ttf` = `f87925e2be4c38abba7920ec54e5634f0538ba6368d758e4da300d9af12c9d27`، `Roboto-Bold.ttf` = `9287925cae90ac480804094ff0876832065e2db116470da1f524d79ed9c18b70`، `RobotoCondensed-Regular.ttf` = `f66f4e3088a52aa5e685a45d9a532c28d8de4bf1cf267586961018e5af488ec8` و `RobotoCondensed-Bold.ttf` = `ae01d956edc5a944ebbbd0c1d344b03973ab634419bc06093ce89f737e7e6e9a`.

**[CONFIRMED]** hash صوت‌ها عبارت‌اند از: `alert.wav` = `0bc8316444298a865c06bd54881d25ba2ee54930f0a15b92a38fc6bfe206ecdf`، `err.wav` = `49998ec981bb7c20d2b299cfc99af3f43113d3464d6b9245091bee3b69528d4e`، `ok.wav` = `2a8d3c5d29d6fb002bf3cd0496fa03317c5250c1484d8dd9d9c78ff1cf194d63` و `timeout.wav` همان hash `err.wav` را دارد.

**[CONFIRMED]** نمونه‌های تصویری decodeشده شامل `drawable-mdpi/ic_logo.png` با ابعاد 212×213 و hash قابل بازتولید از فایل، `drawable-mdpi/ic_check_color.png` با ابعاد 32×32 و `drawable-mdpi/ic_menu_settings_black.png` با ابعاد 32×32 هستند. `ColorsPallet` به‌صورت مستقیم `ic_check_color` را مصرف می‌کند.

**[CONFIRMED]** کتابخانه‌های native در دو ABI وجود دارند: `libmt4.so`، `libchannels.so` و `libdatastore_shared_counter.so` برای `arm64-v8a` و `armeabi-v7a`. نمونهٔ hashهای `libmt4.so` عبارت‌اند از `dec1eb8d8dc2b97d1860aa40e653ca2828438ac92a069c10fb4849ad305da772` در arm64 و `1a2613e5fb613286082f81152e8dcbfcfe54289111625d1a7feda0460c1fbd0e` در armeabi-v7a.

**[INFERRED]** نام assetهای `mail` مانند `welcome.*.htm`، `market.*.htm`، `signals.*.htm` و `virtualhosting.*.htm` نشان‌دهندهٔ قالب‌های HTML چندزبانهٔ از پیش بسته‌بندی‌شده است. از نام فایل نمی‌توان زمان مصرف، مسیر نمایش، یا منبع دادهٔ احتمالی متن را تعیین کرد.

**[UNKNOWN]** بررسی حاضر محتوای همهٔ HTMLها، اعتبارسنجی certificate assetها، و رفتار loader برای `bad_domains.txt` را تعیین نمی‌کند. این موارد خارج از حوزهٔ settings/resources مصرف‌شده در UI هستند مگر آن‌که به‌طور مستقیم به تنظیمات متصل شوند.

## شواهد مستقیم و hashهای کلیدی

| مورد | مسیر | شواهد/Hash |
|---|---|---|
| APK اصلی | `/home/ubuntu/Downloads/metatrader4.apk` | SHA-256: `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6` |
| تنظیمات عمومی | `source/sources/net/metaquotes/metatrader4/tools/Settings.java` | `getSharedPreferences("mt4", 0)`، خطوط 78 و 115-161 |
| صفحهٔ تنظیمات | `source/sources/net/metaquotes/metatrader4/p016ui/settings/SettingsFragment.java` | ساخت گروه‌ها خطوط 182-212؛ کلیدها خطوط 254-493 |
| رنگ نمودار | `source/sources/net/metaquotes/metatrader4/p016ui/settings/ChartSettingsFragment.java` | فهرست رنگ خطوط 58-79؛ ذخیرهٔ custom خطوط 94-98 |
| مدل رنگ | `source/sources/net/metaquotes/metatrader4/types/ChartColorInfo.java` | scheme constants و فیلدهای رنگ |
| palette | `source/sources/net/metaquotes/metatrader4/p016ui/indicators/view/ColorsPallet.java` | آرایهٔ 60 رنگی و `ic_check_color` |
| native preferences | `source/sources/net/metaquotes/metatrader4/terminal/PreferencesBase.java` | بارگذاری `/preferences.dat` و متدهای native |
| strings انگلیسی | `source/resources/res/values/strings.xml` | SHA-256: `1fc088677f081d426474a88ccf224707f7df060aef75abf05a1f557952de2924` |
| strings فارسی | `source/resources/res/values-fa/strings.xml` | SHA-256: `6367ad1df0e930d0f1b92e3fa40da52390a53b74d5ea58e2b43a787a91194594` |
| colors انگلیسی | `source/resources/res/values/colors.xml` | SHA-256: `eeecb01e7f74e2045e98f4dfe1bcdc245f3bb92e1ac23dfa824a977bb22798dc` |
| colors night | `source/resources/res/values-night/colors.xml` | SHA-256: `46e7da94aa03995a7454af726f740c85cae9aa6b3f352ce9e241979e48bc6744` |
| settings layout | `source/resources/res/layout/fragment_settings.xml` | SHA-256: `5c853f8aa1a9364d9dab2b08be689612a7ca94eadd81e73574ad7db1985dd76c` |
| chart settings layout | `source/resources/res/layout/fragment_chart_settings.xml` | SHA-256: `330a24cc67ef4ba920db8353cc1c061c9e42a5dd5511326d658681d2c09f2ff6` |

فرمان بازتولید hashهای جدول:

```bash
sha256sum \
 /home/ubuntu/Downloads/metatrader4.apk \
 /home/ubuntu/mt4_decompiled/source/resources/res/values/strings.xml \
 /home/ubuntu/mt4_decompiled/source/resources/res/values-fa/strings.xml \
 /home/ubuntu/mt4_decompiled/source/resources/res/values/colors.xml \
 /home/ubuntu/mt4_decompiled/source/resources/res/values-night/colors.xml \
 /home/ubuntu/mt4_decompiled/source/resources/res/layout/fragment_settings.xml \
 /home/ubuntu/mt4_decompiled/source/resources/res/layout/fragment_chart_settings.xml
```

## implications برای وب

**[INFERRED]** برای بازسازی وب، مدل تنظیمات می‌تواند حداقل چهار گروه داشته باشد: quotes، chart، notifications/news و interface. این دسته‌بندی از گروه‌های `SettingsFragment` و stringهای متناظر به دست می‌آید.

**[INFERRED]** صفحهٔ chart در وب به state جداگانه برای طرح رنگ و 12 مؤلفهٔ قابل ویرایش نیاز دارد. نگاشت داخلی کلیدهای کوتاه `0` تا `13` بهتر است در لایهٔ وب با نام‌های معنادار ذخیره شود و فقط در صورت نیاز به سازگاری با دادهٔ مهاجرتی نگاشت عددی حفظ شود.

**[CONFIRMED]** assetهای پایهٔ قابل استفاده برای طراحی رابط شامل فونت‌های Roboto/Roboto Condensed، آیکون settings، آیکون check رنگ و resourceهای light/night هستند. این نتیجه فقط دربارهٔ وجود فایل‌ها است؛ مجوز بازتوزیع یا مناسب‌بودن حقوقی برای وب از APK استخراج نشده است.

**[INFERRED]** وب می‌تواند variantهای light/dark و system را از روی `values-night` و stringهای theme مدل کند. مقدار پیش‌فرض نهایی، اولویت تنظیم کاربر و رفتار تغییر theme در زمان اجرا در این بررسی مشخص نشده است.

**[UNKNOWN]** endpoint، قرارداد server، همگام‌سازی بین دستگاه‌ها، مهاجرت preferenceها، persistence سمت سرور، و معنای عملی کلیدهای native برای وب از این شواهد قابل تعیین نیست و در این گزارش حدس زده نشده است.

## محدودیت‌ها و نبود اجرای runtime

**[CONFIRMED]** APK اجرا نشد. بنابراین مقدارهای فعلی preference، ترتیب واقعی render، رفتار در نسخه‌های Android مختلف، تغییر تم در runtime، تعامل واقعی palette، و مسیر ذخیرهٔ نهایی native مشاهده نشده است.

**[CONFIRMED]** بخش مهمی از chart و persistence در متدهای `native` مانند `historyChartGetCurrentColors`، `historyChartColorScheme`، `historyChartOHLC`، `historyChartVolumes` و `historyChartSeparator` در `TerminalHistory.smali:798-909` قرار دارد. فقط امضای متد و call site مشاهده شد، نه پیاده‌سازی native.

**[UNKNOWN]** از روی منابع decodeشده نمی‌توان مشخص کرد کدام drawable یا string واقعاً در همهٔ مسیرهای UI استفاده می‌شود. وجود resource با مصرف runtime یکی نیست.

**[UNKNOWN]** مقدارهای پیش‌فرض chart، palette نهایی در هر scheme، محل واقعی فایل preferences و schema داخلی `preferences.dat` تعیین نشده‌اند.

## فهرست موارد نامشخص

1. **[UNKNOWN]** رفتار runtime و مقدارهای فعلی همهٔ کلیدهای `SharedPreferences("mt4")`.
2. **[UNKNOWN]** پیاده‌سازی native و schema فایل `preferences.dat`.
3. **[UNKNOWN]** endpointها، منطق server، sync و persistence سمت سرور.
4. **[UNKNOWN]** تفاوت رفتاری همهٔ localeها و fallbackهای Android.
5. **[UNKNOWN]** استفادهٔ واقعی هر asset HTML، sound، font و drawable در مسیرهای اجرایی.
6. **[UNKNOWN]** مجوز حقوقی بازاستفاده از assetهای MetaTrader 4 در وب.
7. **[UNKNOWN]** مقادیر واقعی رنگ schemeهای غیر custom و تفاوت آن‌ها بین ABIها.
8. **[UNKNOWN]** نتیجهٔ accessibility، contrast و ابعاد responsive در دستگاه‌های واقعی.

## فرمان‌های اصلی بازتولید

```bash
# hash APK
sha256sum /home/ubuntu/Downloads/metatrader4.apk

# جست‌وجوی کلیدهای تنظیمات
 grep -nE 'Settings\\.|SharedPreferences|put(Boolean|Int|Long|String)|get(Boolean|Int|Long|String)' \
 /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/settings/SettingsFragment.java \
 /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/tools/Settings.java

# جست‌وجوی APIهای native chart
 grep -nE '^\\.method.*native.*historyChart' \
 /home/ubuntu/mt4_decompiled/smali/net/metaquotes/metatrader4/terminal/TerminalHistory.smali

# inventory منابع
 find /home/ubuntu/mt4_decompiled/source/resources/res -type f | wc -l
 find /home/ubuntu/mt4_decompiled/source/resources/assets -type f | wc -l

# hash assetهای فونت و صدا
 find /home/ubuntu/mt4_decompiled/source/resources/assets/fonts \
      /home/ubuntu/mt4_decompiled/source/resources/assets/sound \
      -type f -print0 | sort -z | xargs -0 sha256sum
```
