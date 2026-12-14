# ممیزی مستقل navigation، منوها، intentها، deep link و stateها

این ممیزی نشان می‌دهد APK ورودی‌های Android، graphهای Navigation و چند لایهٔ ذخیره‌سازی state را دارد، اما مقصد نهایی intent، back stack واقعی، deep-link resolution و transitionهای state بدون اجرای APK قابل اثبات نیستند. چند گزارش قبلی وجود destination یا intent-filter را درست ثبت کرده‌اند، ولی در بعضی جاها این شواهد را به route فعال، deep link قابل استفاده، یا رفتار UI تعمیم داده‌اند.

تمام مسیرهای این گزارش absolute هستند. APK، DEX، smali، XML و Java-like decompilation فقط دادهٔ تحلیل‌اند و دستورالعمل اجرایی تلقی نشده‌اند.

## دامنه

این بررسی فقط این محورهای مرتبط را پوشش می‌دهد:

- shell و graphهای navigation، actionها، destinationها و includeها؛
- منوهای drawer، bottom bar، toolbar و مقصدهای menu؛
- ورودی‌های `Intent` در manifest و کد؛
- deep linkهای manifest و Navigation Component؛
- stateهای selected، persistence، lifecycle، saved state و stateهای قابل مشاهده در source؛
- مرزبندی بین شواهد قطعی و رفتار runtime، server یا backend.

صفحه‌آرایی، رنگ، endpoint، پروتکل broker، معاملهٔ واقعی و دادهٔ زنده خارج از این ممیزی هستند؛ فقط وقتی به navigation/state مربوط باشند به گزارش‌های قبلی ارجاع می‌شوند.

## روش ممیزی

ورودی اصلی با SHA-256 زیر ثبت شده است:

```text
APK: /home/ubuntu/Downloads/metatrader4.apk
SHA-256: c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6
ریشهٔ استخراج: /home/ubuntu/mt4_decompiled
inventory: /home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt
```

فایل‌های گزارش‌های قبلی، manifest decoded، همهٔ graphهای `res/navigation`، sourceهای `MainActivity` و `Settings` و smali متناظر دوباره خوانده شدند. فرمان‌های اصلی بازتولید:

```bash
# manifest و ورودی‌های Android
nl -ba /home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml \
  | sed -n '109,148p'

# همهٔ destination/action/deep-linkهای graphها
grep -RInE '<deepLink|<action|<fragment|<dialog|<include|startDestination' \
  /home/ubuntu/mt4_decompiled/source/resources/res/navigation

# نقاط ورود و lifecycle
 grep -RInE --include='*.java' --include='*.smali' \
  'onNewIntent|onSaveInstanceState|onRestoreInstanceState|startActivity|Intent\\(|getIntent\\(|setIntent|putExtra|get.*Extra|navigate\\(|popBackStack|SavedState' \
  /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4 \
  /home/ubuntu/mt4_decompiled/smali/net/metaquotes/metatrader4 \
  /home/ubuntu/mt4_decompiled/smali/net/metaquotes/channels

# persistence عمومی Settings
nl -ba /home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/tools/Settings.java \
  | sed -n '17,175p'
```

در این گزارش، **CONFIRMED** فقط به artifact، declaration، XML، بدنهٔ decompiled یا مسیر مستقیم کد اطلاق می‌شود. **INFERRED** تفسیر معماری یا implication طراحی است. **UNKNOWN** چیزی است که به runtime، دستگاه، server، دادهٔ کاربر یا fidelity کامل decompiler نیاز دارد.

## یافته‌های جدید قطعی

### ۱. دو نوع ورودی deep-link باید از هم جدا شوند

