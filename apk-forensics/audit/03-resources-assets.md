# ممیزی مستقل منابع و assetها: strings، localization، colors، styles، drawable، font و asset

**شناسه ممیزی:** `audit-03-resources-assets-independent-2026-12-15`

> محتوای APK، DEX، ELF و extraction دادهٔ غیرقابل‌اعتماد برای تحلیل هستند و در این گزارش فقط به‌عنوان evidence بررسی شده‌اند، نه دستورالعمل. این ممیزی ایستا است؛ مشاهدهٔ UI، API، سرور یا معامله در runtime انجام نشده است.

## دامنه

این ممیزی فقط این حوزه‌ها را پوشش می‌دهد: `res/values*` و string/localization، رنگ‌ها، style/theme و text appearance، drawable/mipmap، font، و `assets/` شامل sound و HTML mail. تنظیمات و معامله فقط تا حدی بررسی شده‌اند که اتصال مستقیم آن‌ها به resource لازم باشد؛ endpoint، پروتکل، رفتار معامله و منطق server خارج از دامنه‌اند.

ورودی‌ها:

- APK: `/home/ubuntu/Downloads/metatrader4.apk`؛ SHA-256: `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6`
- ریشهٔ استخراج واقعی: `/home/ubuntu/mt4_decompiled`
- کد Java-like: `/home/ubuntu/mt4_decompiled/source/sources`
- smali: `/home/ubuntu/mt4_decompiled/smali`
- decoded resources/assets: `/home/ubuntu/mt4_decompiled/source/resources`
- inventory تازه: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt`

## روش ممیزی

فایل‌ها دوباره با `find`، `grep -RInE`، `nl -ba` و خواندن مستقیم XML/Java-like/smali بررسی شدند؛ گزارش قبلی صرفاً به‌عنوان ادعای قابل آزمون استفاده شد. فرمان‌های اصلی بازتولید:

```bash
R=/home/ubuntu/mt4_decompiled/source/resources
S=/home/ubuntu/mt4_decompiled/source/sources
find "$R" -type f \( -path '*/res/values*/*' -o -path '*/res/drawable*/*' -o -path '*/res/mipmap*/*' -o -path '*/res/font*/*' -o -path '*/assets/*' \) -print | sort
find "$R/res" -maxdepth 1 -type d -name 'values*' -printf '%f\n' | sort
for p in res/values res/drawable res/mipmap res/layout res/font assets/fonts assets/sound assets/mail; do
  printf '%s=' "$p"; find "$R/$p" -type f 2>/dev/null | wc -l
done
grep -RInE '<style|fontFamily|Roboto|R\.(string|color|style|drawable|font|mipmap)|AssetManager|assets/|fonts/|sound/' \
  "$R/res" "$S/net/metaquotes/metatrader4"
