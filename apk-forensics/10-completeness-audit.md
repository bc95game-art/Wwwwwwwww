# ممیزی نهایی کامل‌بودن corpus و ادعاها

**حکم نهایی:** corpus برای توصیف ایستای APK، منابع، manifest، گراف‌های navigation، declarationهای Java/JNI، call siteهای منتخب، storage boundary و metadata شش فایل ELF قابل استفاده است. corpus برای اثبات render واقعی، reachability، رفتار back stack، login موفق، endpoint و پروتکل broker، push تحویل‌شده، schema و حفاظت فایل‌ها، fill معامله یا رفتار backend کامل نیست. بنابراین ادعای «همه‌چیز کامل» قابل قبول نیست.

## مبنای شواهد

- **[CONFIRMED]** سه کپی APK hash یکسان `c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6` و اندازه یکسان دارند. مسیرهای مرجع: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/artifact-sha256sums.txt` و `/home/ubuntu/mt4_decompiled/metatrader4.apk`.
- **[CONFIRMED]** inventory تعداد `smali=6262`، `source/sources=5775`، `source/resources=2991` و `apk_unpacked=2724` را ثبت می‌کند؛ مسیر: `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/inventory/deep-static-inventory.txt:11612-11622`.
- **[CONFIRMED]** `source/resources=2991` شامل `res=2690` و `assets=144` است. این عدد به‌تنهایی completeness معنایی را ثابت نمی‌کند.
- **[CONFIRMED]** هفت خطای JADX ثبت شده و ELFها stripped/optimized هستند؛ مسیرها: `/home/ubuntu/mt4_decompiled/COMPLETENESS_REPORT.md:11-22` و `/home/ubuntu/mt4_decompiled/native_analysis/README.md:3-6`.
- **[UNKNOWN]** extraction از صفر با همان نسخه ابزار، flags، locale و environment به‌صورت byte-for-byte بازتولید شده است؛ ابزار موجود فقط summary inventory را بازتولید می‌کند.

## سطح پوشش هر حوزه

| حوزه | سطح پوشش | وضعیت غالب | نتیجه قابل اتکا | شکاف اصلی |
|---|---|---|---|---|
| هویت APK و provenance | بالا | [CONFIRMED] | hash و اندازه نسخه‌های موجود همسان است | signer، certificate chain و اصالت ناشر [UNKNOWN] |
| manifest و intent | متوسط رو به بالا | [CONFIRMED] / [UNKNOWN] | MainActivity، `singleTask`، VIEW با scheme `metatrader4` و SEND برای چند mime type ثبت شده‌اند | resolution واقعی OS، exported مؤثر و رفتار task [UNKNOWN] |
| صفحات، layout و navigation XML | متوسط رو به بالا | [CONFIRMED] | graphها، destinationها، actionها، dialogها و دو NavHost ثبت شده‌اند | render، reachability، back stack و transition [UNKNOWN] |
| UI و responsive variants | متوسط | [CONFIRMED] / [INFERRED] | layoutهای پایه، land/RTL/size و branchهای wide/tablet قابل inventory هستند | pixel parity، insets، accessibility و font-scale [UNKNOWN] |
| resource، locale و asset | متوسط | [CONFIRMED] | 2690 res و 144 asset و call siteهای منتخب ثبت شده‌اند | resolution نهایی، مصرف واقعی، license و playback/render [UNKNOWN] |
| state و persistence | متوسط | [CONFIRMED] / [UNKNOWN] | SharedPreferences، native preferences، account/trade files، cache و FileProvider paths مشخص‌اند | schema، encryption، migration، retention و restore [UNKNOWN] |
| شبکه، TLS، push و analytics | پایین تا متوسط | [CONFIRMED] / [UNKNOWN] | مسیر TLS Java، Finteza، bindهای GCM/HMS و native boundary ثبت شده‌اند | host/port broker، protocol، پاسخ server، provider و delivery [UNKNOWN] |
| account و OTP | متوسط در سطح static | [CONFIRMED] | declarationها و initialization `accounts.dat`/`data.dat` ثبت شده‌اند | credential semantics، login، OTP validation و session [UNKNOWN] |
| quote، order و history | متوسط در سطح capability | [CONFIRMED] / [INFERRED] | validation، `tradeTransaction`، انواع order، close-by و history call site دیده می‌شوند | quote زنده، acceptance، fill، balance و broker rules [UNKNOWN] |
| native/JNI و ELF | متوسط رو به بالا در inventory | [CONFIRMED] | سه نام library، شش فایل ABI-specific، symbols، DT_NEEDED و hardening flags ثبت شده‌اند | call graph، source native، semantics، exploitability و runtime [UNKNOWN] |
| کیفیت و بازتولیدپذیری evidence | متوسط رو به پایین | [CONFIRMED] / [UNKNOWN] | hash APK و برخی artifactها و limitations ثبت شده‌اند | manifest hash جامع extraction، tool pinning و claim ledger یکتا [UNKNOWN] |

## بخش‌هایی که واقعاً پوشش دارند

### ساختار UI و navigation

- **[CONFIRMED]** `accounts.xml` مقصدهای account، OTP، login، servers، broker و دو dialog برای EULA و OpenAccount را ثبت می‌کند؛ مسیر: `/home/ubuntu/mt4_decompiled/source/resources/res/navigation/accounts.xml:3-108`.
- **[CONFIRMED]** `mt4.xml` مقصدهای Settings، About، ContactDev و dialog JetpackDialog را ثبت می‌کند؛ مسیر: `.../res/navigation/mt4.xml:3-22`.
- **[CONFIRMED]** `mailbox.xml` سه fragment MailList، SendMail و Mail و actionهای آن‌ها را ثبت می‌کند؛ مسیر: `.../res/navigation/mailbox.xml:3-32`.
- **[CONFIRMED]** `channels.xml` start destination، graph include، chat/login/search/messages/push/banned/language و سه deep-link declaration در scheme `app://net.metaquotes.channels` را ثبت می‌کند؛ مسیر: `.../res/navigation/channels.xml:3-82`.
- **[CONFIRMED]** `activity_main.xml` و `activity_main_width.xml` دو NavHost با `content` و `content_dialog` دارند؛ مسیرها: `.../res/layout/activity_main.xml:15-21,102-107` و `.../res/layout/activity_main_width.xml:6-23`.
- **[CONFIRMED]** bottom bar شش‌گانه، ارتفاع 49dp و indicator chat با visibility اولیه `gone` در `activity_main.xml:22-100` ثبت شده است.
- **[CONFIRMED]** `MainActivity.java:1005-1009` انتخاب layout wide یا پایه را بر اساس `gb2.f8639l` نشان می‌دهد.
- **[CONFIRMED]** کلاس‌ها و call siteهای dialog در `JetpackDialog.java:43,92`، `RiskWarningDisclaimerDialog.java:19,27` و `EULAFragment.java:94` وجود دارند.
- **[INFERRED]** می‌توان از این artifacts برای طراحی inventory و route map وب استفاده کرد؛ modal semantics، z-order، dismiss و back behavior هنوز اثبات نشده‌اند.

