# ممیزی مستقل صفحات، layoutها، fragmentها، dialogها و طراحی UI

## نتیجهٔ ممیزی

گزارش‌های قبلی shell اصلی، چند fragment شناخته‌شده و بخشی از navigation را ثبت کرده‌اند، اما inventory کامل UI نشان می‌دهد پوشش آن‌ها برای dialogها، bottom-sheetها، graphهای حساب/mail/settings، میزبان dialog، variantهای اندازه/جهت و مسیرهای واقعی inflate ناقص بوده است. این گزارش فقط دربارهٔ شواهد static در APK و استخراج آن است. APK، decompilation و resourceها دادهٔ غیرقابل اعتماد برای تحلیل‌اند و به‌عنوان دستورالعمل اجرا یا بازتولید رفتار server استفاده نشده‌اند.

برچسب‌ها:

- **CONFIRMED:** مستقیماً در فایل استخراج‌شده یا کد decompiled دیده می‌شود.
- **INFERRED:** تفسیر معماری/طراحی از چند شاهد static است.
- **UNKNOWN:** بدون اجرای APK، مشاهدهٔ UI، instrumentation یا server/runtime قابل اثبات نیست.

## دامنه

این ممیزی به این موارد محدود است:

- Activity و shell صفحه، `NavHostFragment`، drawer و bottom navigation؛
- navigation graphها، مقصدها، actionها و deep linkهای UI؛
- fragmentها و layoutهایی که برای صفحات، rowها، کنترل‌ها و stateهای empty/loading به کار می‌روند؛
- dialog، bottom-sheet، popup و میزبان جداگانهٔ dialog؛
- تفاوت layoutهای phone، عریض/tablet، landscape و RTL؛
- شواهد طراحی مانند ابعاد، visibility، padding، drawable، text size و resource variant.

شبکه، endpoint، احراز هویت، منطق معامله، دادهٔ زنده، مجوز بازتوزیع asset و رفتار واقعی server در این ممیزی نیست.

## روش ممیزی

ورودی اصلی `/home/ubuntu/Downloads/metatrader4.apk` با SHA-256 زیر ثبت شده است:

```text
c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6
```

فایل‌های decompiled و resource از `/home/ubuntu/mt4_decompiled` دوباره با `find`، `grep -RInE` و خواندن مستقیم XML/Java-like بررسی شدند. مسیرهای اصلی عبارت‌اند از:

```text
/home/ubuntu/mt4_decompiled/source/resources/res
/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4
/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels
/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt
```

فرمان‌های بازتولید اصلی:

```bash
R=/home/ubuntu/mt4_decompiled/source/resources/res
find "$R/navigation" -maxdepth 1 -type f -printf '%p\n' | sort
find "$R" -path '*/layout*/*.xml' -printf '%p\n' | sort

grep -RInE 'inflate\(R\.layout\.|setContentView\(R\.layout\.' \
  /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui

grep -RInE 'class .*Dialog|DialogFragment|BottomSheet|setContentView\(' \
  /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes

nl -ba /home/ubuntu/mt4_decompiled/source/resources/res/navigation/accounts.xml
nl -ba /home/ubuntu/mt4_decompiled/source/resources/res/navigation/charts.xml
nl -ba /home/ubuntu/mt4_decompiled/source/resources/res/navigation/channels.xml
nl -ba /home/ubuntu/mt4_decompiled/source/resources/res/navigation/mailbox.xml
nl -ba /home/ubuntu/mt4_decompiled/source/resources/res/navigation/mt4.xml
```

تعداد فایل‌های layout و resource به‌تنهایی مصرف runtime را ثابت نمی‌کند؛ چون resourceهای کتابخانه‌ای و variantها نیز در extraction حاضرند.

## یافته‌های جدید قطعی

### ۱. graphهای navigation بیش از فهرست قبلی مقصد دارند

