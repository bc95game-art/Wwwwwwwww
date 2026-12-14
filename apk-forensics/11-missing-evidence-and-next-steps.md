# شواهد مفقود و گام‌های بعدی

**[CONFIRMED]** کار static برای inventory، ساختار UI، declarationها و بخشی از call siteها انجام شده است. **[UNKNOWN]** رفتار واقعی APK، server/broker، semantics native و نتیجهٔ معامله در corpus موجود نیست. backlog زیر برای بستن همین شکاف‌ها اولویت‌بندی شده است.

## دروازه تصمیم

**[INFERRED]** specification وب فقط در سطح inventory ایستا قابل شروع است. برای parity رفتاری یا production-ready باید ابتدا ردیف‌های P0 تکمیل شوند. **[UNKNOWN]** زمان و امکان دستیابی به broker، حساب آزمایشی و source native خارج از corpus فعلی است.

## P0 — پیش‌نیاز ادعای کامل‌بودن

| شناسه | کار | نوع evidence | خروجی پذیرش | وضعیت فعلی |
|---|---|---|---|---|
| P0-01 | اجرای APK با hash قفل‌شده روی emulator/device آزمایشگاهی | runtime | trace شامل APK hash، ABI، Android build، زمان UTC، logcat و نتیجه | [UNKNOWN] هیچ runtime capture در corpus نیست |
| P0-02 | capture cold start، launcher، permission، orientation، rotation، back و process death | runtime | screenshot/video، accessibility dump و event trace برای هر حالت | [UNKNOWN] |
| P0-03 | اجرای deep-linkهای manifest و `channels.xml` و share intentها | runtime | intent ورودی، مقصد مشاهده‌شده، back stack و خطا | [UNKNOWN]؛ declarations فقط در `/home/ubuntu/mt4_decompiled/source/resources/AndroidManifest.xml` و `res/navigation/channels.xml` هستند |
| P0-04 | ساخت claim ledger یکتا | static/evidence management | TSV با `claim_id, label, path, line_or_command, evidence_type, runtime_required, confidence, contradiction_status` | [UNKNOWN] شمارش‌های فعلی occurrence برچسب‌اند |
| P0-05 | بازتولید extraction در محیط pin‌شده | static/reproducibility | نسخه ابزار، OS، locale، flags، timestamp و manifest hash همه خروجی‌ها | [UNKNOWN] `reproduce_inventory.sh` فقط summary inventory را تولید می‌کند |
| P0-06 | cross-check مستقل manifest | static | diff ساختاری binary XML با `aapt2/apkanalyzer` و ثبت signer/certificate chain | [UNKNOWN] دو manifest موجودند، decoder مستقل و زنجیره گواهی ثبت نشده است |

## P1 — کارهای static قابل انجام بدون سرور

### P1-A: inventory و provenance

1. **[STATIC / P1]** برای همه فایل‌های `/home/ubuntu/mt4_decompiled` manifest هش SHA-256 بسازید و نسخه ابزار، OS، locale و UTC timestamp را کنار آن ثبت کنید. **[CONFIRMED]** اکنون فقط APK و تعدادی artifact منتخب hash شده‌اند؛ کل extraction manifest نشده است.
2. **[STATIC / P1]** `reproduce_inventory.sh` را به `reproduce_inventory_summary.sh` تغییر نام دهید یا extraction کامل را در container pinned اضافه کنید. **[CONFIRMED]** اسکریپت فعلی در `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/tools/reproduce_inventory.sh:3-19` extraction/decompile انجام نمی‌دهد.
3. **[STATIC / P1]** DEX، smali و Java-like را برای class/methodهای حساس cross-reference کنید. هدف شامل `MainActivity`، `TerminalNetwork`، `TerminalAccounts`، `TerminalTrade`، `OrderSendFragment` و `SocketChatEngine` است. **[CONFIRMED]** هفت خطای JADX و stripped native limitation ثبت شده‌اند؛ مسیرها `/home/ubuntu/mt4_decompiled/COMPLETENESS_REPORT.md:11-22` و `/home/ubuntu/mt4_decompiled/native_analysis/README.md:3-6`.
4. **[STATIC / P1]** همه resourceهای app-specific را از library resource جدا کنید و برای هر destination، dialog، bottom sheet، widget و direct inflate یک جدول path/line بسازید. **[CONFIRMED]** بخشی از این inventory در ممیزی UI آمده، اما مسیر جامع direct inflate هنوز کامل نیست.

### P1-B: navigation و UI