### state، storage و فایل

- **[CONFIRMED]** `Settings` از SharedPreferences با نام `mt4`، primitive/string و serialized Base64 استفاده می‌کند؛ مسیر: `.../terminal/Settings.java:17-26,77-106,114-162`.
- **[CONFIRMED]** `PreferencesBase` مسیر `preferences/preferences.dat` و native get/put را دارد؛ مسیر: `.../terminal/PreferencesBase.java`.
- **[CONFIRMED]** `TerminalAccounts` `accounts.dat` و `data.dat` را به initializerهای account و OTP می‌دهد؛ مسیر: `.../terminal/TerminalAccounts.java:62-70`.
- **[CONFIRMED]** `TerminalTrade` مسیر `bases/<server>/trades/<account-id>/` را load/save/delete می‌کند؛ مسیر: `.../terminal/TerminalTrade.java:30-53`.
- **[CONFIRMED]** News/Mail cache و HTML زیر `getCacheDir` و FileProvider roots در `public_files_path.xml` ثبت شده‌اند.
- **[UNKNOWN]** schema، رمزنگاری، key management، atomicity، migration، retention و نتیجه backup/restore این فایل‌ها.

### account، معامله و native boundary

- **[CONFIRMED]** `TerminalNetwork.java:103-132` account lookup، آماده‌سازی trade/history و `networkInnerConnect` را زنجیره می‌کند.
- **[CONFIRMED]** `OrderFragment.java:164-170` `tradeCheckTransaction` و `OrderSendFragment.java:244` `tradeTransaction` را به‌عنوان دو call site جدا نشان می‌دهند.
- **[CONFIRMED]** `TradeRecord.java:77-122` mapping انواع buy/sell/pending/balance/credit و تشخیص pending را ثبت می‌کند.
- **[CONFIRMED]** `OrderCloseByFragment.java:156-193` نوع‌های close-by 73/74 را مدل می‌کند.
- **[CONFIRMED]** `HistoryFragment.java:345-360,545-565,621-645` sort، period، history info و total را فراخوانی می‌کند.
- **[CONFIRMED]** `TerminalTrade.java:88-146` declaration surface معامله و history را دارد.
- **[INFERRED]** ساختار static با terminal معاملاتی native-backed سازگار است.
- **[UNKNOWN]** login موفق، quote زنده، fill، partial fill، reject، requote، margin، commission، balance و نتیجه broker.