**CONFIRMED — graph حساب‌ها:** `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/accounts.xml:3-108` مقصدهای `AccountsFragment`، `OTPPassword`، `OTPFragment`، `OTPBindFragment`، `ChangePasswordFragment`، `AccountTypeFragment`، `AccountDetailsFragment`، `AccountParamsFragment`، `LoginFragment`، `ServersListFragment`، `BrokerInfoFragment` و `AllocDemoAccountFragment` را ثبت می‌کند. همین graph در خطوط `103-108` دو مقصد از نوع `<dialog>` برای `EULAFragment` و `OpenAccountFragment` دارد. وجود مقصد graph قطعی است؛ قابل مشاهده‌بودن آن در هر وضعیت حساب قطعی نیست.

**CONFIRMED — graph تنظیمات/about:** `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/mt4.xml:3-22` مقصدهای `SettingsFragment`، `AboutFragment`، `ContactDevFragment` و مقصد `<dialog>` به نام `JetpackDialog` را ثبت می‌کند. گزارش قبلی settings را از منظر preference بررسی کرده بود، اما مقصد dialog در graph را جداگانه فهرست نکرده بود.

**CONFIRMED — graph mailbox:** `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/mailbox.xml:3-32` سه fragment `MailListFragment`، `SendMailFragment` و `MailFragment` را با actionهای رفت‌وبرگشت ثبت می‌کند. این مدرک مسیر view/send را به‌صورت graph نشان می‌دهد؛ دریافت یا ارسال موفق mail را ثابت نمی‌کند.

**CONFIRMED — graph نمودار:** `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/charts.xml:3-94` علاوه بر `ChartsFragment` و `ChartSettingsFragment`، مقصدهای `IndicatorParamsFragment`، `IndicatorsFragment`، `IndicatorLevelsFragment`، `ObjectsFragment`، `ObjectInfoFragment`، `ObjectAddFragment`، `ObjectLevelsFragment` و `ChartWindowsFragment` را با actionهای مشخص ثبت می‌کند. این graph حضور destination و action را ثابت می‌کند، نه اینکه همهٔ آن‌ها در runtime فعال باشند.

**CONFIRMED — graph channels:** `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/channels.xml:3-82` `ChatDialogsFragmentMt5` را start destination قرار می‌دهد، graphهای `chat_create` و `chat_properties` را include می‌کند، و مقصدهای login، choose-chat، messages، push messages، search، banned users، language list و dialogهای channel را ثبت می‌کند. deep linkهای `app://net.metaquotes.channels/...` در خطوط `25-28`، `38-39` و `80-81` resource شده‌اند.

### ۲. shell اصلی یک میزبان dialog جدا دارد

**CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main.xml:7-109` علاوه بر `content` در خطوط `15-21`، یک `FragmentContainerView` با شناسهٔ `content_dialog` در خطوط `102-107` دارد که `NavHostFragment` است و `visibility="gone"` دارد. `activity_main_width.xml:6-23` همین دو میزبان را برای پوستهٔ عریض نگه می‌دارد. بنابراین طراحی static فقط یک content region ساده نیست؛ یک لایهٔ ناوبری/نمایش dialog جدا نیز در shell تعریف شده است.

**INFERRED:** `content_dialog` احتمالاً برای ارائهٔ dialog destinationها یا overlayهای navigation استفاده می‌شود، چون نام، نوع `NavHostFragment` و visibility آن با graphهای دارای `<dialog>` هم‌راستاست. این تفسیر، زمان نمایش، z-order نهایی، modal بودن، dismiss با back یا رفتار touch خارج از پنجره را ثابت نمی‌کند.

### ۳. تفاوت phone و عریض دقیق‌تر از وجود دو فایل layout است

**CONFIRMED:** در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java:1005-1009` بر اساس `gb2.f8639l` بین `R.layout.activity_main_width` و `R.layout.activity_main` انتخاب می‌شود.

**CONFIRMED:** در `activity_main.xml:22-100` bottom bar با ارتفاع `49dp`، شش شناسهٔ bottom bar و indicator عددی chat تعریف شده است. در `activity_main.xml:110-126` drawer با `layout_gravity="start"` و `maxWidth="280dp"` وجود دارد.

