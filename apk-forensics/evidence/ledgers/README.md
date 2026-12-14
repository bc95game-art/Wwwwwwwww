# Ledgerهای ساختاریافتهٔ static client

این ledgerها با `tools/build_static_ledgers.py` از corpus موجود تولید می‌شوند و برای استفاده در طراحی وب، جست‌وجو و cross-reference ساخته شده‌اند. آن‌ها وجود declaration، فایل، literal یا call-site را ثبت می‌کنند؛ هیچ ledgerی به‌تنهایی رفتار runtime، API عمومی broker یا نتیجهٔ معامله را ثابت نمی‌کند.

- `navigation-destinations.tsv`: عناصر graphهای navigation شامل fragment، dialog، action، include، deepLink، argument و navigation.
- `resource-file-ledger.tsv`: فایل‌های resource، qualifier، hash و اندازه.
- `settings-storage-ledger.tsv`: اشاره‌های خط‌دار به preference، فایل، cache، FileProvider و storage.
- `network-url-ledger.tsv`: URL/domainهای literal همراه با فایل و خط؛ شامل تکرارهای static و native-analysis است.
- `jni-declaration-ledger.tsv`: declarationهای native در smali و Java-like source.
- `native-elf-ledger.tsv`: hash، ABI/file type، DT_NEEDED و dynamic flags برای هر ELF.
- `screen-domain-class-ledger.tsv`: کلاس‌های مرتبط با UI و دامنه‌های محصول.
- `ledger-summary.txt`: شمارش فعلی ledgerها.

برای تولید مجدد:

```bash
python3 apk-forensics/tools/build_static_ledgers.py
```