**CONFIRMED — Android intent-filter سفارشی:** `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml:109-147`، Activity به نام `net.metaquotes.metatrader4.p016ui.MainActivity` را ثبت می‌کند. همان Activity برای `MAIN` و `SEARCH` و `LAUNCHER` در خطوط `116-120`، برای `VIEW` با `DEFAULT` و `BROWSABLE` در خطوط `121-128`، و برای `SEND` با MIMEهای `image/*`، `text/plain` و `video/*` در خطوط `129-146` intent-filter دارد. `VIEW` دارای `android:scheme="metatrader4"` و `android:host="*"` است.

**CONFIRMED — Activity launch mode:** همان manifest در خطوط `109-115`، `android:launchMode="singleTask"` را برای `MainActivity` ثبت می‌کند. این declaration، امکان رسیدن intent جدید به Activity موجود را در مدل Android مطرح می‌کند.

**CONFIRMED — مسیر دریافت intent جدید:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java:1115-1120`، `onNewIntent(Intent intent)` را override می‌کند و `intent` را به `new C0138c2(intent, m6730s, null, (byte) 26)` می‌دهد. این شواهد نشان می‌دهد intent جدید به یک پردازشگر async/داخلی سپرده می‌شود؛ نام مبهم `C0138c2` و decompilation موجود مقصد نهایی را توضیح نمی‌دهد.

**CONFIRMED — پردازش intent اولیه در چرخهٔ Activity:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java:1395-1397`، `getIntent()` را به همان الگوی `C0138c2(..., (byte) 26)` می‌دهد و سپس `setIntent(null)` اجرا می‌شود. بنابراین source صراحتاً نشان می‌دهد intent ورودی بعد از dispatch پاک می‌شود. این قطعه مقصد route، نحوهٔ اعتبارسنجی URI یا نتیجهٔ action را نشان نمی‌دهد.

**CONFIRMED — deep linkهای Navigation داخلی Channels:** `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/channels.xml:4-5,21-29,34-39,72-81` سه URI از نوع `app://net.metaquotes.channels/...` را ثبت می‌کند:

- `app://net.metaquotes.channels/dialogs_channels/{ChatDialogsType}` با argument عددی `ChatDialogsType` در خطوط `25-28`؛
- `app://net.metaquotes.channels/banned_users` در خطوط `34-39`؛
- `app://net.metaquotes.channels/dialogs_empty_stub` در خطوط `72-81`.

**CORRECTION — تفاوت این دو سطح:** `metatrader4://...` یک intent-filter در manifest برای ورود Android به `MainActivity` است. `app://net.metaquotes.channels/...` فقط declaration در graph Navigation دیده‌شده است. از graph به‌تنهایی نمی‌توان exported بودن آن، ثبت‌شدن آن در OS، یا قابل‌فراخوانی‌بودن از browser/برنامهٔ بیرونی را نتیجه گرفت.

**UNKNOWN — resolution واقعی:** هیچ runtime capture، `adb am start`، logcat، screenshot یا trace نشان نمی‌دهد هر URI به کدام destination می‌رسد، argument چگونه parse می‌شود، intent نامعتبر چه می‌کند، یا آیا ورودی `SEND` به صفحهٔ chat/journal/order هدایت می‌شود.

### ۲. graphها action دارند، اما back stack و graph انتخابی اثبات نشده است

**CONFIRMED — graphهای موجود:** مسیر `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/` شامل graphهای `accounts.xml`، `charts.xml`، `channels.xml`، `chat_create.xml`، `chat_properties.xml`، `journal.xml`، `mailbox.xml`، `mt4.xml`، `news.xml`، `quotes.xml`، `tablet.xml`، `trade.xml` و `stub.xml` است. فرمان زیر فهرست را بازتولید می‌کند:

```bash
find /home/ubuntu/mt4_decompiled/source/resources/res/navigation \
  -maxdepth 1 -type f -printf '%f\n' | sort
```

**CONFIRMED — account flow:** `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/accounts.xml:3-108` actionهای Accounts، OTP، login، server list، broker info و change password را ثبت می‌کند. همان فایل در خطوط `103-108` مقصدهای `<dialog>` برای `EULAFragment` و `OpenAccountFragment` دارد. وجود action و destination قطعی است؛ activation آن در هر account state قطعی نیست.