**CONFIRMED:** `activity_main_width.xml:2-23` ریشهٔ `ConstraintLayout` دارد و فقط `content`، `content_dialog` و `view_biometric_locker` را نگه می‌دارد؛ bottom bar و drawer در این layout وجود ندارند.

**INFERRED:** اختلاف phone/عریض یک تغییر صرفاً اندازه‌ای نیست؛ shell navigation در دو حالت متفاوت است. از static evidence نمی‌توان breakpoint دقیق، منطق انتخاب tablet، یا اینکه کاربر چگونه بین دو shell جابه‌جا می‌شود را تعیین کرد.

### ۴. مسیرهای inflate صفحات گسترده‌تر از فهرست قبلی است

**CONFIRMED:** مسیرهای مستقیم inflate در کد decompiled شامل نمونه‌های زیر است:

| حوزه | کلاس و متد/خط | layout مستقیم |
|---|---|---|
| حساب | `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/accounts/AccountsFragment.java:127`, `onCreateView` | `fragment_accounts` |
| ورود | `.../accounts/LoginFragment.java:127`, `onCreateView` | `fragment_login` |
| سرورها | `.../accounts/ServersListFragment.java:87`, `onCreateView` | `fragment_servers` |
| نمودار | `.../charts/ChartsFragment.java:1015`, `onCreateView` | `fragment_charts` |
| پنجره‌های نمودار | `.../charts/ChartWindowsFragment.java:138`, `onCreateView` | `fragment_chart_windows` |
| اندیکاتور | `.../indicators/IndicatorsFragment.java:77`, `onCreateView` | `fragment_indicators_list` |
| سطوح اندیکاتور | `.../indicators/IndicatorLevelsFragment.java:163`, `onCreateView` | `fragment_indicator_params` |
| object | `.../objects/ObjectsFragment.java:108`, `onCreateView` | `fragment_object` |
| معامله | `.../trade/TradeFragment.java:326`, `onCreateView` | `fragment_trade` |
| سفارش | `.../trade/OrderFragment.java:631`, `onCreateView` | `fragment_order` |
| ارسال سفارش | `.../trade/OrderSendFragment.java:135`, `onCreateView` | `fragment_order_send` |
| بستن با معاملهٔ دیگر | `.../trade/OrderCloseByFragment.java:55`, `onCreateView` | `fragment_order_close_by` |
| تاریخچه | `.../history/HistoryFragment.java:251`, `onCreateView` | `fragment_history` |
| news | `.../news/fragments/NewsListFragment.java:161`, `NewsCategoriesFragment.java:88`, `NewsFragment.java:154` | `fragment_news_list`, `fragment_news_categories`, `fragment_news` |
| mail | `.../mail/MailListFragment.java:155`, `SendMailFragment.java:103`, `MailFragment.java:126` | سه layout متناظر mail |
| journal | `.../journal/JournalFragment.java:138` | `fragment_journal` یا `fragment_journal_wide` |
| watchlist | `.../selected/SelectedFragment.java:250`, `SelectedEditFragment.java:96` | `fragment_selected_symbols`, `fragment_selected_symbols_edit` |
| symbol | `.../symbols/SymbolsFragment.java:94`, `SymbolsFoldersFragment.java:96`, `SymbolInfoFragment.java:89` | سه layout متناظر symbol |
| settings | `.../settings/SettingsFragment.java:137`, `ChartSettingsFragment.java:86` | `fragment_settings`, `fragment_chart_settings` |

فرمان `grep` بالا این فهرست را دوباره تولید می‌کند. وجود inflate فقط اتصال source به resource را ثابت می‌کند؛ render موفق، اندازهٔ نهایی و state داده را ثابت نمی‌کند.

### ۵. dialogها، bottom-sheetها و popupها در گزارش قبلی کم‌شمارش شده‌اند

