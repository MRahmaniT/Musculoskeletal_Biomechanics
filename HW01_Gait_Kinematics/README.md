# HW01 · تحلیل سینماتیک راه‌رفتن

محمد رحمانی طلب · بیومکانیک اسکلتی عضلانی · دانشگاه صنعتی شریف

گزارش از داده ثبت حرکت آزمودنی P1، آزمون ۲۰، روی تردمیل با سرعت ۱٫۲۵ متر بر ثانیه استفاده می‌کند. بازه ۱۰ تا ۱۵ ثانیه شامل ۶۰۱ فریم ثبت نشانگر با نرخ ۱۲۰ هرتز است. هر ۲۱ نشانگر لازم برای ردیابی در تمام فریم‌های تحلیل موجود بودند.

## فایل‌ها · Files

| مسیر | محتوا |
| --- | --- |
| `report/HW01_Gait_Kinematics_Report.tex` | متن گزارش فارسی، قابل ساخت با XeLaTeX |
| `data/raw/` | ثبت راه‌رفتن و ثبت ایستای همان آزمودنی |
| `data/van_der_zee_provenance.json` | نام اعضای آرشیو، شناسه منبع و هش‌های SHA-256 |
| `results/real/figures/{brief,complete}/` | نمودارهای مختصر و کامل، شامل نسخه‌های برچسب‌دار |
| `results/real/animations/brief/gait_brief_1x.mp4` | انیمیشن مختصر، پنج ثانیه با سرعت واقعی |
| `results/real/animations/complete/gait_complete_1x.mp4` | انیمیشن کامل همراه با برچسب نشانگرها |
| `results/real/{processed,tables}/` | مختصات، ماتریس‌های دوران، تماس پا و نتایج عددی |
| `src/` | دریافت داده، اعتبارسنجی، تحلیل و آزمون‌های عددی |

نسخه آماده تحویل، فایل `HW01_Gait_Kinematics_Report.pdf` را در سطح اول پوشه دارد.

## راهنمای مرور پاسخ‌ها

| موضوع | محل توضیح در گزارش | خروجی قابل بررسی |
| --- | --- | --- |
| ۱. داده و نمایش حرکت | داده‌ها، پنجره تحلیل و نمایش سه‌بعدی | `marker_inventory.csv`، دو انیمیشن پنج‌ثانیه‌ای و شکل‌های نشانگر |
| ۲. چارچوب‌ها و زاویه‌های مفصلی | چارچوب فنی، کالیبراسیون ایستا و زاویه‌ها | `rotation_matrices.npz`، `angles_raw.csv` و `angles_filtered.csv` |
| ۳. نرخ تغییر زاویه | فیلتر، مشتق‌گیری و نرخ زاویه | نمودارهای `velocity/` و جدول‌های `velocity_*.csv` |
| ۴. شتاب تغییر زاویه | شتاب زاویه و مقایسه ترتیب عملیات | نمودارهای `acceleration/`، جدول‌های `acceleration_*.csv` و `summary.csv` |
| ۵. چرخه فلکشن زانو | تشخیص تماس، چرخه فلکشن زانو و بحث | `gait_events.csv`، `knee_cycle_metrics.csv` و نمودار `06_knee_cycles.png` |

مسیر فایل‌های عددی و شکل‌ها از پوشه `results/real/` در جدول فایل‌ها مشخص شده است. نمودارهای نرخ و شتاب، مشتق خام و دو ترتیب فیلتر و مشتق را مقایسه می‌کنند.

## بازتولید · Reproduction

فرمان‌ها در پوشه همین راهنما اجرا می‌شوند. اگر دو فایل C3D در `data/raw/` موجودند، مرحله دریافت لازم نیست.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/test_pipeline.py
python src/get_data.py --selected
python src/validate_c3d_pair.py --start 10 \
  --walk data/raw/p1_trial20.c3d --static data/raw/p1_standing_1.c3d
python src/analyze.py --mode real --start 10 --force-events \
  --walk data/raw/p1_trial20.c3d --static data/raw/p1_standing_1.c3d
python src/test_outputs.py --mode real
```

ابزار دریافت حدود ۳٫۵ مگابایت از آرشیو عمومی را برای استخراج جفت انتخاب‌شده می‌خواند و هش فایل‌ها را کنترل می‌کند. برای آرشیو محلی از `--selected --archive /path/to/level1.zip` استفاده شود. در PowerShell مسیر فعال‌سازی محیط `.venv\Scripts\Activate.ps1` است. برای خروجی MP4 به FFmpeg نیاز است. در صورت نبود آن، انیمیشن به صورت GIF ذخیره می‌شود.

برای ساخت گزارش با XeLaTeX و بسته‌های xepersian و csvsimple، از پوشه ریشه اجرا شود:

```bash
cd report
xelatex -interaction=nonstopmode -halt-on-error HW01_Gait_Kinematics_Report.tex
xelatex -interaction=nonstopmode -halt-on-error HW01_Gait_Kinematics_Report.tex
```

گزارش شکل‌ها و جدول‌ها را از `../results/real/` می‌خواند. فونت‌های اصلی B Nazanin و Times New Roman هستند. Amiri و Tinos فونت‌های جایگزین‌اند. فایل محلی `student.tex` شماره دانشجویی را تعریف می‌کند و `assets/Sharif_logo.png` تصویر سربرگ است.

## بسته تحویل · Submission archive

پس از ساخت PDF، در نسخه Git از پوشه ریشه پروژه فرمان زیر اجرا شود. به‌جای `STUDENT_ID` شماره دانشجویی قرار گیرد.

```bash
python src/package_submission.py STUDENT_ID --output-dir ..
```

آرشیو `MSB-HW1-STUDENT_ID.zip` شامل PDF گزارش، جفت C3D، دو نسخه شکل‌ها و انیمیشن، جدول‌ها و فایل‌های بازتولید است. داده‌ها و خروجی‌های آزمون مصنوعی در بسته تحویل قرار نمی‌گیرند.

## منبع داده و قراردادها

داده اندازه‌گیری‌شده از آزمون راه‌رفتن `p1_trial20.c3d` و ثبت ایستای `p1_standing_1.c3d` در [آرشیو سطح یک با مجوز CC0](https://doi.org/10.6084/m9.figshare.19718500.v1) تهیه شده است. جزئیات پروتکل در [مقاله Van der Zee و همکاران](https://doi.org/10.1038/s41597-022-01817-1) آمده است. فایل `raw_window_m.csv` محورهای آزمایشگاه را حفظ می‌کند. فایل `reference_window_m.csv` مختصات را در چارچوب لگن ایستا ارائه می‌کند. هر دو فایل بر حسب متر هستند.

آزمون مصنوعی نرم‌افزار فقط در نسخه Git با `src/make_demo.py` و `src/analyze.py --mode demo` اجرا می‌شود و برچسب `SYNTHETIC DEMO` دارد. مبانی درسی شامل مباحث نشانگرگذاری، مدل اسکلتی و تحلیل سینماتیک در جزوه درس دکتر فرزام فرهمند است.
