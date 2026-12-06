# تمرین اول بیومکانیک اسکلتی عضلانی

**وضعیت:** کد و داده مصنوعی آزمایش شده‌اند؛ داده واقعی به علت محدودیت شبکه دریافت نشده و شاخه C3D هنوز با فایل واقعی آزمون نشده است. نتایج مصنوعی را به عنوان آزمایش انسانی تحویل ندهید.

## نصب و اجرای آزمایشی
از پوشه اصلی پروژه در ترمینال (macOS/Linux/Windows):

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/make_demo.py
python src/analyze.py --mode demo
```

برای MP4 نصب ffmpeg لازم است (macOS: `brew install ffmpeg`). در نبود آن GIF ذخیره می‌شود. بدون تولید مجدد انیمیشن: `--no-animation`.

## دریافت داده واقعی
منبع: van der Zee et al. (2022), https://doi.org/10.1038/s41597-022-01817-1 ؛ آرشیو Level 1: https://doi.org/10.6084/m9.figshare.19718500 (حدود یک گیگابایت). از صفحه Figshare می‌توانید دستی دانلود کنید. اجرای زیر تلاش می‌کند آرشیو را دانلود و نام اعضای C3D را فهرست کند:

```bash
python src/get_data.py --download
# یا، اگر آرشیو را دستی دانلود کرده‌اید:
python src/get_data.py --archive "/path/to/archive.zip"
```

در `data/raw/archive_members.txt` نام دقیق فایل‌ها را ببینید. یک آزمون راه رفتن (ترجیحاً trial 20، سرعت 1.25 m/s) و آزمون استاتیک همان فرد و همان جلسه را طبق مقاله و نام فایل‌ها انتخاب کنید. جایگزین‌های زیر نام نمونه‌اند، نه نام واقعی تأییدشده:

```bash
python src/get_data.py --archive "/path/to/archive.zip" --trial "EXACT_WALK_MEMBER.c3d" --static "EXACT_STATIC_MEMBER.c3d"
python src/analyze.py --mode real --walk "data/raw/ACTUAL_WALK.c3d" --static "data/raw/ACTUAL_STATIC.c3d"
```

اگر برچسب مارکرها متفاوت باشند، پیام خطا فهرست برچسب‌ها را نشان می‌دهد؛ طبق جدول مارکرهای مقاله و نه با حدس، نگاشت نام‌ها را در `src/biomech.py` تطبیق دهید. فایل‌ها باید دست‌کم پنج ثانیه پیوسته داده معتبر داشته باشند. امکان تغییر شروع (`--start 2`) یا فرکانس قطع (`--cutoff 6`) وجود دارد. کد به طور خودکار هیچ داده مصنوعی را به جای داده واقعی مصرف نمی‌کند.

## خروجی‌ها
- `materials/`: فهرست منابع درس و محل نگهداری محلی جزوات؛ فایل‌های PDF خصوصی در مخزن عمومی منتشر نمی‌شوند.
- `src/`: دریافت داده، ساخت نمونه آزمایشی، توابع محاسباتی و تحلیل کامل
- `data/demo/`: داده مصنوعی راه‌رفتن و کالیبراسیون که با اجرای `make_demo.py` ساخته می‌شود؛ واحد متر، زمان ثانیه
- `data/raw/`: محل فایل‌های C3D واقعی
- `results/demo/` یا `results/real/`: ۳۳ نمودار PNG، انیمیشن، جداول CSV، ماتریس‌های NPZ، مشخصات JSON و متغیرهای LaTeX
- `report/main.tex`: متن فارسی، خواندن خودکار اعداد و شکل‌ها از پوشه نتایج

## گزارش
با XeLaTeX و بسته xepersian، فونت DejaVu Sans (فونت‌ها در بسته پروژه قرار ندارند):

```bash
cd report
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
# بعد از تحلیل واقعی:
xelatex -jobname=real_report '\def\ResultDir{../results/real}\input{main.tex}'
```

گزارش واقعی پس از بررسی تطابق مارکرها، کیفیت کالیبراسیون، رویدادهای گیت و نمودار مرجع باید تکمیل شود. نتیجه‌گیری بالینی از روی زاویه زانو به تنهایی ممکن نیست. نرخ زاویه کاردان با مؤلفه‌های بردار سرعت زاویه‌ای یکسان نیست. الگوی مصنوعی برای اعتبارسنجی بالینی ساخته نشده است.

منابع: جزوات دکتر فرزام فرهمند، درس بیومکانیک اسکلتی عضلانی؛ مقاله Van der Zee et al. 2022؛ Fukuchi et al. 2018, https://doi.org/10.7717/peerj.4640 ؛ Winter 2009. هوش مصنوعی ChatGPT در پژوهش و برنامه‌نویسی و تهیه پیش‌نویس استفاده شده است. دانشجو باید داده واقعی و محاسبات و نتیجه‌گیری خود را بررسی کند.

## نسخه کامل گزارش با قالب اختصاصی

گزارش توسعه‌یافته در `report/main.tex` و قالب در `report/HomeWorkTemplate.sty` قرار دارند. پس از تولید نمودارها، از پوشه `report` دوبار `xelatex -halt-on-error main.tex` را اجرا کنید. فونت فارسی B Nazanin و فونت انگلیسی Times New Roman تنظیم شده‌اند؛ در صورت نبود آن‌ها Amiri و Tinos جایگزین می‌شوند. شماره دانشجویی و لوگو را به صورت محلی مطابق [راهنمای گزارش](report/README.md) وارد کنید. گزارش مبتنی بر داده مصنوعی است.