**CONFIRMED — مقصدهای dialog در navigation:** `EULAFragment` و `OpenAccountFragment` در `accounts.xml:103-108` و `JetpackDialog` در `mt4.xml:19-22` با عنصر `<dialog>` ثبت شده‌اند. `RiskWarningDisclaimerDialog` نیز در `trade.xml:23-26` با label و class مشخص آمده است.

**CONFIRMED — implementationهای dialog:**

- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/dialogs/JetpackDialog.java:43` کلاس `JetpackDialog` را نشان می‌دهد و `:92`، `R.layout.dialog_jetpack` را inflate می‌کند.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/trade/RiskWarningDisclaimerDialog.java:19` کلاس disclaimer را نشان می‌دهد و `:27`، `R.layout.fragment_disclaimer` را inflate می‌کند.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/eula/EULAFragment.java:94`، `R.layout.dialog_eula` را inflate می‌کند.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/ChatLoginDialog.java:67` و `ChatCropDialog.java:40` دو کلاس dialog حوزهٔ Channels را نشان می‌دهند.
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/ChatPropertiesFragment.java:612` به `setContentView(inflate)` برای یک پنجرهٔ UI اشاره می‌کند؛ نوع و lifecycle کامل آن به‌دلیل نام‌های decompiler در این فایل قطعی نیست.

**CONFIRMED — resource surface dialog/sheet:** فایل‌های app-specific زیر در `source/resources/res/layout` وجود دارند: `dialog_datetime.xml`، `dialog_eula.xml`، `dialog_jetpack.xml`، `dialog_rate.xml`، `dialog_requote.xml`، `custom_dialog.xml`، `fragment_custom_period_dialog.xml`، `bottom_sheet_chat_add_users.xml`، `bottom_sheet_chat_attachment.xml`، `bottom_sheet_chat_complaint.xml`، `bottom_sheet_chat_details.xml`، `bottom_sheet_chat_details_edit.xml`، `bottom_sheet_chat_image_crop.xml`، `bottom_sheet_chat_profile.xml` و `bottom_sheet_language_list.xml`.

**INFERRED:** این resourceها نشان می‌دهند سطح UI شامل modalها، bottom-sheetها، popup/context menu و فرم‌های چندمرحله‌ای است، نه فقط page/fragment تمام‌صفحه. از نام resource به‌تنهایی نمی‌توان گفت کدام مورد در این build reachable یا در کدام account state فعال است.

### ۶. variantهای UI و RTL در inventory قبلی کم‌نمایی شده‌اند

**CONFIRMED:** variantهای خارج از `layout/` در extraction شامل `/res/layout-land/material_clock_period_toggle_land.xml`، `/res/layout-land/material_timepicker.xml`، `/res/layout-land/mtrl_picker_header_dialog.xml`، `/res/layout-ldrtl/record_language.xml`، `/res/layout-sw400dp/record_chat_dialog.xml` و `/res/layout-sw600dp/design_layout_snackbar.xml` است. variantهای `layout-v26` و `layout-watch` نیز حاضرند.

**CONFIRMED:** source کد در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/journal/JournalFragment.java:138` میان `fragment_journal_wide` و `fragment_journal` انتخاب می‌کند. `TabletChartsFragment.java:125` نیز `tablet_chart` را inflate می‌کند. این دو شاهد مستقیم برای تفاوت طراحی wide/tablet هستند.

**INFERRED:** بخشی از responsive behavior با resource qualifier و بخشی با branch کد پیاده شده است. static analysis تعیین نمی‌کند Android در چه اندازه/رزولوشنی کدام variant را انتخاب می‌کند، یا آیا همهٔ variantها با یکدیگر layout سالم دارند.

### ۷. جزئیات بصری مستقیم قابل ثبت‌اند، اما parity بصری نیست

**CONFIRMED:** `activity_main.xml:24-26` background bottom bar و ارتفاع `49dp` را ثبت می‌کند؛ `:30-36` و `:40-68` padding متفاوت iconهای bottom bar را نشان می‌دهد؛ `:83-98` برای numeric indicator اندازهٔ متن `11.5sp`، حداقل عرض `16.5dp`، ارتفاع `17dp` و visibility اولیهٔ `gone` دارد.

