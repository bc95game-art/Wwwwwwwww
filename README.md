# MetaTrader 4 APK Forensics

این مخزن برای **مهندسی معکوس ایستای APK MetaTrader 4 و تهیهٔ specification قابل استفاده برای ساخت نسخهٔ وب** ایجاد شده است.

## شروع سریع

- [پروندهٔ forensic و نقشهٔ پوشه](apk-forensics/README.md)
- [جمع‌بندی اجرایی](apk-forensics/00-executive-summary.md)
- [نمایهٔ شواهد](apk-forensics/09-evidence-index.md)
- [شواهد و artifactهای داخل مخزن](apk-forensics/evidence/README.md)
- [مشخصات وب و خلأهای شواهد](apk-forensics/08-web-specification-and-gaps.md)

## وضعیت تحلیل

این corpus بر پایهٔ APK اصلی با SHA-256 زیر است:

```text
c240e6752d4d818b8b72019d7fafb34e01d341db3809e5059d76edcd1f99f3f6
```

تحلیل انجام‌شده ایستا است: APK اجرا نشده، packet capture و instrumentation انجام نشده و منطق سمت سرور یا نتیجهٔ معامله از این مخزن قابل اثبات نیست. همهٔ یافته‌ها با `CONFIRMED`، `INFERRED` یا `UNKNOWN` علامت‌گذاری شده‌اند. Java-like output سورس اصلی قابل build نیست و native ELFها جایگزین سورس C/C++ نیستند.

اطلاعات Wasmdroid و Appetize در `apk-forensics/evidence/external-context.md` عمداً از شواهد APK جدا نگه داشته شده‌اند.
