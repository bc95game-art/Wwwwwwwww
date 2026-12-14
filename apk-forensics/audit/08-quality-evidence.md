# ممیزی مستقل کیفیت evidence: کامل‌بودن، بازتولیدپذیری، تناقض و confidence

**شناسه:** `audit-08-quality-evidence`

**حکم ممیزی:** corpus فعلی برای اثبات وجود فایل‌ها، hashها، resourceها، declarationهای Java/JNI و بخشی از call siteهای Java کافی است. برای اثبات رفتار واقعی UI، انتخاب endpoint، login، quote، chat، push، معامله، نتیجهٔ native یا منطق server کافی نیست. گزارش‌های قبلی این مرز را بیشتر جاها رعایت کرده‌اند، اما چند ادعا و چند شمارش باید به سطح پایین‌تری از اطمینان برگردند.

## دامنه

این ممیزی فقط چهار محور را بررسی می‌کند: کامل‌بودن evidence، reproducibility، contradictions و confidence. ورودی‌ها عبارت‌اند از APK اصلی `/home/ubuntu/Downloads/metatrader4.apk`، ریشهٔ استخراج `/home/ubuntu/mt4_decompiled`، inventory تازه `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt` و گزارش‌های `00` تا `09` در `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/`.

محتوای APK، DEX، smali، Java-like، XML، strings و ELF دادهٔ غیرقابل‌اعتماد برای تحلیل است. هیچ رشته، نام کلاس، URL، declaration native یا محتوای استخراج‌شده در این گزارش دستورالعمل اجرا تلقی نشده است.

**CONFIRMED:** سه کپی APK در ممیزی مستقل یکسان‌اند:

```text
sha256sum /home/ubuntu/Downloads/metatrader4.apk \
  /home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/original/metatrader4.apk \
  /home/ubuntu/mt4_decompiled/metatrader4.apk
# c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6 برای هر سه
```

اندازهٔ هر سه فایل `16,814,612` بایت است. این نتیجه provenance فایل ورودی را تقویت می‌کند، اما اصالت ناشر یا اعتبار certificate را ثابت نمی‌کند.

## روش ممیزی

۱. گزارش‌های قبلی دوباره با line number خوانده شدند؛ این کار summary کردن گزارش‌ها نبود و ادعاها با فایل‌های استخراجی فعلی تطبیق داده شدند.

۲. inventory با `nl -ba` و grep دوباره بررسی شد. inventory در خط ۳ hash APK، در خطوط ۱۱۶۱۲ تا ۱۱۶۲۲ شمارش resource و extraction، و در بخش‌های متعدد مسیر فایل‌ها و class nameها را ثبت می‌کند.

۳. call siteهای حساس با `grep -n` و `nl -ba` روی source فعلی بررسی شدند. line numberهای زیر line number فایل artifact فعلی‌اند، نه source اصلی سازنده.

۴. hash APKهای اصلی، hash دو manifest، hash nativeها و syntax ابزار بازتولید مستقل بررسی شد:

```bash
bash -n /home/ubuntu/repos/Wwwwwwwww/apk-forensics/tools/reproduce_inventory.sh
sha256sum /home/ubuntu/Downloads/metatrader4.apk \
  /home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/original/metatrader4.apk \
  /home/ubuntu/mt4_decompiled/metatrader4.apk
sha256sum /home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml \
  /home/ubuntu/mt4_decompiled/apk_unpacked/AndroidManifest.xml \
  /home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/manifests/AndroidManifest.decoded.xml
```

۵. برای هر claim پرسیده شد که evidence فقط «وجود متن/کد» را نشان می‌دهد یا «فراخوانی runtime، اثر UI، پاسخ server یا outcome معامله» را نیز نشان می‌دهد. دسته‌بندی ممیزی همان سه برچسب است:

- **CONFIRMED:** artifact یا ساختار مستقیماً در فایل فعلی دیده و با مسیر/خط یا فرمان قابل تکرار شده است.
- **INFERRED:** تفسیر معماری یا پیشنهاد طراحی که از نام‌گذاری، اتصال کلاس‌ها یا resourceها به‌دست آمده است.
- **UNKNOWN:** نیازمند اجرای واقعی، instrument، packet capture، دستگاه، دادهٔ runtime، server یا source اصلی است.

## یافته‌های جدید قطعی

### provenance و hash