**CONFIRMED:** `activity_main.xml:118-126` برای `menu_list`، background drawer، padding پایین `8dp`، نبود divider و `choiceMode="singleChoice"` را ثبت می‌کند.

**CONFIRMED:** گزارش قبلی برای `toolbar.xml` و `TabBar.java` شواهد مناسبی داشت، اما این شواهد فقط specification static style/layout هستند.

**UNKNOWN:** رنگ نهایی پس از theme resolution، font fallback، اندازهٔ واقعی روی device، clipping، animation، pressed/selected state در runtime، accessibility tree، contrast مؤثر و pixel parity قابل اثبات نیستند.

## کمبودهای گزارش‌های قبلی

1. **CONFIRMED — پوشش ناقص dialog graph:** گزارش `02-screens-navigation-ui.md` عمدتاً pageها و shell را فهرست کرده، اما `<dialog>`های `accounts.xml:103-108` و `mt4.xml:19-22` و distinction آن‌ها از fragment را در فهرست صفحه‌ها نیاورده است.
2. **CONFIRMED — omission میزبان dialog:** `content_dialog` در `activity_main.xml:102-107` و `activity_main_width.xml:16-21` در گزارش قبلی به‌عنوان لایهٔ مستقل بررسی نشده است.
3. **CONFIRMED — omission graphهای account/mail/mt4:** گزارش قبلی به نام‌های fragment اشاره دارد، ولی action و مقصدهای دقیق `accounts.xml`، `mailbox.xml` و `mt4.xml` را به‌صورت مستقل مستند نکرده است.
4. **CONFIRMED — شمارش ناقص رفتار layout:** inventory گزارش قبلی عمدتاً layoutهای اصلی را شمرده است. `layout-land`، `layout-ldrtl`، `layout-sw400dp`، `layout-sw600dp`، `tablet_chart` و branch wide journal باید جدا گزارش شوند.
5. **CONFIRMED — کمبود dialog/bottom-sheet inventory:** resourceهای app-specific شامل چندین bottom-sheet و dialog هستند، ولی گزارش قبلی آن‌ها را به یک فهرست exhaustive با مسیر و نوع UI تبدیل نکرده است.
6. **INFERRED — تعمیم بیش از حد به مدل وب:** عباراتی مانند اینکه وب باید حتماً routeهای مشخص، shell responsive یا parity کامل gesture داشته باشد، specification پیشنهادی‌اند؛ از وجود resource یا graph نمی‌توان الزام محصول وب را نتیجه گرفت.
7. **INFERRED — نگاشت label به رفتار:** نام‌هایی مانند `menu_new_order`، `menu_chart_period` یا `ChatLoginDialog` surface UI را نشان می‌دهند، ولی موفقیت login، بازشدن سفارش، اعمال timeframe یا نمایش chat را اثبات نمی‌کنند.

## اصلاحات لازم

- در گزارش‌های UI، فهرست destinationها را از فهرست resourceها جدا کنید و برای هر مورد نوع `fragment`، `dialog`، `include` یا widget را بنویسید.
- `accounts.xml`، `mt4.xml`، `mailbox.xml` و `channels.xml` را به‌عنوان graphهای مستقل در evidence index اضافه کنید.
- `content` و `content_dialog` را به‌عنوان دو host جدا ثبت کنید و modal بودن یا dismiss را فقط پس از runtime capture ادعا کنید.
- تمام claims دربارهٔ «صفحهٔ موجود» را به «destination/resource موجود» اصلاح کنید، مگر اینکه مسیر inflate یا manifest/runtime reachability مستقیم وجود داشته باشد.
- توصیه‌های وب را با برچسب **INFERRED** نگه دارید و از عبارت‌های الزامی مانند «باید دقیقاً» یا «صفحهٔ فعال» بدون contract محصول/رونش runtime استفاده نکنید.
- برای variantها، qualifier، branch کد و layout پایه را جدا ثبت کنید. وجود `layout-sw600dp` کتابخانه‌ای را با variant اختصاصی MetaTrader قاطی نکنید.
- `RiskWarningDisclaimerDialog`، `EULAFragment`، `OpenAccountFragment` و `JetpackDialog` را از dialogهای Channels و resourceهای generic Material جدا کنید.
- برای ادعای رفتار واقعی UI، screenshot، accessibility dump، event trace و تست orientation/back/rotation لازم است؛ static source به‌تنهایی کافی نیست.