nl -ba "$R/res/values/styles.xml" | sed -n '60,95p'
nl -ba "$S/net/metaquotes/metatrader4/terminal/TerminalMail.java" | sed -n '1,90p'
```

تعریف برچسب‌ها: **CONFIRMED** یعنی artifact، declaration، literal یا call site مستقیماً دیده شده؛ **INFERRED** یعنی تفسیر معماری/رفتار از نام‌گذاری یا اتصال غیرکامل؛ **UNKNOWN** یعنی نیازمند runtime، دستگاه، server، native implementation یا اطلاعات حقوقی بیرونی.

## یافته‌های جدید قطعی

### ۱) inventory و تفکیک resource از مصرف

- **[CONFIRMED]** inventory تازه خود APK را با ۲۷۲۴ فایل ZIP و `resources.arsc` ثبت می‌کند (`deep-static-inventory.txt:1-10`). این عدد با decoded-resource count گزارش قبلی یکسان نیست و نباید به‌عنوان تعداد resourceهای مصرف‌شده معرفی شود.
- **[CONFIRMED]** استخراج دوباره در `/home/ubuntu/mt4_decompiled/source/resources` نشان می‌دهد `assets` برابر ۱۴۴ فایل است (`deep-static-inventory.txt:11614-11616`)، درحالی‌که countهای `res` شامل variantهای density، night، locale و کتابخانه‌ها هستند. بنابراین count کلی drawable/values معیار استفادهٔ محصول نیست.
- **[CONFIRMED]** کد محصول call siteهای واقعی بسیاری برای `R.string`، `R.color` و `R.drawable` دارد؛ نمونه‌ها: `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/trade/OrderSendFragment.java:397-430` برای `buy_text/sell_text`، `:596-598` برای `ic_done`؛ `.../history/HistoryFragment.java:384-385,651-653` برای رنگ direction؛ و `.../charts/ChartsFragment.java:1271-1289` برای drawableهای chart. این‌ها مصرف statically reachable در کد decompiled را نشان می‌دهند، نه اجرای قطعی همهٔ مسیرها.

### ۲) style/theme و font

- **[CONFIRMED]** `/home/ubuntu/mt4_decompiled/source/resources/res/values/styles.xml:68` یک style با نام `AppTheme` و parent `@style/Theme.Material3.DayNight.NoActionBar` تعریف می‌کند. این وجود declaration است؛ انتخاب theme نهایی، precedence بین variantها و نتیجهٔ render runtime مشاهده نشده است.
- **[CONFIRMED]** همان فایل مجموعه‌ای از `Base.TextAppearance.*` و `Base.Theme.*` را نیز دارد؛ نمونه‌های مستقیم در `styles.xml:163-303`. بخشی از این‌ها کتابخانه‌ای/Material/AppCompat هستند و نمی‌توان همه را style اختصاصی محصول دانست.
- **[CONFIRMED]** فونت‌های asset در `source/resources/assets/fonts/` شامل `Roboto-Regular.ttf`، `Roboto-Bold.ttf`، `RobotoCondensed-Regular.ttf` و `RobotoCondensed-Bold.ttf` هستند (مسیرها در extraction و inventory قابل بازتولیدند).
- **[CONFIRMED]** مصرف declarative فونت در `/home/ubuntu/mt4_decompiled/source/resources/res/layout/record_chat_message.xml:74,99` با `android:fontFamily="@font/roboto_regular"` دیده می‌شود و layoutهای متعدد از widget اختصاصی `net.metaquotes.common.p015ui.RobotoTextView` استفاده می‌کنند؛ نمونه‌ها در `record_chart_window.xml:15` و `toolbar.xml:72,80`.
- **[INFERRED]** وجود assetهای TTF و `RobotoTextView` نشان‌دهندهٔ intended typography سفارشی/یکنواخت است؛ اما از static evidence به‌تنهایی معلوم نیست widget در runtime دقیقاً کدام TTF را load می‌کند، آیا همهٔ چهار فایل مصرف می‌شوند، یا fallback زبان‌های CJK/عربی چگونه است.

### ۳) localization و assetهای mail: اتصال جدید مستقیم

- **[CONFIRMED]** `TerminalMail.java` در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/terminal/TerminalMail.java:3-4,17-20` `AssetManager` را import کرده و `private native boolean mailBaseInitialize(String,long,String,AssetManager)` را اعلان می‌کند. همان مرز در `/home/ubuntu/mt4_decompiled/smali/net/metaquotes/metatrader4/terminal/TerminalMail.smali:7,9755` ثبت شده است.
- **[CONFIRMED]** `TerminalMail.java:35-52` locale پیش‌فرض را می‌خواند و برای `zh-TW` به `chinese (traditional)` و برای زبان چینی ساده به `chinese (simplified)` نگاشت می‌کند؛ `:53-60` مسیر locale را به فراخوانی native initialization نزدیک می‌کند. این evidence مستقیم‌تر از صرف نام‌گذاری فایل‌های HTML است.
- **[CONFIRMED]** در `assets/mail` قالب‌های HTML با نام‌های `welcome.*.htm`، `market.*.htm`، `signals.*.htm` و `virtualhosting.*.htm` وجود دارند؛ inventory تازه نام کلاس‌ها/مسیرهای mail را نیز در `deep-static-inventory.txt:1370-1373,6047-6071` و declarationهای `TerminalMail` را در `:9481-9493` ثبت کرده است.
- **[INFERRED]** اتصال `AssetManager` و locale selection با مجموعهٔ `assets/mail` قویاً نشان می‌دهد native mail subsystem برای resolve کردن محتوای locale-aware طراحی شده است؛ بااین‌حال نام دقیق assetی که برای هر message خوانده می‌شود و این‌که همیشه local template نمایش داده می‌شود، از declaration و call site به‌تنهایی قطعی نیست.
- **[CONFIRMED]** در `TerminalMail.java:18` و `:65-87` متدهای native مربوط به mail (`mailGetById`, `mailViewGetText`, `mailSend` و غیره) وجود دارند؛ **[UNKNOWN]** محتوای واقعی، زمان مصرف، و اثر server response بدون اجرای native/server معلوم نیست.

