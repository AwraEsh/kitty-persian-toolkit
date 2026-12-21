# راهنمای کامل Kitty Persian Toolkit

[راهنمای انگلیسی](README.md) · [دریافت آخرین نسخه](https://github.com/AwraEsh/kitty-persian-toolkit/releases/latest) · [گزارش مشکل](https://github.com/AwraEsh/kitty-persian-toolkit/issues)

ابزار Kitty Persian Toolkit برای تنظیم فارسی و انگلیسی در Kitty و Zsh، ساخت یک فونت ترکیبی، نصب تم و تنظیم حرکت کرسر طراحی شده است. می‌توانید این قابلیت‌ها را با هم یا جداگانه فعال کنید. ویزارد قبل از اجرای دستورات، گزینه‌ها و برنامهٔ تغییرات را نشان می‌دهد.

## ۱. نصب پیش‌نیازها

به Linux، Python نسخهٔ ۳.۹ یا بالاتر، Kitty، Zsh و Fontconfig نیاز دارید. برای ساخت فونت ترکیبی، FontTools و برای نمایش صحیح متن‌های فارسی با `fa-view`، ابزار `pango-view` نیز لازم است.

| توزیع | نصب برنامه‌های اصلی و ابزارهای اختیاری |
| --- | --- |
| Debian و Ubuntu و Mint | `sudo apt install kitty zsh fontconfig python3 python3-fonttools pango1.0-tools` |
| Fedora | `sudo dnf install kitty zsh fontconfig python3 python3-fonttools pango` |
| Arch و Manjaro | `sudo pacman -S --needed kitty zsh fontconfig python python-fonttools pango` |
| openSUSE | `sudo zypper install kitty zsh fontconfig python3` |
| Alpine | `sudo apk add kitty zsh fontconfig python3` |
| Void | `sudo xbps-install -S kitty zsh fontconfig python3` |

نام بسته‌ها و موجود بودن آن‌ها به نسخه و مخازن توزیع بستگی دارد. برای openSUSE، Alpine و Void ابزارهای اختیاری FontTools و Pango را در مدیر بستهٔ توزیع جست‌وجو کنید. در Gentoo، NixOS و توزیع‌های دیگر نیز همین برنامه‌ها را از روش معمول مدیریت بستهٔ سیستم نصب کنید. ویزارد برای مدیر بستهٔ ناشناخته راهنمای نصب دستی ارائه می‌دهد.

### نصب فونت‌ها

۱. از منابع رسمی [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts/releases) و [Vazirmatn](https://github.com/rastikerdar/vazirmatn/releases) فایل‌های فونت موردنیاز را دریافت کنید.
۲. فایل‌های TTF را در مسیر `~/.local/share/fonts/` (یا مسیر فونت‌های XDG کاربر خود) قرار دهید.
۳. کش فونت‌ها را به‌روز کنید.

```bash
fc-cache -f
fc-match 'JetBrainsMono Nerd Font'
fc-match 'Vazirmatn'
```

خروجی باید نام فونت درخواستی را نشان دهد. برای تولید فونت ترکیبی، به چهار فایل TTF لاتین Regular، Bold، Italic و BoldItalic و فایل متغیر `Vazirmatn[wght].ttf` نیاز دارید.

## ۲. دریافت و اجرای ابزار

اگر Git نصب است:

```bash
git clone https://github.com/AwraEsh/kitty-persian-toolkit.git
cd kitty-persian-toolkit
./kitty-fa doctor
./kitty-fa wizard
```

می‌توانید فایل ZIP را از صفحهٔ Release بگیرید، از حالت فشرده خارج کنید و همین دستورات را در پوشهٔ استخراج‌شده اجرا کنید.

## ۳. ویزارد تعاملی

![پیش‌نمایش ویزارد](screenshots/wizard.png)

با دستور زیر، ویزارد را بدون اعمال تنظیمات یا نصب بسته‌ها امتحان کنید.

```bash
./kitty-fa wizard --dry-run
```

برای اجرای واقعی:

```bash
./kitty-fa wizard
```

رنگ‌بندی ویزارد متناسب با قابلیت ترمینال به‌صورت خودکار فعال می‌شود. برای فعال‌کردن صریح رنگ یا استفاده از خروجی ساده:

```bash
./kitty-fa wizard --color always
./kitty-fa wizard --color never
```

ویزارد نام توزیع، محیط دسکتاپ، نسخهٔ Python، نسخهٔ Kitty و وضعیت دسترسی به نمایشگر Pango را بررسی می‌کند.

- گزینهٔ **Full setup** برای تنظیم کامل فارسی، تم و انتخاب اختیاری ترمینال پیش‌فرض است.
- **Persian font and Zsh settings only** فقط تنظیمات فارسی را اعمال می‌کند.
- **Appearance and cursor effects only** به شما امکان تغییر تم و میزان انیمیشن را می‌دهد.
- **Make Kitty the default terminal** تنظیم پیش‌فرض کاربر را انجام می‌دهد. در سیستم‌های دارای `update-alternatives`، تنظیم سراسری با دسترسی مدیریتی هم قابل انتخاب است.
- **Run system and configuration diagnostics** ابزار تشخیص را اجرا می‌کند.
- **Remove managed settings** قابلیت‌های انتخابی نصب‌شده توسط ابزار را از تنظیمات Kitty و Zsh جدا می‌کند.

برای انتخاب گزینه، شمارهٔ آن را وارد کنید. Enter مقدار پیشنهادی داخل کروشه را انتخاب می‌کند. با وارد کردن `q` می‌توانید مرحلهٔ انتخاب را لغو کنید. ویزارد به زبان انگلیسی است تا حتی قبل از تنظیم فونت فارسی در ترمینال‌های دارای محدودیت راست‌به‌چپ خوانا باشد.

در مرحلهٔ **Review your setup** دستورها را بررسی کنید و برای اعمال تغییرات `y` بزنید. حالت پیش‌فرض انصراف است. اگر پیش‌نیاز اصلی نصب نشده باشد، ویزارد دستور مدیر بستهٔ شناخته‌شده را پیشنهاد می‌دهد. اجرای آن فقط با انتخاب خودتان انجام می‌شود و ممکن است به رمز مدیریتی در همان ترمینال نیاز داشته باشد. فونت‌ها به‌صورت جداگانه نصب می‌شوند.

### انتخاب روش تنظیم فونت فارسی

| گزینهٔ ویزارد | کاربرد |
| --- | --- |
| Use existing hybrid font, or map installed fonts | استفاده از فونت ترکیبی موجود یا نگاشت فونت‌های نصب‌شده |
| Map installed Latin and Vazirmatn font families | حفظ فونت لاتین انتخابی و نگاشت کدهای عربی و فارسی به وزیرمتن |
| Build a hybrid | ساخت خانوادهٔ JetVazir Terminal از فایل‌های فونت لاتین و وزیرمتن |

در حالت ساخت، ویزارد پوشهٔ فایل‌های لاتین، پیشوند نام چهار فایل و مسیر وزیرمتن متغیر را می‌پرسد. نام فایل‌ها باید به شکل `PREFIX-Regular.ttf`، `PREFIX-Bold.ttf`، `PREFIX-Italic.ttf` و `PREFIX-BoldItalic.ttf` باشند.

## ۴. اجرای مستقیم دستورات

اگر ترجیح می‌دهید تنظیمات را بدون پرسش مرحله‌ای اعمال کنید:

```bash
./kitty-fa setup --theme midnight
./kitty-fa setup --theme aurora --set-default
```

### تنظیم فارسی به‌تنهایی

```bash
./kitty-fa persian --method mapped --base-family 'JetBrainsMono Nerd Font' --font-size 12
```

اگر نسخهٔ عادی JetBrains Mono را نصب کرده‌اید، نام آن را جایگزین کنید.

```bash
./kitty-fa persian --method mapped --base-family 'JetBrains Mono'
```

### ساخت فونت ترکیبی

در این مثال مسیر فایل‌ها را مطابق محل نصب خود تغییر دهید.

```bash
./kitty-fa persian --method hybrid \
  --base-dir "$HOME/.local/share/fonts/JetBrainsMonoNerd" \
  --vazir "/usr/share/fonts/truetype/vazirmatn/Vazirmatn[wght].ttf"
```

اگر پیشوند فایل‌ها متفاوت است، از `--base-prefix` استفاده کنید. چهار فونت ترکیبی به‌صورت محلی تولید و با نام JetVazir Terminal ثبت می‌شوند. سازندهٔ فونت نگاشت کاراکترهای فارسی و اندازهٔ پیشروی گلیف‌های لاتین را بررسی می‌کند.

## ۵. تم و افکت‌ها

| Midnight | Aurora | Ember |
| --- | --- | --- |
| ![Midnight](screenshots/midnight.png) | ![Aurora](screenshots/aurora.png) | ![Ember](screenshots/ember.png) |
| سرمه‌ای و فیروزه‌ای | بنفش و یاسی | قهوه‌ای تیره و کهربایی |

```bash
./kitty-fa appearance midnight
./kitty-fa appearance aurora --effects reduced
./kitty-fa appearance ember --effects off
```

- `theme` افکت‌های طراحی‌شده برای تم، شامل حرکت و چشمک‌زدن کرسر را فعال می‌کند.
- `reduced` حرکت دنباله‌دار کرسر و افکت زنگ را خاموش می‌کند و چشمک ساده دارد.
- `off` کرسر ثابت استفاده می‌کند.
- Kitty نسخهٔ ۰.۴۱ به بالا برای اجرای کامل انیمیشن‌ها پیشنهاد می‌شود. در نسخه‌های قدیمی‌تر ابزار تنظیمات انیمیشن جدید را حذف می‌کند.

برای مشاهدهٔ تغییرات، Kitty را دوباره باز کنید یا Ctrl+Shift+F5 بزنید. تنظیمات جدید Zsh در یک شل تازه بارگذاری می‌شوند.

## ۶. فارسی و انگلیسی هم‌زمان

Kitty از راست‌به‌چپ کامل در زمان تایپ پشتیبانی نمی‌کند. ممکن است ترتیب جمله یا اتصال حروف در ورودی زنده همچنان مشکل داشته باشد. [مستندات رسمی Kitty](https://sw.kovidgoyal.net/kitty/conf/) این محدودیت را شرح می‌دهد.

برای مشاهدهٔ خوانای متن فارسی و انگلیسی، `fa-view` از موتور چیدمان متن Pango استفاده می‌کند و خروجی را به‌صورت تصویر داخل Kitty نمایش می‌دهد.

```bash
printf '%s\n' 'سلام دنیا، امروز برای برنامه‌نویسی آماده‌ایم.' 'Hello World — سلام دنیا — version 1.4.8' | fa-view
fa-view notes.txt
fa-view notes.txt --png notes.png
```

![نمایش ترکیبی فارسی و انگلیسی با Midnight](screenshots/combined.png)

اگر فرمان در PATH وجود ندارد، آن را با `~/.local/bin/fa-view` اجرا کنید. خروجی PNG خارج از Kitty نیز قابل ذخیره است.

## ۷. ترمینال پیش‌فرض

```bash
./kitty-fa default
```

این دستور ترجیحات XDG کاربر و تنظیم GNOME را در صورت موجود بودن تغییر می‌دهد.

در Debian و سیستم‌های دارای alternative ثبت‌شده برای Kitty، می‌توانید با دسترسی مدیریتی تنظیم سراسری را انجام دهید:

```bash
./kitty-fa default --system
```

در محیط‌های دسکتاپی که روش دیگری برای انتخاب برنامهٔ پیش‌فرض دارند، Kitty را از بخش Default Applications یا Preferred Applications انتخاب کنید.

## ۸. عیب‌یابی

```bash
./kitty-fa doctor
```

| مشکل | راه حل |
| --- | --- |
| برنامهٔ اصلی نصب نشده | پیشنهاد ویزارد را بررسی کنید و بستهٔ مورد نیاز را نصب کنید. |
| Missing font families | فونت‌ها را نصب کنید و `fc-cache -f` بزنید. سپس `doctor` را اجرا کنید. |
| Missing base font styles | مسیر پوشه و نام چهار فایل TTF را بررسی کنید. |
| FontTools نصب نشده | بستهٔ FontTools را نصب کنید یا موقتاً از روش mapped استفاده کنید. |
| Locale UTF-8 نیست | Locale UTF-8 مناسب توزیع را تنظیم کنید. ابزار در Zsh ابتدا C.UTF-8 و سپس en_US.UTF-8 را امتحان می‌کند. |
| کرسر دنباله‌دار حرکت نمی‌کند | نسخهٔ Kitty و گزینهٔ Effects را بررسی کنید. |
| pango-view پیدا نشد | بستهٔ CLI مربوط به Pango را نصب کنید. |
| کلمات فارسی در تایپ جابه‌جا هستند | برای نمایش متن کامل از fa-view و برای نوشتن طولانی از ویرایشگر دارای پشتیبانی راست‌به‌چپ استفاده کنید. |
| تنظیم ترمینال پیش‌فرض سراسری خطا دارد | دسترسی مدیریتی و ثبت بودن Kitty در alternative یا تنظیمات دسکتاپ را بررسی کنید. |
| مرحله‌ای از ویزارد شکست خورد | متن خطا را بخوانید، doctor را اجرا کنید و مرحلهٔ ناموفق را پس از رفع پیش‌نیاز دوباره اجرا کنید. مراحل موفق قبلی ممکن است اعمال شده باشند. |

برای گزارش مشکل، خروجی doctor، نسخهٔ توزیع و نسخهٔ Kitty را به گزارش GitHub اضافه کنید. پیش از ارسال، اطلاعات شخصی احتمالی موجود در مسیرها را حذف کنید.

## ۹. پشتیبان‌گیری و بازگردانی

ابزار برای تنظیمات Kitty و Zsh از بلوک‌های مدیریت‌شده استفاده می‌کند. پیش از تغییر فایل‌های موجود، نسخهٔ پشتیبان در مسیر زیر ذخیره می‌شود.

```text
~/.local/state/kitty-fa/backups/
```

اگر `XDG_STATE_HOME` را تنظیم کرده باشید، پشتیبان‌ها زیر همان مسیر قرار می‌گیرند.

```bash
./kitty-fa remove appearance
./kitty-fa remove persian
./kitty-fa remove all
```

دستور remove پیوند تنظیمات مدیریت‌شده را حذف می‌کند. فونت‌های تولیدشده و ابزار نمایشگر اختیاری در سیستم باقی می‌مانند. برای بازگرداندن دقیق یک فایل قدیمی، نسخهٔ پشتیبان مناسب را بررسی و جایگزین کنید.

## ۱۰. سازگاری و آزمون‌ها

رابط ویزارد فقط از کتابخانهٔ استاندارد Python استفاده می‌کند و به ابزارهای گرافیکی یا کتابخانه‌های رابط کاربری جداگانه نیاز ندارد. مسیرهای XDG، `KITTY_CONFIG_DIRECTORY` و متغیر صادرشدهٔ `ZDOTDIR` رعایت می‌شوند.

آزمون‌های خودکار نصب، حذف، لغو، پیش‌نمایش و سازگاری نسخه‌ها در GitHub اجرا می‌شوند. بررسی بصری تم‌ها و نمایش فونت فارسی روی Debian 13 انجام شده است. نام بسته‌ها و نحوهٔ انتخاب ترمینال پیش‌فرض در دیگر توزیع‌ها ممکن است متفاوت باشد.

برای بررسی وضعیت هر نسخه، [صفحهٔ GitHub Actions](https://github.com/AwraEsh/kitty-persian-toolkit/actions) و [Releaseها](https://github.com/AwraEsh/kitty-persian-toolkit/releases) را ببینید.