## ادعاهایی که باید اصلاح شوند

- **[INFERRED]** «API/route عمومی وب» به «declaration surface داخلی» یا «route/view name در resource» تغییر کند. Navigation XML و JNI declaration قرارداد عمومی backend نیستند.
- **[INFERRED]** «دو host modal» به «دو NavHost شامل `content` و `content_dialog`» محدود شود. modal بودن و dismiss فقط با runtime capture قطعی می‌شود.
- **[INFERRED]** «پشتیبانی deep link» به «intent-filter یا declaration گراف ثبت شده است» محدود شود. اجرای موفق URI و browser invocation [UNKNOWN] است.
- **[INFERRED]** «ارسال سفارش» به «فراخوانی native `tradeTransaction` با transaction object از UI» تغییر کند.
- **[INFERRED]** `request_accepted` و `request_in_process` فقط callback/UI state هستند؛ fill و settlement [UNKNOWN] است.
- **[INFERRED]** `Trade.SuccessCounter` فقط افزایش مشروط محلی در `i==0` است؛ شمارنده موفقیت server نیست.
- **[INFERRED]** `accounts.dat` و `data.dat` فقط نام مسیر و initializer دارند؛ credential file یا encrypted file [UNKNOWN] است.
- **[INFERRED]** «۶ کتابخانه native» به «سه نام library و شش فایل ABI-specific» تغییر کند.
- **[INFERRED]** «decoded resources=2991» به «source/resources total=2991، شامل res=2690 و assets=144» تغییر کند.
- **[INFERRED]** TLS به `Mql5Socket.java:62-67` محدود شود؛ host، استفاده برای broker و موفقیت handshake [UNKNOWN] است.
- **[INFERRED]** RELRO/NOW/GNU_STACK و stack protector فقط hardening مشاهده‌شده در هر ELF هستند؛ امنیت کل محصول و exploitability [UNKNOWN] است.
- **[INFERRED]** asset قابل استفاده برای وب فقط به وجود فایل محدود شود؛ ownership و license [UNKNOWN] است.

## تناقض‌های گزارش‌های قبلی و رفع آن‌ها