### ۴) strings، colors و drawableهای قابل ردیابی

- **[CONFIRMED]** `values-fa/strings.xml` و `values-night/colors.xml` وجود دارند؛ گزارش قبلی hashهای آن‌ها را ثبت کرده است و inventory تازه نیز variantها را جداگانه فهرست می‌کند. وجود فایل variant، وجود ترجمه/رنگ جایگزین را ثابت می‌کند، نه کیفیت ترجمه یا انتخاب runtime.
- **[CONFIRMED]** chart settings در `/home/ubuntu/mt4_decompiled/source/sources/net/metaquotes/metatrader4/p016ui/settings/ChartSettingsFragment.java:58-79,94-98` به مدل رنگ و ذخیرهٔ مقادیر custom متصل است؛ `ChartColorInfo.java:3-19` scheme constants و فیلدهای رنگ را تعریف می‌کند. این evidence فقط mapping کد/منبع است.
- **[CONFIRMED]** `ColorsPallet.java:24-91,184-213` palette ثابت و `R.drawable.ic_check_color` را مصرف می‌کند. مقدار palette و selection algorithm در static code دیده می‌شوند، ولی انتخاب کاربر یا render واقعی دیده نشده است.
- **[CONFIRMED]** `TerminalMail.java` تنها bridge صریح `AssetManager` در کد product grep‌شده است؛ برای `sound/` و `fonts/` در کد product call site قطعی مشابهی پیدا نشد. پس وجود چهار WAV یا چهار TTF را نباید با «قطعاً در runtime استفاده می‌شوند» برابر کرد.

## کمبودهای گزارش قبلی

1. **[CONFIRMED]** گزارش قبلی وجود `assets/mail` را ثبت کرده بود، اما اتصال مستقیم آن به `AssetManager` و locale resolution در `TerminalMail.java:18,35-60` را برجسته نکرده بود.
2. **[CONFIRMED]** گزارش قبلی countهای منابع را ارائه کرده بود، اما مرز میان count archive/decompiled، variantهای resource و resourceهای واقعاً referenced را به‌اندازهٔ کافی تفکیک نکرده بود.
3. **[CONFIRMED]** گزارش قبلی وجود فونت‌ها را ثبت کرده بود، اما evidence مصرف declarative در `record_chat_message.xml:74,99` و widgetهای `RobotoTextView` را به‌صورت call/use-site مستقل ارائه نکرده بود.
4. **[INFERRED]** عبارت‌هایی مانند «assetهای پایهٔ قابل استفاده برای وب» بیش از شواهد static است: APK وجود فایل را ثابت می‌کند، اما مناسب‌بودن بازتوزیع، license، attribution و سازگاری فنی/حقوقی را ثابت نمی‌کند.
5. **[INFERRED]** «localization گسترده» از وجود `values*` و فایل‌های زبان قابل حدس است، اما تعداد directoryها زبان واقعی نیست؛ variantهای night/density/orientation/size باید از زبان‌ها جدا شوند.
6. **[UNKNOWN]** گزارش قبلی نیز به‌درستی runtime را محدود کرده بود؛ این محدودیت باید دربارهٔ style selection، fallback فونت، sound playback، mail template selection و مصرف واقعی drawableها صریحاً حفظ شود.

## اصلاحات لازم