5. **[STATIC / P1]** تمام graphهای `accounts.xml`، `mailbox.xml`، `mt4.xml`، `channels.xml`، `journal.xml`، `tablet.xml`، `chat_create.xml` و `chat_properties.xml` را به route table تبدیل کنید. برای هر مورد نوع fragment/dialog/include/widget و actionها را ثبت کنید. **[CONFIRMED]** وجود بخشی از این graphها ثبت شده؛ active reachability [UNKNOWN] است.
6. **[STATIC / P1]** variantهای `layout-land`، `layout-ldrtl`، `layout-sw400dp`، `layout-sw600dp` و branchهای wide/tablet را با layout پایه diff کنید. **[CONFIRMED]** branchهای `MainActivity.java:1005-1009`، `JournalFragment.java:138` و `TabletChartsFragment.java:125` وجود دارند.
7. **[STATIC / P1]** `inflate` و `setContentView` را برای account، login، servers، indicators، objects، order، news، mail، journal، watchlist و symbols map کنید. نتیجه فقط static call path خواهد بود. **[INFERRED]** این نقشه برای specification اولیه مفید است؛ render واقعی [UNKNOWN] است.
8. **[STATIC / P1]** همه persistence keyها، preference names، file roots، clear/delete callها و FileProvider URI roots را در ledger جداگانه ثبت کنید. **[CONFIRMED]** نمونه‌های قطعی در `Settings.java`، `PreferencesBase`، `TerminalTrade.java` و `public_files_path.xml` موجودند؛ schema [UNKNOWN] است.

### P1-C: native و quality

9. **[STATIC / P1]** برای هر شش ELF در `/home/ubuntu/mt4_decompiled/apk_unpacked/lib/`، DT_NEEDED، SONAME، exports، imports، RELRO، NOW و GNU_STACK را در جدول per-ABI ثبت کنید. **[CONFIRMED]** شش فایل و سه نام library در گزارش native ثبت شده‌اند.
10. **[STATIC / P1]** dynamic registration، `JNI_OnLoad`، `RegisterNatives`، `dlopen/dlsym` و mapping declaration-to-symbol را cross-reference کنید. **[UNKNOWN]** وجود `JNI_OnLoad` در `libmt4.so` ثبت شده، ولی registration داخلی و call graph کامل نیست.
11. **[STATIC / P1]** literal URLها را با caller method، data source، reachability static و نوع سرویس برچسب‌گذاری کنید. **[CONFIRMED]** `content.finteza.com/tr`، bindهای GCM/HMS و مسیر TLS Java ثبت شده‌اند؛ active endpoint [UNKNOWN] است.
12. **[STATIC / P1]** claim ledger را بر اساس directness، independence، completeness و runtime dependence امتیازدهی کنید. **[INFERRED]** این معیار برای جلوگیری از ارتقای declaration به رفتار پیشنهاد شده است؛ confidence عددی فعلی وجود ندارد.

## P2 — runtime لازم روی دستگاه آزمایشگاهی

| شناسه | سناریو | evidence لازم | چیزی که باید جداگانه ثبت شود |
|---|---|---|---|
| R-01 | install، cold start و lifecycle | logcat، screenshot/video، crash report | نصب‌پذیری، ABI انتخاب‌شده، initialization و exception |
| R-02 | layout و accessibility | screenshot در density/size، accessibility dump، TalkBack trace | render، focus order، RTL، font scale، clipping و insets |
| R-03 | navigation | event trace و screen-state timeline | click destination، back stack، pop/restore، rotation و process death |
| R-04 | intent و deep link | intent log و OS result | resolution واقعی `metatrader4` و `app://net.metaquotes.channels` |
| R-05 | account و OTP با داده test | ورودی redacted، callback، state timeline | credential handling، login result، OTP validation و logout cleanup |
| R-06 | quote و chart | screenshot، timestamp، bid/ask، network metadata | منبع و freshness quote، symbol state، spread و chart data |
| R-07 | push | device provider، registration log، bind response و notification trace | انتخاب FCM/HMS، موفقیت bind و تحویل واقعی |
| R-08 | storage | snapshot/hash قبل و بعد از سناریو، restart/crash test | root واقعی، retention، migration، restore و تفاوت local/server state |
| R-09 | native boundary | instrumentation مجاز با نام متد، thread، ورودی/خروجی و exception | اجرای واقعی JNI، ترتیب call، dynamic registration و error path |

**[UNKNOWN]** هیچ‌یک از R-01 تا R-09 در corpus فعلی با trace قابل مشاهده پوشش داده نشده است. اجرای این موارد باید با APK hash، ABI و زمان UTC گره بخورد.

## P3 — server/broker لازم