## محدودیت‌های غیرقابل‌رفع با static analysis

**UNKNOWN — نمایش واقعی:** بدون نصب و اجرای APK نمی‌توان ترتیب render، visibility نهایی، theme resolution، اندازهٔ واقعی، overlap، clipping یا animation را دید.

**UNKNOWN — navigation runtime:** XML graph action و destination را نشان می‌دهد، اما start graph نهایی، graph انتخاب‌شده توسط `MainActivity`، back stack، saved state، deep-link resolution و رفتار process death را تعیین نمی‌کند.

**UNKNOWN — reachability و feature gating:** وجود `ChatDialogsFragmentMt5`، dialog یا menu resource فعال‌بودن آن را در هر broker، account، locale یا build state ثابت نمی‌کند.

**UNKNOWN — dialog semantics:** static evidence نمی‌گوید dialog تمام‌صفحه است یا modal، با tap بیرون بسته می‌شود یا نه، دکمهٔ back چه می‌کند، و آیا keyboard/insets صحیح اعمال می‌شود.

**UNKNOWN — responsive outcome:** qualifierها و branchهای wide/tablet breakpoint، density، font scale، foldable/window size و نتیجهٔ layout در دستگاه واقعی را ثابت نمی‌کنند.

**UNKNOWN — accessibility و localization:** وجود string و layout برای content description، focus order، TalkBack semantics، truncation، RTL correctness و کیفیت ترجمه کافی نیست.

**UNKNOWN — decompiler fidelity:** کد Java-like خروجی decompilation است. نام‌های مبهم و بدنه‌های ناقص نباید بیشتر از XML، smali و call site مستقیم تفسیر شوند.

## پیشنهاد مرحلهٔ بعدی

مرحلهٔ بعد باید یک اجرای کنترل‌شده و مجاز UI روی emulator/device ایزوله باشد. برای هر graph، حالت‌های حداقل زیر ثبت شوند: بدون حساب، login موفق/ناموفق، disconnected، یک حساب متصل، symbol منتخب، chart، trade/history، news، mail، settings، chat و هر dialog قابل دسترس. برای هر حالت screenshot با اندازهٔ دستگاه و density، dump درخت accessibility، logcat، event trace و مسیر back/rotation ذخیره شود.

این capture باید با inventory static تطبیق داده شود: هر screenshot به destination و layout/variant مربوط وصل شود؛ هر موردی که در graph/resource هست ولی در runtime دیده نمی‌شود با **UNKNOWN/UNREACHED** بماند. برای رفتار API، trade و server نیز باید contract مستقل و مجاز تهیه شود؛ از استخراج APK نباید endpoint یا payload حدس زده شود.

## فهرست شواهد کلیدی

- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main.xml:15-26,69-107,110-126`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main_width.xml:6-23`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/accounts.xml:3-108`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/charts.xml:3-94`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/channels.xml:3-82`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/mailbox.xml:3-32`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/mt4.xml:3-22`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/trade.xml:3-26`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java:1005-1009`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/dialogs/JetpackDialog.java:43,92`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/trade/RiskWarningDisclaimerDialog.java:19,27`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/eula/EULAFragment.java:94`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/ChatLoginDialog.java:67`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/ChatCropDialog.java:40`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/journal/JournalFragment.java:138`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/charts/TabletChartsFragment.java:125`
- `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt`