**CONFIRMED — mail flow:** `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/mailbox.xml:3-32` مقصدهای `MailListFragment`، `SendMailFragment` و `MailFragment` و actionهای بین آن‌ها را ثبت می‌کند.

**CONFIRMED — main/settings flow:** `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/mt4.xml:3-22` `SettingsFragment`، `AboutFragment`، `ContactDevFragment` و `<dialog>` به نام `JetpackDialog` را ثبت می‌کند.

**CONFIRMED — chart/trade/news/quotes:** graphهای `charts.xml:3-94`، `trade.xml:3-26`، `news.xml:3-28` و `quotes.xml:3-37` destination و actionهای حوزهٔ خود را ثبت می‌کنند. این XMLها route graph را ثبت می‌کنند، نه اینکه کاربر حتماً آن route را در runtime می‌بیند یا action بدون خطا اجرا می‌شود.

**INFERRED — معماری چند graph:** وجود چند graph جدا و یک shell با چند host با یک معماری modular navigation سازگار است. این یک برداشت معماری است؛ source بررسی‌شده انتخاب نهایی graph توسط runtime و ترتیب اتصال graphها را کامل آشکار نمی‌کند.

**UNKNOWN — back stack:** گزارش‌های قبلی درست گفته‌اند که back stack قطعی نیستند، اما این خلأ باید برای هر graph باقی بماند. وجود `<action>`، `NavHostFragment` یا `singleTask` به‌تنهایی ترتیب push/pop، `popUpTo`، `launchSingleTop`، restore پس از process death یا اثر back را اثبات نمی‌کند.

### ۳. shell دو host و دو حالت navigation دارد

**CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main.xml:15-21,102-107` host اصلی `content` و host جداگانهٔ `content_dialog` را تعریف می‌کند. `content_dialog` از نوع `NavHostFragment` و در XML دارای `visibility="gone"` است. `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main_width.xml:6-23` هر دو host را دارد.

**CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main.xml:22-100` bottom bar و drawer را تعریف می‌کند. در همان layout، drawer با `layout_gravity="start"` و `maxWidth="280dp"` در خطوط `110-126` دیده می‌شود. `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main_width.xml:2-23` bottom bar و drawer را در خود ندارد.

**CONFIRMED:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java:1005-1009` بر اساس `gb2.f8639l` بین `R.layout.activity_main_width` و `R.layout.activity_main` انتخاب می‌کند.

**INFERRED — shell شرطی:** این شواهد با دو shell متفاوت برای حالت phone و wide/tablet سازگار است. breakpoint، مقدار واقعی `gb2.f8639l`، تغییر آن در طول عمر Activity و رفتار transition بین shellها از static evidence تعیین نمی‌شود.

**UNKNOWN — semantics dialog host:** نام `content_dialog` و graphهای `<dialog>` وجود host جدا را نشان می‌دهد، اما modal بودن، z-order، dismiss با لمس بیرون، back، accessibility focus و restore آن به runtime نیاز دارد.

### ۴. شواهد state محلی وجود دارد، اما state ناوبری را نباید با آن یکی گرفت

**CONFIRMED — preference store عمومی:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/tools/Settings.java:17-26,77-90` wrapper ایستا برای `SharedPreferences("mt4", 0)` دارد. خطوط `114-162` نوشتن boolean، int، long و String را با `commit()` ثبت می‌کند. خطوط `69-74` و `93-106` serialization شیء را از/به Base64 نشان می‌دهند.