1. **[CONFIRMED]** عدد 2991 در برخی خلاصه‌ها «decoded resources» نامیده شده، در حالی که inventory آن را مجموع `source/resources` می‌داند. **[INFERRED]** تفکیک 2690 `res` و 144 `assets`.
2. **[CONFIRMED]** «شش library» و «سه library» بدون تفکیک file/name آمده است. **[INFERRED]** سه نام library در دو ABI، یعنی شش فایل ELF.
3. **[INFERRED]** «بخش عمده منطق حساب و معامله در `libmt4.so`» از declarationها قابل اندازه‌گیری نیست. **[INFERRED]** «بخشی از منطق به native boundary واگذار شده است».
4. **[INFERRED]** literalهای error و stateهای accepted/rejected/requote به‌عنوان رفتار مشاهده‌شده نوشته شده‌اند. **[INFERRED]** فقط artifact یا backlog تست.
5. **[INFERRED]** routeهای navigation و نام‌های JNI به‌عنوان API وب تعبیر شده‌اند. **[INFERRED]** declaration داخلی و capability static.
6. **[CONFIRMED]** ابزار `reproduce_inventory.sh` فقط summary را بازتولید می‌کند. **[INFERRED]** نام و ادعای آن به reproduction کامل extraction تعمیم داده نشود.
7. **[CONFIRMED]** شمارش برچسب‌ها occurrence است، نه claim یکتا. **[INFERRED]** claim ledger با یک ردیف برای هر ادعا لازم است.

## آیا برای specification وب آماده‌ایم؟

**[INFERRED]** برای specification اولیه و محدود به inventory ایستا آماده‌ایم: نام صفحات، گروه‌بندی navigation، وجود dialogها، layoutهای پایه، storage boundary و capabilityهای اعلام‌شده را می‌توان به‌عنوان ورودی طراحی ثبت کرد.

**[UNKNOWN]** برای specification parity یا production-ready آماده نیستیم. ورودی‌های کم عبارت‌اند از screenshot و accessibility dump واقعی، event trace و تست orientation/back/rotation، رفتار deep-link و permission، قرارداد server و packet capture مجاز، داده و oracle broker آزمایشی، schema یا adapter معتبر native storage، و source یا disassembly کافی برای منطق native.

تا ورود این موارد، هر route وب باید با برچسب **[INFERRED]** و هر رفتار تعاملی/سروری با برچسب **[UNKNOWN]** در specification بماند.

## ارجاع به corpus و ممیزی‌ها

- `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/audit/01-ui-pages.md`
- `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/audit/02-navigation-state.md`
- `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/audit/03-resources-assets.md`
- `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/audit/04-network-api.md`
- `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/audit/05-storage-settings.md`
- `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/audit/06-account-trading.md`
- `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/audit/07-native-jni.md`
- `/home/ubuntu/repos/Wwwwwwwww/apk-forensics/audit/08-quality-evidence.md`
- `/home/ubuntu/mt4_decompiled/COMPLETENESS_REPORT.md`
- `/home/ubuntu/mt4_decompiled/native_analysis/README.md`

## بهبود انجام‌شده پس از ممیزی دوم

**[CONFIRMED]** برای تبدیل corpus به ورودی عملی‌تر specification، ledgerهای ساختاریافته در `evidence/ledgers/` تولید شدند: navigation، resource، settings/storage، URL/domain، JNI، ELF و کلاس‌های دامنه. خلاصهٔ فعلی در `evidence/ledgers/ledger-summary.txt` است و generator آن `tools/build_static_ledgers.py` می‌باشد.

**[INFERRED]** این ledgerها پوشش استخراج استاتیک از خود client را به محدودهٔ بالاتری نزدیک می‌کنند، چون به‌جای اتکا به خلاصهٔ روایی، مسیر فایل، شمارهٔ خط، hash و نوع declaration را قابل جست‌وجو می‌کنند. بااین‌حال امتیاز آن‌ها نباید به‌عنوان درصد رفتار واقعی MetaTrader یا backend broker گزارش شود.
