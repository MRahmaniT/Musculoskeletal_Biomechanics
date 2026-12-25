# HW02 · تحلیل سینرژی‌های عضلانی در راه‌رفتن

محمد رحمانی طلب · بیومکانیک اسکلتی عضلانی · دانشگاه صنعتی شریف

تمرین دوم، دادهٔ EMG شانزده عضله را در یک چرخه راه‌رفتن برای سه فرد تحلیل می‌کند. در MATLAB برای هر فرد، هر رتبهٔ ۲ تا ۷ و هر یک از روش‌های MU و ALS، بیست شروع مستقل اجرا شده است. هر روش از همان مقادیر اولیهٔ روش دیگر در تکرار متناظر استفاده می‌کند. اعداد جدول از بهترین اجراهای رتبهٔ منتخب به دست آمده‌اند.

| فرد | سینرژی | روش | VAF سراسری | کمینهٔ VAF کانال | VAF مرکز‌شده |
| --- | ---: | --- | ---: | ---: | ---: |
| P1 | ۵ | MU | ۹۸٫۷۶٪ | ۸۹٫۷۸٪ | ۸۹٫۱۶٪ |
| P2 | ۵ | ALS | ۹۸٫۹۰٪ | ۹۶٫۴۵٪ | ۸۷٫۱۱٪ |
| P3 | ۵ | MU | ۹۷٫۷۶٪ | ۹۴٫۰۹٪ | ۸۹٫۳۹٪ |

## فایل‌ها · Files

| مسیر | محتوا |
| --- | --- |
| `run_hw02.m` | اجرای کامل تحلیل، ساخت خروجی‌ها و اعتبارسنجی |
| `src/` | تحلیل NNMF، تولید نمودار، آزمون و ساخت بسته تحویل |
| `data/raw/P.mat` | فایل اصلی تمرین در نسخه محلی یا بسته تحویل |
| `report/HW02_Muscle_Synergies_Report.tex` | گزارش فارسی با همان قالب LaTeX تمرین اول |
| `results/course/figures/{brief,complete}/` | پنج شکل مختصر و ۴۴ شکل کامل |
| `results/course/animations/{brief,complete}/` | دو MP4 هشت‌ثانیه‌ای. نسخه مختصر زمان فعال‌سازی سینرژی‌ها را برای سه فرد نشان می‌دهد. نسخه کامل سیگنال ورودی و بازسازی کانال دارای کمترین VAF را هم نمایش می‌دهد. |
| `results/course/tables/` | وزن‌ها، ضرایب فعال‌سازی، بازسازی و آمار روش‌ها |
| `results/course/processed/synergy_analysis.mat` | دادهٔ تحلیل و فاکتورهای همهٔ ۷۲۰ اجرا |

نسخه آمادهٔ تحویل، فایل `HW02_Muscle_Synergies_Report.pdf` را در سطح اول پوشه دارد.

## راهنمای مرور پاسخ‌ها

| بخش تمرین | خروجی عددی و شکل |
| --- | --- |
| ۱. استخراج سینرژی‌ها | فایل‌های `*_W.csv`، `*_C.csv` و `*_reconstruction.csv` برای هر فرد، رتبه و روش. در CSV ضریب‌های هر سینرژی در یک ستون و نمونه‌های چرخه در سطرها هستند. |
| ۲. عضلات غالب و زمان فعال‌سازی | `factor_summary.csv`، `active_windows.csv` و شبکهٔ نمودارهای `*_factors.png`. وزن غالب با حد ۰٫۳۰ از بیشینهٔ ستون و نمونه فعال با حد ۰٫۵۰ از قلهٔ فعال‌سازی تعریف شده است. |
| ۳. انتخاب تعداد سینرژی | `rank_selection.csv`، `channel_vaf.csv` و `01_vaf_and_rank.png`. شروط تصمیم شامل VAF سراسری ≥۹۵٪، کمینهٔ کانال ≥۸۰٪، شاخص مرکز‌شده ≥۸۵٪ و افزایش رتبهٔ بعد کمتر از یک واحد درصد هستند. |
| ۴. پایداری | `restart_runs.csv` و `restart_matches.csv` برای شروع‌های مستقل. `vaf_and_stability.csv` آمار تجمعی و نمودارهای `restart_stability.png` پراکندگی را نشان می‌دهند. |
| ۵. مقایسهٔ افراد | `similarity_matches.csv`، شکل زوج‌های منتخب و دو شکل تطبیق در رتبه مشترک برای MU و ALS. `TimePearson` و `PeakShiftPct` شباهت شکل موج و اختلاف قله را مشخص می‌کنند. |