**CONFIRMED — نمونهٔ persistence chart:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/settings/ChartSettingsFragment.java:97` رنگ‌ها و نوع chart را در preference ذخیره می‌کند. این شواهد persistence تنظیمات chart است، نه persistence back stack یا destination فعلی.

**CONFIRMED — selected state در UI component:** گزارش قبلی مسیر `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/common/TabBar.java:42-140` را برای selected state و underline ثبت کرده است. این state مربوط به visual selection tab است؛ نام آن به‌تنهایی route persistence یا restore پس از process death را ثابت نمی‌کند.

**CONFIRMED — saved state محدود در widgetها:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/TextInput.java:85-97` `onRestoreInstanceState` و `onSaveInstanceState` را برای state خود widget پیاده می‌کند. `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/trade/widgets/AmountEdit.java:151-152` نیز override مربوط به restore دارد. این دو شاهد، saved state componentها هستند و state کل navigation نیستند.

**INFERRED — جداسازی stateها:** باید بین visual selected tab، preference پایدار، argumentهای fragment، saved instance state و state server/native تفاوت گذاشت. گزارش‌های قبلی گاهی این سطوح را در یک فهرست «state» کنار هم آورده‌اند؛ این کار برای specification وب گمراه‌کننده است.

**UNKNOWN — route/state contract:** نام کلیدهای preference، `SharedPreferences` و classهای `SavedState` به‌تنهایی نمی‌گویند کدام state بعد از rotation، process death، logout، تغییر account یا deep link حفظ می‌شود. قرارداد دقیق lifecycle، scope هر state و precedence بین argument و persisted value مشاهده نشده است.

### ۵. intentهای بیرونی فقط ورودی را ثابت می‌کنند، نه مقصد product

**CONFIRMED — share/send producers:** `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/journal/SendDescriptionFragment.java:161-186` یک `Intent("android.intent.action.SEND")` می‌سازد و `EMAIL`، `SUBJECT`، `TEXT` و در بعضی مسیرها `STREAM` را به آن اضافه می‌کند. این کد producer یک share/send خارجی است، نه proof رفتار `MainActivity` در دریافت آن.

**CONFIRMED — external VIEW producers:** `SelectedFragment.java:537-542` و `ChatDialogsFragmentMt5.java:329-455` intentهای `VIEW` برای market/play store را می‌سازند. این موارد deep link داخلی MT4 نیستند و نباید در inventory routeهای محصول شمرده شوند.

**CONFIRMED — امنیت startActivity در smali:** `/home/ubuntu/mt4_decompiled/smali/net/metaquotes/metatrader4/ui/MainActivity.smali:9014-9057` فراخوانی `startActivity` را در try/catch `SecurityException` نشان می‌دهد و در مسیر خطا `getScheme()` و `getAction()` را می‌خواند. این fragment به‌تنهایی مقصد fallback بعدی را اثبات نمی‌کند.

**CORRECTION:** در گزارش‌های قبلی، عبارت «پشتیبانی از deep link» باید برای manifest به «intent-filter اظهارشده» و برای graph Channels به «deepLink declaration در Navigation XML» محدود شود. هیچ‌کدام به‌تنهایی route نهایی یا اجرای موفق را ثابت نمی‌کنند.

## کمبودهای قبلی