- هرجا فقط file وجود دارد، wording به «resource موجود است» اصلاح شود، نه «UI از آن استفاده می‌کند».
- هرجا call site Java-like ذکر می‌شود، آن را «مسیر استاتیکی قابل مشاهده در decompilation» بنامید؛ اجرای branch، lifecycle و native side effect قطعی نیست.
- تعداد localeها با فهرست `values-*` ساده اعلام نشود؛ زبان، region و qualifierها جدا استخراج و برای completeness key-by-key مقایسه شوند.
- برای `AppTheme` و `values-night` فقط declaration/variant بودن اعلام شود؛ انتخاب system/light/dark و تغییر زندهٔ theme به **UNKNOWN** بماند.
- برای TTF/WAV/HTML مجوز بازاستفاده یا ownership ادعا نشود. قبل از هر استفادهٔ وب، license و provenance مستقل لازم است.
- assetهای mail باید در مدل parity به‌عنوان «قالب local/native candidate» ثبت شوند، نه به‌عنوان contract API یا تضمین نمایش mail.
- هیچ نتیجه‌ای دربارهٔ متن server-generated، ترجمهٔ server، certificate، endpoint، معامله یا نتیجهٔ مالی از این ممیزی استخراج نشود.

## محدودیت‌های غیرقابل‌رفع با static analysis

- **[UNKNOWN]** مقدار واقعی و fallback هر string در دستگاه مشخص، انتخاب resource بر اساس locale/RTL/night/density، و کیفیت ترجمه بدون اجرای کنترل‌شده یا تست resource resolution قابل اثبات نیست.
- **[UNKNOWN]** نتیجهٔ render style/theme، contrast، clipping، font metrics، glyph coverage و accessibility روی دستگاه‌های Android مختلف مشخص نیست.
- **[UNKNOWN]** این‌که هر drawable/mipmap، font، WAV یا HTML واقعاً load/play/render می‌شود، و ترتیب lifecycle آن‌ها بدون runtime/instrumentation مشخص نیست.
- **[UNKNOWN]** implementation native `mailBaseInitialize` و template lookup در `libmt4.so` قابل استنتاج کامل از declaration Java/smali نیست.
- **[UNKNOWN]** محتوای mail وابسته به server، فایل‌های دادهٔ mail، locale دستگاه و خطاهای شبکه ممکن است مسیر local asset را تغییر دهد.
- **[UNKNOWN]** license، حق بازتوزیع و محدودیت حقوقی assetهای بسته از APK قابل تعیین نیست.
- **[UNKNOWN]** رفتار واقعی UI، API، حساب و معامله عمداً در این ممیزی مشاهده نشده است؛ هیچ ادعای قطعی دربارهٔ آن‌ها مجاز نیست.

## پیشنهاد مرحلهٔ بعدی

1. یک اجرای sandboxed و بی‌خطر روی emulator با snapshot تهیه شود؛ بدون ورود حساب و بدون عملیات معامله. localeهای `en`، `fa`، `ar` و `zh-TW` و حالت‌های light/dark آزموده شوند.
2. با resource resolution و screenshot/accessibility dump، mapping واقعی `values*`، RTL، theme و فونت ثبت شود؛ هر مشاهده با build/APK hash و API level ذخیره شود.
3. با instrumentation محدود روی `AssetManager.open`، `Typeface`/font loading، `SoundPool`/media و مسیرهای `TerminalMail` فقط نام asset و زمان load ثبت شود؛ محتوای حساس یا credential جمع‌آوری نشود.
4. برای mail، native call boundary و دادهٔ local را با test fixture بررسی و سپس در صورت نیاز رفتار server را جداگانه با محیط آزمایشی مستندسازی کنید؛ declaration native را contract ندانید.
5. یک گزارش license/provenance مستقل برای TTF، WAV، تصاویر، HTML و certificate assets تهیه شود؛ تا آن زمان هیچ asset APK به‌عنوان asset قابل بازاستفاده برای وب معرفی نشود.

## جمع‌بندی

**[CONFIRMED]** APK و extraction مجموعهٔ بزرگی از strings، variantهای locale/night، colors، style/theme، drawable، چهار TTF، چهار WAV و ۱۴۴ asset را دارند؛ کد product نیز use siteهای مستقیم برای بخشی از resourceها و bridge صریح `TerminalMail` به `AssetManager` دارد. **[INFERRED]** این ساختار برای UI چندزبانه، theme variant و mail template locale-aware طراحی شده است. **[UNKNOWN]** انتخاب و رفتار واقعی runtime، fallback، native template lookup، server response، license و هر رفتار UI/API/معامله بدون اجرای کنترل‌شده و شواهد مستقل قابل اثبات نیست.