## بازتولید · Reproduction

از MATLAB با Statistics and Machine Learning Toolbox استفاده کنید. پروژه با R2024a روی macOS اجرا شد. فایل اصلی `P.mat` همراه صورت تمرین در نسخهٔ تحویل، در مسیر `data/raw/` موجود است. از پوشهٔ همین راهنما در پنجرهٔ فرمان MATLAB اجرا کنید.

```matlab
run_hw02
```

برای اجرای فقط محاسبات یا ساخت مجدد شکل‌ها از حالت ذخیره‌شده:

```matlab
addpath('src')
analyze([], [], "tables")
test_outputs([], false)

saved = load('results/course/processed/synergy_analysis.mat');
plot_results(saved.result, 'results/course')
test_outputs()
```

برای ساخت ویدئوها، MATLAB فریم‌ها را تولید می‌کند و `FFmpeg` آن‌ها را به MP4 تبدیل می‌کند. برای ساخت مجدد فقط دو انیمیشن از فاکتورهای ذخیره‌شده، بعد از `addpath('src')` اجرا کنید.

```matlab
saved = load('results/course/processed/synergy_analysis.mat', 'result');
render_cycle_videos(saved.result, 'results/course')
```

برای ساخت PDF، از پوسته به پوشهٔ گزارش بروید. ساخت گزارش به XeLaTeX، بستهٔ xepersian و فونت‌های B Nazanin و Times New Roman نیاز دارد. Amiri و Tinos گزینه‌های جایگزین هستند. شمارهٔ دانشجویی از `report/student.tex` خوانده می‌شود و لوگو در `report/assets/Sharif_logo.png` قرار می‌گیرد.

```bash
cd report
xelatex -interaction=nonstopmode -halt-on-error HW02_Muscle_Synergies_Report.tex
xelatex -interaction=nonstopmode -halt-on-error HW02_Muscle_Synergies_Report.tex
```

برای ساخت ZIP آماده تحویل، از پوشهٔ پروژه در MATLAB اجرا کنید.

```matlab
addpath('src')
studentID = regexp(fileread('report/student.tex'), '\d+', 'match', 'once');
package_submission(studentID, ".")
```

## منبع داده و قراردادها

داده از بستهٔ تمرین دوم درس دکتر فرزام فرهمند است. هش SHA-256 فایل اصلی `e2aa146a47bfd5e8e7e46c243d0d1925152095630718884bb0998dfbc8274cab` است. در نفر سوم، دو مقدار منفی کانال چهارم در نمونه‌های ۶۴ و ۶۵ به صفر محدود شدند و محل و مقدار آن‌ها در `input_corrections.csv` ثبت شده است. نام عضلات و رویدادهای واقعی چرخه در فایل داده مشخص نشده‌اند. شناسه‌های M01 تا M16 متناظر با شماره سطر فایل‌اند. فازهای راه‌رفتن با مرزهای تقریبی روی محور ۰ تا ۹۹ درصد نمایش داده شده‌اند. سرعت پخش انیمیشن نمایشی است.

استفاده از ChatGPT برای جست‌وجو، کدنویسی و تهیه پیش‌نویس گزارش ثبت شده است. [راهنمای nnmf در MathWorks](https://www.mathworks.com/help/stats/nnmf.html)