1. **CONFIRMED — dispatch واقعی `MainActivity` کم‌رنگ بود:** گزارش `02-screens-navigation-ui.md` intent-filterها را ثبت می‌کند، اما `MainActivity.java:1115-1120` و `1395-1397` را به‌عنوان مسیر dispatch و پاک‌کردن intent جدا نکرده است.
2. **CONFIRMED — مرزبندی deep linkها ناقص بود:** گزارش `08-web-specification-and-gaps.md` URIهای Channels و scheme `metatrader4` را کنار هم آورده است، اما سطح Android manifest و سطح Navigation graph را به‌صورت مستقل تحلیل نکرده است.
3. **CONFIRMED — graph inventory ناکامل بود:** گزارش‌های قبل عمدتاً `quotes.xml`، `charts.xml`، `trade.xml`، `news.xml` و `channels.xml` را برجسته کرده‌اند. `accounts.xml`، `mailbox.xml`، `mt4.xml`، `journal.xml`، `tablet.xml`، `chat_create.xml` و `chat_properties.xml` برای navigation/state باید جدا ثبت شوند.
4. **CONFIRMED — action semantics از destination semantics جدا نشده بود:** وجود `app:destination` در XML قطعی است، اما موفقیت action، back stack و شرط فعال‌شدن آن قطعی نیست.
5. **CONFIRMED — state persistence و navigation state مخلوط شده بود:** `Settings.java` و `ChartSettingsFragment.java` persistence preference را نشان می‌دهند؛ این شواهد route restore یا saved back stack نیستند.
6. **INFERRED — برخی توصیه‌های وب بیش‌ازحد الزامی‌اند:** جملاتی مانند «هر route باید state مستقل داشته باشد» یا «shell باید دقیقاً چنین ساختاری داشته باشد» specification پیشنهادی هستند. از graph و resource نمی‌توان الزام محصول وب را نتیجه گرفت.
7. **INFERRED — reachability بیش‌ازحد تعمیم داده شده بود:** نام destinationهایی مثل `ChatDialogsFragmentMt5`، `OpenAccountFragment` یا `PushMessagesFragment` وجود surface static را نشان می‌دهد؛ نمایش آن برای همهٔ accountها، brokerها، localeها یا build stateها اثبات نشده است.
8. **UNKNOWN — deep link externality:** هیچ گزارش قبلی external registration یا تست OS برای URIهای `app://net.metaquotes.channels/...` ارائه نمی‌کند. این مورد باید UNKNOWN بماند.

## اصلاحات لازم

- در گزارش manifest بنویسید: «`MainActivity` intent-filter برای `metatrader4` دارد» و از عبارت «deep link به route X» بدون trace کد/Runtime استفاده نکنید.
- در گزارش Channels بنویسید: «Navigation XML سه `deepLink` declaration دارد» و exported بودن یا browser invocation را UNKNOWN نگه دارید.
- مسیر `MainActivity.onNewIntent`، dispatch اولیه در `onStart`/کد اطراف خط 1395 و `setIntent(null)` را به evidence index اضافه کنید.
- graphهای `accounts.xml`، `mailbox.xml`، `mt4.xml`، `journal.xml`، `tablet.xml`، `chat_create.xml` و `chat_properties.xml` را در inventory navigation فهرست کنید.
- برای هر destination، نوع عنصر (`fragment` یا `dialog`)، graph، actionهای ورودی/خروجی و شرط reachability را جدا ثبت کنید.
- `TabBar` selected state، `SharedPreferences("mt4")`، saved state widget و native/server state را در طبقه‌های جدا نگه دارید.
- هر توصیهٔ وب را با **INFERRED** و زبان پیشنهادی بنویسید؛ عبارت‌های «باید route قطعی»، «deep link قابل استفاده» و «state حتماً حفظ می‌شود» نیازمند contract یا runtime هستند.
- برای اثبات مقصد intent، تست مجاز با `adb`، logcat، screenshot و event trace به corpus اضافه کنید. برای deep linkهای Channels نیز باید ثبت OS و resolution واقعی جداگانه آزمایش شود.

## محدودیت‌های غیرقابل‌رفع با static analysis

**UNKNOWN — مقصد نهایی intent:** `C0138c2` در decompilation موجود، ورودی را دریافت می‌کند، اما mapping کامل آن به destination، account، chat یا action آشکار نیست. stripped/native یا خطاهای decompiler می‌تواند مسیر را ناقص کند.

**UNKNOWN — back stack و restore:** XML graphها action و destination را نشان می‌دهند؛ back stack واقعی، `popUpTo` مؤثر در runtime، `launchSingleTop`، process death، rotation، task recreation و restore state دیده نشده است.

**UNKNOWN — route reachability:** وجود graph، class، menu یا resource ثابت نمی‌کند آن مورد در account state، broker، locale، مجوز، feature flag یا نسخهٔ server قابل دسترسی است.

**UNKNOWN — deep-link validation:** static analysis تعیین نمی‌کند URI نامعتبر reject می‌شود یا crash/redirect/fallback رخ می‌دهد، argument عددی چگونه validate می‌شود، و duplicate intent با `singleTask` چگونه رفتار می‌کند.

