# تمرین اول بیومکانیک اسکلتی عضلانی

گزارش بر اندازه‌گیری سه‌بعدی مارکرهای آزمودنی P1 از مجموعه عمومی
[Van der Zee و همکاران](https://doi.org/10.1038/s41597-022-01817-1)
استوار است. آزمون ۲۰، راه‌رفتن با سرعت ۱٫۲۵ متر بر ثانیه روی تردمیل و با
طول و آهنگ گام ترجیحی است. بازه ۱۰ تا ۱۵ ثانیه با نرخ ۱۲۰ هرتز تحلیل شد و
برای کالیبراسیون از آزمون ایستای همان آزمودنی استفاده شد.

## بازتولید تحلیل

دستورها را از پوشه `HW01_Gait_Kinematics` اجرا کنید.

```bash
python -m pip install -r requirements.txt
python src/test_pipeline.py
python src/get_data.py --selected
python src/validate_c3d_pair.py --start 10 \
  --walk data/raw/p1_trial20.c3d --static data/raw/p1_standing_1.c3d
python src/analyze.py --mode real --start 10 --force-events \
  --walk data/raw/p1_trial20.c3d --static data/raw/p1_standing_1.c3d
python src/test_outputs.py --mode real
```

دریافت انتخابی حدود ۳٫۵ مگابایت انتقال دارد. شکل‌های مختصر و کامل،
انیمیشن‌ها و جدول‌های خروجی در `results/real/` قرار می‌گیرند.
زمان تماس‌ها از نیروی عمودی باند به دست می‌آید و با حرکت پاشنه همان پا
تطبیق داده می‌شود. برای اجرای آزمایشی مصنوعی به [راهنمای اصلی](README.md) مراجعه کنید.

## ساخت گزارش

از پوشه `report` دو بار `xelatex -halt-on-error main.tex` را اجرا کنید.
[راهنمای گزارش](report/README.md) محل فایل محلی شماره دانشجویی و لوگو و
فونت‌های جایگزین را توضیح می‌دهد.
