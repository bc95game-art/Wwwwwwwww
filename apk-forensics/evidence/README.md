# شواهد محلی و artifactهای اصلی

این پوشه شواهدی را نگه می‌دارد که گزارش‌های forensic به آن‌ها ارجاع می‌دهند. فایل‌ها فقط برای تحلیل مجاز و مستندسازی نگه‌داری شده‌اند؛ هیچ artifact باینری به‌عنوان کد منبع اصلی یا رفتار runtime معرفی نمی‌شود.

- `original/metatrader4.apk`: APK اصلی بدون تغییر؛ hash در `inventory/artifact-sha256sums.txt`.
- `artifacts/mt4_decompiled_repaired.zip`: بستهٔ کامل extraction/recovery شامل smali، Java-like output، منابع decoded، archive بازشده و native analysis.
- `artifacts/mt4_rebuilt_signed.apk`: APK بازسازی‌شده با کلید آزمایشی؛ با APK اصلی یکی نیست و فقط artifact بازسازی است.
- `manifests/AndroidManifest.decoded.xml`: کپی manifest decoded برای خواندن مستقیم و ارجاع پایدار.
- `inventory/`: hashها و فهرست‌های قابل بازتولید.

برای بازتولید روی محیطی که extraction root در دسترس است:

```bash
bash apk-forensics/tools/reproduce_inventory.sh /path/to/metatrader4.apk /path/to/mt4_decompiled
```