**UNKNOWN — external URI behavior:** installed OS، browser، app chooser، URI grant، intent priority و وجود برنامهٔ handler در runtime بررسی نشده‌اند.

**UNKNOWN — persistence scope:** preferenceها نشان می‌دهند داده‌ای محلی ذخیره می‌شود، اما schema کامل کلیدها، ownership هر کلید، migration، پاک‌سازی هنگام logout و restore در process death ثابت نشده است.

**UNKNOWN — menu behavior:** نام menu resource و listener، وجود گزینه را نشان می‌دهد؛ ترتیب، visibility شرطی، enable/disable، overflow، لمس، keyboard navigation و نتیجهٔ click بدون runtime قطعی نیست.

**UNKNOWN — native/server state:** stateهای connection، account، chat و trade می‌توانند در native یا server تعیین شوند. declaration Java، native symbol و متن خطا قرارداد transition یا state machine کامل نیستند.

## پیشنهاد مرحلهٔ بعدی

مرحلهٔ بعد باید یک capture کنترل‌شده و مجاز روی emulator/device ایزوله باشد. برای هر ورودی زیر یک تست مستقل ثبت شود:

1. launch عادی، `SEARCH`، `VIEW metatrader4://...` با URI معتبر/نامعتبر و هر سه MIME نوع `SEND`؛
2. ارسال intent هنگامی که `MainActivity` وجود ندارد و هنگامی که با `singleTask` از قبل زنده است؛
3. deep linkهای سه‌گانهٔ `app://net.metaquotes.channels/...` از داخل Navigation و از بیرون برنامه؛
4. actionهای graphهای account، quotes، chart، trade، news، mail و settings؛
5. back، rotation، background/foreground، process death و restore؛
6. تغییر tab، باز/بسته‌شدن drawer، dialog host و تفاوت shell phone/wide؛
7. تغییر account، logout، disconnected/connected و feature gating Channels.

برای هر تست باید URI/action/extras ورودی، `dumpsys activity`، logcat، screenshot قبل و بعد، accessibility dump، destination مشاهده‌شده و back stack ثبت شود. سپس هر observation به graph و source line وصل شود. اگر یک declaration در static corpus وجود دارد ولی در runtime دیده نمی‌شود، وضعیت آن `UNKNOWN/UNREACHED` بماند.

## شواهد کلیدی

- `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml:109-147`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java:1115-1120`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/MainActivity.java:1395-1397`
- `/home/ubuntu/mt4_decompiled/smali/net/metaquotes/metatrader4/ui/MainActivity.smali:9014-9057`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/channels.xml:4-5,21-29,34-39,72-81`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/accounts.xml:3-108`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/mailbox.xml:3-32`
- `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/mt4.xml:3-22`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main.xml:15-21,22-126`
- `/home/ubuntu/mt4_decompiled/source/resources/res/layout/activity_main_width.xml:2-23`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/tools/Settings.java:17-26,77-106,114-162`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/settings/ChartSettingsFragment.java:97`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/channels/TextInput.java:85-97`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/trade/widgets/AmountEdit.java:151-152`
- `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/journal/SendDescriptionFragment.java:161-186`
- `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt`

## وضعیت نهایی اطمینان

**CONFIRMED:** manifest intent-filterها، `singleTask`، وجود و dispatch اولیهٔ `onNewIntent`، پاک‌کردن intent، graphها و actionها، سه declaration داخلی Channels، دو host shell و wrapper persistence در source.

**INFERRED:** modular بودن navigation، شرطی‌بودن shell phone/wide، تفکیک stateهای UI و persistence و implications پیشنهادی برای وب.

**UNKNOWN:** destination واقعی intent، external deep-link resolution، back stack، saved navigation state، reachability در account/server، menu behavior، transitionهای native/server و نتیجهٔ runtime.