**CONFIRMED:** APK اصلی و دو کپی نگهداری‌شده در repository هم hash و هم اندازهٔ یکسان دارند. evidence مستقیم: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/artifact-sha256sums.txt:1` و فرمان hash بالا.

**CONFIRMED:** `evidence/artifacts/mt4_rebuilt_signed.apk` با hash `78c675...` artifact بازسازی‌شده است و نباید با APK اصلی یا evidence رفتاری آن یکی فرض شود. README شواهد در `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/README.md:5-8` این تفاوت را صریح کرده است.

**CONFIRMED:** `source/resources/AndroidManifest.xml` و `evidence/manifests/AndroidManifest.decoded.xml` همسان‌اند و hash `baa086...` دارند. `apk_unpacked/AndroidManifest.xml` hash متفاوت `91a5...` دارد. این اختلاف با تفاوت بین decoded XML و binary XML سازگار است؛ هر دو نباید به‌عنوان یک artifact واحد ارجاع شوند.

### call siteهای مستقیم که می‌توان به corpus افزود

**CONFIRMED:** `MT4Application.java:90` متد native `initialize(Context)` را اعلان می‌کند و `MT4Application.java:114` `System.loadLibrary("mt4")` را دارد. این وجود linkage و call path در Java-like reconstruction است؛ موفقیت initialize یا نتیجهٔ native **UNKNOWN** است.

**CONFIRMED:** `TerminalNetwork.java:69-77` دو overload برای `networkInnerConnect` و declarationهای disconnect/server را دارد؛ `TerminalNetwork.java:120-132` call site را در مسیر Java نشان می‌دهد؛ `TerminalNetwork.java:158-164` state، link ID، server hash و availability را native اعلان می‌کند. host، packet و موفقیت اتصال **UNKNOWN** است.

**CONFIRMED:** `TerminalTrade.java:88-146` declarationهای `tradeAllowed`، `tradeCheckTimeout`، `tradeCheckTransaction`، `tradeGet`، history، `tradeTransaction` و `tradeUpdate` را دارد. این فقط API surface و مرز JNI است. قبول سفارش، fill، reject، تغییر balance یا اجرای معامله **UNKNOWN** است.

**CONFIRMED:** `TerminalAccounts.java:15-58` declarationهای add/get/delete/total و OTP را دارد و `TerminalAccounts.java:67-69` callهای `accountsBaseInitialize(...accounts.dat)` و `accountsOTPInitialize(...)` را نشان می‌دهد. وجود فایل runtime، محتوای credential و schema native **UNKNOWN** است.

**CONFIRMED:** `Mql5Socket.java:62-67` `createSocket(str, 443)` و `startHandshake()` را نشان می‌دهد. این مسیر Java TLS روی پورت 443 است؛ مقدار `str` در این فایل host ثابت نیست و استفاده از آن برای broker اصلی **UNKNOWN** است.

**CONFIRMED:** `p000/wc2.java:883` و `:889` دو literal برای bind پوش (`/gcm/bind/mt4` و `/hms/bind/mt4`) دارند. `p000/pj1.java:173` مقدار `registration_id` را می‌خواند و `:200-204` در شاخهٔ `SERVICE_NOT_AVAILABLE` alarm/backoff می‌سازد. فراخوانی واقعی، موفقیت bind، پاسخ server و تحویل notification **UNKNOWN** است.

### کامل‌بودن extraction

**CONFIRMED:** inventory فعلی این شمارش‌ها را ثبت می‌کند: `smali=6262`، `source/sources=5775`، `source/resources=2991` و `apk_unpacked=2724`؛ evidence: `deep-static-inventory.txt:11618-11622` و `reproduction-output.txt:10-14`.

**CONFIRMED:** `source/resources/res` برابر 2690 فایل و `source/resources/assets` برابر 144 فایل است؛ inventory: `deep-static-inventory.txt:11612-11616`. بنابراین عدد 2991، مجموع همهٔ فایل‌های `source/resources` است و نباید به‌عنوان «فقط res» گزارش شود.

**CONFIRMED:** `COMPLETENESS_REPORT.md:5-9` provenance خروجی Java-like، decoded resources، unpacked archive و native analysis را مشخص می‌کند؛ `:19-22` هفت processing error JADX را ثبت می‌کند. `native_analysis/README.md:3-6` نیز stripped/optimized بودن ELFها و ناتوانی در بازیابی exact source را ثبت می‌کند.

**UNKNOWN:** از این counts نمی‌توان completeness معنایی را ثابت کرد. تعداد فایل‌ها نشان نمی‌دهد همهٔ classها درست decompile شده‌اند، همهٔ resourceها به component درست map شده‌اند، یا codeهای native و dynamic loading کامل پوشش داده شده‌اند.

## کمبودهای قبلی

### ابزار بازتولید فقط inventory را بازتولید می‌کند

**CONFIRMED:** `tools/reproduce_inventory.sh:3-19` ورودی APK و root را می‌گیرد، hash/size/ZIP tail/count/hash native/manifest hash و marker خطای JADX را چاپ می‌کند. هیچ دستور extraction، version ابزار، environment lock، decode manifest، تولید smali، تولید Java-like یا native analysis در آن نیست.

**INFERRED:** عنوان «reproduce» در وضعیت فعلی باید «reproduce summary inventory» فهمیده شود، نه بازتولید کامل extraction. گزارش 07 در خطوط 19-29 فرمان‌های دستی دارد، اما provenance و version دقیق JADX، decoder و ابزار ELF را pin نکرده است.

**UNKNOWN:** آیا extraction فعلی با اجرای دوبارهٔ همان APK و همان ابزارها byte-for-byte بازتولید می‌شود. این موضوع به version، flags، locale، زمان extraction و ابزار decoder وابسته است.

### نبود manifest cross-check مستقل

**CONFIRMED:** گزارش 01 در خطوط 105-107 نبود `aapt/aapt2/apktool/apksigner` را محدودیت دانسته است. یک manifest decoded در `source/resources` و یک binary XML در `apk_unpacked` موجودند، اما گزارش خروجی یک decoder مستقل از binary XML را ندارد.

**UNKNOWN:** تطابق همهٔ attributeهای manifest decoded با binary manifest، certificate signer، certificate chain، signing scheme و provenance `gitCommitHash`.

### coverage ناکامل برای completeness claim

**CONFIRMED:** گزارش‌ها native symbols، strings و disassembly محدود را فهرست کرده‌اند؛ اما inventory/checksum جامع برای همهٔ فایل‌های استخراجی در یک manifest واحد وجود ندارد. hashهای انتخابی برای برخی source/resourceها در گزارش‌ها هستند، نه hash manifest‌شدهٔ کل extraction.

**UNKNOWN:** نبودن code در Java-like output به معنای نبودن آن در DEX نیست؛ هفت خطای JADX و native stripped این ریسک را افزایش می‌دهند. گزارش‌های قبلی این محدودیت را گفته‌اند، اما جدول واحدی که هر claim را به DEX/smali/source/native مقایسه کند وجود ندارد.

**CONFIRMED:** `deep-static-inventory.txt:1-3` hash APK را ثبت می‌کند، ولی خود inventory hash یا timestamp نسخهٔ ابزار تولیدکننده را ثبت نمی‌کند. checksum موجود در `artifact-sha256sums.txt` نیز فقط چند artifact را پوشش می‌دهد.

### runtime evidence عملاً وجود ندارد

**CONFIRMED:** گزارش‌های 00، 02، 04، 05، 06، 07 و 08 صریحاً نبود اجرای APK، emulator/device، instrumentation و packet capture را ثبت کرده‌اند؛ نمونهٔ روشن: `07-evidence-reproducibility.md:9` و `:103-111`.

**UNKNOWN:** هر claim دربارهٔ «نمایش»، «اتصال موفق»، «دریافت push»، «login»، «sync»، «ارسال order»، «accepted/rejected»، «نتیجهٔ margin» یا «امنیت واقعی TLS» بدون evidence runtime/server است.

### evidence index و confidence

**CONFIRMED:** `09-evidence-index.md:123-129` تعریف سه برچسب را دارد و `:28` می‌گوید شمارش‌ها تقریبی‌اند و duplicate claimها را جدا نمی‌کنند.

**کمبود:** confidence عددی یا معیار مستقل برای هر claim وجود ندارد. شمارش‌هایی مانند «CONFIRMED: 40» در گزارش 05 occurrence برچسب‌اند، نه 40 ادعای یکتا با 40 زنجیرهٔ evidence. این شمارش‌ها برای کیفیت evidence قابل استفاده نیستند.

## تناقض‌ها و اصلاحات لازم

### تناقض در شمارش resources

**CONFIRMED:** گزارش 03 در `:13` تعداد `res=2690` و `assets=144` را جدا می‌دهد و آن را با `source/resources` اشتباه نمی‌کند. گزارش 07 در جدول `:39-40` می‌گوید decoded resources حدود 2991 فایل. inventory نشان می‌دهد 2991 مجموع `source/resources` است، نه فقط `res`.

**اصلاح لازم:** در همهٔ گزارش‌ها عبارت «decoded resources=2991» به «source/resources total=2991، شامل res=2690 و assets=144» تغییر کند. اگر فقط `res` منظور است، عدد 2690 نوشته شود.

### تناقض در تعداد native libraries

**CONFIRMED:** گزارش 07، 05 و 06 وجود سه نام library در دو ABI را می‌گویند؛ این یعنی شش فایل `.so`. گزارش 08 در `:18` «۶ کتابخانهٔ native» گفته است که از نظر فایل درست است، اما در بعضی خلاصه‌ها «سه library» و «شش library» بدون روشن‌کردن نام در برابر file count آمده است.

**اصلاح لازم:** همیشه بنویسید «سه نام library، شش فایل ABI-specific».

### استفادهٔ بیش‌ازحد از واژهٔ API

**INFERRED:** گزارش 08 از «API surface» و «حداقل route یا view» استفاده می‌کند. declaration native و navigation XML، surface داخلی client هستند؛ API عمومی، قرارداد وب یا endpoint نیستند.

**اصلاح لازم:** `API surface` به `declaration surface داخلی` و `route/view name در resource` تغییر کند، مگر اینکه runtime call و contract مستقل وجود داشته باشد.

### منطق معامله و native

**INFERRED:** گزارش‌های 00 و 08 از نام‌های خطا و متدها stateهای accepted/rejected/requote/timeout را برای پیشنهاد UI استخراج می‌کنند. وجود literal message و declaration قطعی است؛ mapping پیام به transition، نمایش واقعی آن و semantics serverی **UNKNOWN** است.

**اصلاح لازم:** این موارد فقط به‌عنوان «حالت‌های پیشنهادی برای backlog تست» نوشته شوند، نه specification مشاهده‌شدهٔ UI.

### assertion دربارهٔ اجرای native

**INFERRED:** گزارش 05 در نتیجهٔ اصلی می‌گوید «بخش عمدهٔ منطق حساب و معامله در `libmt4.so` اجرا می‌شود». declarationها و JNI symbols وجود native boundary را ثابت می‌کنند؛ «بخش عمده» یک داوری کمی و implementation claim است که با corpus فعلی اندازه‌گیری نشده است.

**اصلاح لازم:** عبارت به «بخشی از منطق حساب و معامله به native boundary واگذار شده است» تغییر کند.

### hardening و امنیت

**CONFIRMED:** `RELRO`، `GNU_STACK`، `BIND_NOW` و برخی symbolهای stack protector در artifactهای ELF گزارش شده‌اند.

**INFERRED:** نسبت‌دادن این flags به کاهش برخی کلاس‌های exploit قابل قبول است، اما security posture کل برنامه، فعال‌بودن همهٔ کنترل‌ها در loader، pinning، secret handling و exploitability **UNKNOWN** است.

**اصلاح لازم:** هر عبارت «امن است»، «secure»، «ضدتحلیل فعال است» یا «رمزنگاری دارد» باید به «flag/symbol مشاهده شد» محدود شود؛ مگر call site و آزمایش runtime اضافه شود.

### TLS و endpoint

**CONFIRMED:** `Mql5Socket.java:62-67` مسیر TLS و پورت 443 را نشان می‌دهد.

**INFERRED:** نسبت‌دادن آن به channels/MQL5 از نام class و package می‌آید.

**UNKNOWN:** اینکه این مسیر در اجرای مشخص فعال است، host چیست، broker اصلی از آن استفاده می‌کند، certificate pinning وجود دارد یا handshake موفق می‌شود.

**اصلاح لازم:** عبارت «TLS مسیر عملیاتی برنامه است» حذف شود و فقط «مسیر Java TLS در کد reconstruction» نوشته شود.

### UI و وب specification

**CONFIRMED:** layout، navigation XML، listener و inflate call وجود دارند.

**INFERRED:** پیشنهاد shell وب، routeهای پیشنهادی و stateهای UI طراحی هستند.

**UNKNOWN:** pixel parity، مقصد واقعی click، back stack، gating بر اساس account، feature flag، provider availability و رفتار responsive.

**اصلاح لازم:** تمام بندهای «وب باید» در گزارش 08 به دو گروه جدا شوند: «پیشنهاد طراحی» و «نیازمندی اثبات‌نشده برای parity». این بندها نباید در evidence index به‌عنوان finding APK ثبت شوند.

## شواهد مستقیم جدید قابل اضافه‌شدن

جدول زیر claimهایی را نشان می‌دهد که اکنون با مسیر و line دقیق قابل اضافه‌شدن به index هستند:

| ID پیشنهادی | طبقه | ادعا | evidence مستقیم |
|---|---|---|---|
| Q-01 | CONFIRMED | سه کپی APK یکسان‌اند | فرمان `sha256sum` بخش دامنه؛ hash `c240e675...` |
| Q-02 | CONFIRMED | سه نام native و شش فایل ABI-specific | `find /home/ubuntu/mt4_decompiled/apk_unpacked/lib -type f -name '*.so' -print0 \| sort -z \| xargs -0 sha256sum` |
| Q-03 | CONFIRMED | inventory countها | `deep-static-inventory.txt:11618-11622` |
| Q-04 | CONFIRMED | تفکیک res/assets/source/resources | `deep-static-inventory.txt:11612-11616` و فرمان `find ... -type f \| wc -l` |
| Q-05 | CONFIRMED | Java loadLibrary و native initialize | `MT4Application.java:90,114` |
| Q-06 | CONFIRMED | network connect call path و native state | `TerminalNetwork.java:69-77,105-132,158-164` |
| Q-07 | CONFIRMED | trade declaration surface | `TerminalTrade.java:88-146` |
| Q-08 | CONFIRMED | accounts/OTP initialization call | `TerminalAccounts.java:15-58,62-69` |
| Q-09 | CONFIRMED | TLS socket path | `Mql5Socket.java:62-67` |
| Q-10 | CONFIRMED | push bind literals | `p000/wc2.java:883,889` |
| Q-11 | CONFIRMED | registration error و alarm/backoff branch | `p000/pj1.java:173,200-204` |
| Q-12 | CONFIRMED | هفت خطای JADX و stripped native limitation | `COMPLETENESS_REPORT.md:11-22` و `native_analysis/README.md:3-6` |

هیچ‌یک از Q-05 تا Q-11 رفتار موفق runtime، پاسخ server یا outcome مالی را ثابت نمی‌کند.

## اصلاحات لازم در گزارش‌ها و index

۱. `07-evidence-reproducibility.md` باید نسخهٔ ابزارهای extraction، فرمان دقیق تولید smali/source/resources/native analysis و checksum manifest کل extraction را اضافه کند. اگر این اطلاعات در دسترس نیست، status آن‌ها `UNKNOWN` بماند.

۲. `tools/reproduce_inventory.sh` باید یا به `reproduce_inventory_summary.sh` تغییر نام دهد، یا extraction را در محیط pin‌شده و قابل ثبت بازتولید کند. خروجی باید version ابزارها، OS/container identity، locale، timestamp UTC و hash artifactهای تولیدشده را ثبت کند.

۳. یک `evidence/claim-ledger.tsv` اضافه شود با ستون‌های `claim_id, report, label, path, line_or_command, evidence_type, runtime_required, confidence, contradiction_status`. هر ردیف فقط یک ادعا داشته باشد.

۴. برای manifest، یک decoder مستقل یا `apkanalyzer`/`aapt2 dump xmltree` در محیط مجاز اضافه و diff ساختاری با `source/resources/AndroidManifest.xml` ثبت شود. تا آن زمان signer و binary-manifest equivalence `UNKNOWN` بماند.

۵. برای DEX/smali/source یک فهرست hash‌شدهٔ immutable با `sha256sum` برای همهٔ فایل‌ها تولید شود. source Java-like و smali باید کنار هم برای class/methodهای حساس cross-reference شوند.

۶. گزارش‌های 00 و 08 باید بین «finding APK» و «پیشنهاد طراحی وب» جداکنندهٔ صریح داشته باشند. پیشنهاد طراحی نباید به‌عنوان evidence یا parity اثبات‌شده شمارش شود.

۷. شمارش labelها در گزارش‌های حوزه‌ای حذف یا به «تعداد occurrence برچسب، نه تعداد claim یکتا» محدود شود. confidence باید per-claim و بر مبنای directness، completeness، independence و runtime dependence ثبت شود.

۸. تمام endpointها با context، caller method، data source و reachability static ثبت شوند. literal URL بدون call graph نباید endpoint فعال نامیده شود.

## محدودیت‌های غیرقابل‌رفع با static analysis

**UNKNOWN و ذاتاً خارج از اثبات static:**

- نصب‌پذیری، crash، lifecycle واقعی، permission grant، exported behavior مؤثر پس از نصب و نتیجهٔ deep-link/share.
- اینکه کدام screen واقعاً render می‌شود، مقصد click چیست، back stack و rotation/process restore چگونه عمل می‌کنند.
- host/port broker، DNS، wire framing، serialization، token exchange، certificate validation مؤثر، pinning و reconnect واقعی.
- اینکه FCM یا HMS در دستگاه مشخص انتخاب و bind می‌شود و push واقعاً تحویل/نمایش داده می‌شود.
- فرمت، schema، encryption و key management `preferences.dat`، `accounts.dat`، `data.dat` و baseهای trades.
- اینکه `tradeTransaction` سفارش را ارسال می‌کند، server آن را می‌پذیرد، fill/reject/partial fill رخ می‌دهد یا balance تغییر می‌کند.
- قواعد margin، leverage، spread، commission، swap، slippage، rounding، stop-out و broker-specific policy.
- semantic و effect دقیق native code در ELFهای stripped، مخصوصاً pathهایی که call graph کامل ندارند.
- اصالت ناشر، certificate chain، تطابق commit manifest با source و تفاوت رفتار ABIها در دستگاه واقعی.
- رفتار dynamic code loading، remote config، feature flag، server-driven content و version-dependent Android framework.

## پیشنهاد مرحلهٔ بعدی

### مرحلهٔ A: بستن شکاف provenance

یک محیط reproducible با نسخهٔ دقیق JDK، JADX، apktool/aapt2، binutils، Python و locale بسازید. APK اصلی را از روی hash قفل کنید. extraction را از صفر اجرا کنید و برای هر فایل خروجی manifest hash تولید کنید. manifest binary را با decoder مستقل parse و diff ساختاری کنید.

### مرحلهٔ B: آزمون runtime کنترل‌شده

فقط روی emulator/device آزمایشی و حساب test، APK را اجرا کنید. برای هر سناریو یک trace جدا ذخیره شود: cold start، permission، launcher، deep-link، account login، quote، chart، news، push registration، chat و trade simulation. هر trace باید شامل APK hash، ABI، Android build، زمان UTC، logcat، screenshot/video، state ورودی و نتیجه باشد.

### مرحلهٔ C: شبکه و server

با مجوز، DNS و packet capture کنترل‌شده برای هر سناریو ثبت شود. request/response، TLS metadata، host/port، retry و error mapping جدا ذخیره شوند. secretها redact شوند. endpointی که فقط در literal دیده شده تا قبل از مشاهدهٔ call runtime «active» نامیده نشود.

### مرحلهٔ D: معامله و native

روی broker/test server مجاز، فقط سفارش‌های کم‌ریسک و قابل برگشت اجرا شود. برای هر request، response، order ticket، state محلی و server record correlation ID ثبت شود. برای native، اول call boundary و arguments با instrumentation مجاز مشاهده شود؛ سپس semantics هر متد فقط با آزمون دارای oracle اعلام شود.

### مرحلهٔ E: confidence gate

قبل از هر ادعای parity یا API، claim ledger باید نشان دهد evidence از کدام لایه آمده است: artifact، static call site، runtime observation، network trace یا server oracle. claims بدون runtime نباید از `INFERRED` به `CONFIRMED` ارتقا یابند.

## جمع‌بندی ممیزی

**CONFIRMED:** corpus برای identity/hash، موجودی فایل، resource count، declarationهای Java/JNI، call siteهای محدود و محدودیت‌های decompiler evidence قابل استفاده دارد. **INFERRED:** بخش قابل توجهی از گزارش‌های وب و معماری، پیشنهاد طراحی هستند نه مشاهدهٔ رفتار APK. **UNKNOWN:** رفتار UI، API فعال، server، push، transaction و semantics native بدون runtime/server باقی می‌مانند. مهم‌ترین اصلاح فوری، تفکیک `res` از `source/resources`، تفکیک سه نام library از شش فایل ABI، تغییر عنوان ابزار بازتولید، و تبدیل شمارش occurrenceهای confidence به claim ledger یکتا است.