1. **[SERVER/BROKER / P3]** endpoint، DNS، port، SNI، TLS metadata، handshake، framing و serialization را با packet capture مجاز و redaction secrets ثبت کنید. **[UNKNOWN]** hostname broker و wire protocol از static corpus قابل تعیین نیست.
2. **[SERVER/BROKER / P3]** با broker یا server آزمایشگاهی مجاز login، logout، reconnect و account switch را با server oracle اجرا کنید. **[UNKNOWN]** `networkInnerConnect` فقط native boundary و call path static را ثابت می‌کند.
3. **[SERVER/BROKER / P3]** یک quote test با timestamp و server record ثبت کنید. **[UNKNOWN]** `TradeSymbol` و `selectedGetTradable` quote زنده را ثابت نمی‌کنند.
4. **[SERVER/BROKER / P3]** market، pending، modify، close و close-by را با حجم حداقلی و حساب demo اجرا کنید. برای هر request، response، ticket، execution price، partial fill، reject، requote و timeout correlation ID ثبت شود. **[UNKNOWN]** `tradeTransaction`، callbackهای `request_accepted` و `request_in_process` outcome اقتصادی را ثابت نمی‌کنند.
5. **[SERVER/BROKER / P3]** active/history، balance/equity/margin و server time را قبل و بعد از هر معامله با `tradeHistoryTotal`، `tradeHistoryInfo` و server record مقایسه کنید. **[UNKNOWN]** مقدار واقعی history و semantics `Trade.SuccessCounter` در corpus نیست.
6. **[SERVER/BROKER / P3]** FCM/HMS bind را با پاسخ server و notification delivery آزمایش کنید. **[CONFIRMED]** literalهای `/gcm/bind/mt4` و `/hms/bind/mt4` وجود دارند؛ موفقیت bind و delivery [UNKNOWN] است.
7. **[SERVER/BROKER / P3]** schema، retention و response semantics analytics/Finteza را فقط از traffic مشاهده‌شده استخراج کنید. **[CONFIRMED]** call path `content.finteza.com/tr` و dedup در `analytics.dat` ثبت شده؛ upload موفق و retention server [UNKNOWN] است.

## P4 — مواردی که از corpus فعلی قابل بازیابی نیستند

- **[UNKNOWN — OUTSIDE RECOVERY]** source اصلی native و type/control-flow کامل ELFهای stripped؛ فقط disassembly و symbol surface موجود است.
- **[UNKNOWN — OUTSIDE RECOVERY]** schema و key management فایل‌های `accounts.dat`، `data.dat` و trade bases بدون parser معتبر یا مشاهدهٔ runtime.
- **[UNKNOWN — OUTSIDE RECOVERY]** قواعد broker مانند margin، leverage، commission، swap، stop-out، FIFO، netting/hedging و slippage بدون server oracle.
- **[UNKNOWN — OUTSIDE RECOVERY]** نتیجهٔ تاریخی login، quote، push، chat یا معامله در زمان تولید APK؛ corpus snapshot جایگزین observation تاریخی نیست.
- **[UNKNOWN — OUTSIDE RECOVERY]** license و حق بازتوزیع assetهای استخراج‌شده از APK بدون provenance حقوقی ناشر.
- **[UNKNOWN — OUTSIDE RECOVERY]** pixel parity، animation، pressed state، accessibility quality و رفتار device-specific بدون اجرای همان APK روی target.
- **[UNKNOWN — OUTSIDE RECOVERY]** semantics دقیق `ptrace`، signature، OTP و certificate pinning بدون call graph، input/output observation یا source معتبر.

## معیار پایان backlog

**[INFERRED]** یک ادعا فقط زمانی از `UNKNOWN` به `CONFIRMED` ارتقا یابد که evidence مناسب همان لایه ثبت شده باشد: artifact برای وجود فایل، static call site برای مسیر کد، runtime observation برای رفتار دستگاه، network trace برای endpoint/protocol و server oracle برای outcome اقتصادی. declaration، literal، resource name و symbol به‌تنهایی این ارتقا را انجام نمی‌دهند.

**[CONFIRMED]** تا پیش از تکمیل P0 و دست‌کم سناریوهای اصلی P2، specification وب باید فقط inventory و پیشنهاد طراحی باشد. **[UNKNOWN]** بدون P3 نمی‌توان API، data contract، quote یا trading behavior را به specification تولیدی تبدیل کرد.

## ورودی‌های لازم برای specification وب

**[INFERRED]** برای نسخهٔ اولیه این ورودی‌ها کافی‌اند: route inventory static، نام و نوع destinationها، layout/resource inventory، فهرست stateهای persistence در سطح key/path، و برچسب صریح هر مورد به‌عنوان `CONFIRMED` یا `INFERRED`.

**[UNKNOWN]** برای نسخهٔ parity این ورودی‌ها کم‌اند: screenshot و accessibility dump برای هر screen، event trace، back/deep-link behavior، breakpoint و font-scale matrix، دادهٔ نمونهٔ redacted، قرارداد server، خطاهای واقعی، و تصمیم روشن دربارهٔ مواردی که native/server قابل بازسازی نیستند.

**[INFERRED]** اکنون برای specification اولیه آماده‌ایم؛ برای specification کامل، parity یا production integration آماده نیستیم.

## مسیرهای مرجع

- corpus: `/home/ubuntu/mt4_decompiled`
- audit reports: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/audit/01-ui-pages.md` تا `08-quality-evidence.md`
- inventory: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt`
- reproduction tool: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/tools/reproduce_inventory.sh`

## کار static جدید انجام‌شده

**[CONFIRMED]** ledgerهای ساختاریافتهٔ navigation، resources، settings/storage، network URLs، JNI، native ELF و screen/domain classes در `evidence/ledgers/` اضافه شدند. این کار بخشی از backlog static مربوط به تبدیل inventory به جدول‌های قابل استفاده را پوشش می‌دهد؛ موارد runtime، broker/server، schema native و outcome معامله همچنان باز هستند.
