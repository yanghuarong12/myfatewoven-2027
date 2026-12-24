#!/usr/bin/env python3
"""把 github-2027 下的 Markdown 文章编译成可直接托管的静态页面。

输出: index.html, en/<sign>.html, ar/<sign>.html
每页带 title / meta description / canonical / hreflang 互指 / 结构化数据,
阿语页 dir="rtl" 且使用阿拉伯语系字体栈。
"""
import os, re, markdown, json

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://yanghuarong12.github.io/myfatewoven-2027"
APP = "https://myfatewoven.com"
SIGNS = [("aries", "Aries", "الحمل"), ("taurus", "Taurus", "الثور"),
         ("gemini", "Gemini", "الجوزاء"), ("cancer", "Cancer", "السرطان"),
         ("leo", "Leo", "الأسد"), ("virgo", "Virgo", "العذراء"),
         ("libra", "Libra", "الميزان"), ("scorpio", "Scorpio", "العقرب"),
         ("sagittarius", "Sagittarius", "القوس"), ("capricorn", "Capricorn", "الجدي"),
         ("aquarius", "Aquarius", "الدلو"), ("pisces", "Pisces", "الحوت")]

DESC = {
    "aries": "2027 brings Saturn and Neptune into Aries. Seven things not to do, tied to the real transits and dates.",
    "taurus": "Uranus in your money house, Chiron into Taurus, Jupiter in your fourth. Seven things not to do in 2027.",
    "leo": "Jupiter in Leo, a total solar eclipse in your sign. Seven things not to do in 2027.",
    "scorpio": "Saturn in the sixth, Uranus in the eighth, Pluto in the fourth. A foundations year — seven things not to do.",
    "gemini": "Uranus in Gemini, Jupiter moving from your third house into your fourth. Seven things not to do in 2027.",
    "cancer": "Jupiter in your money house, Saturn at the top of your chart, Mars retrograde in Q1. Seven things not to do.",
    "virgo": "Mars retrograde in your sign, an eclipse in Virgo, then Jupiter arrives on 26 July. Seven things not to do.",
    "libra": "Saturn in your seventh house all year, and Jupiter retreating into your twelfth. Seven things not to do.",
    "sagittarius": "Jupiter in your ninth house, then your tenth. Saturn charges rent on luck. Seven things not to do.",
    "capricorn": "Saturn in your fourth house, eclipses in your second, Jupiter in your eighth. Seven things not to do.",
    "aquarius": "Pluto in Aquarius and two eclipses on your first-house axis. Seven things not to do in 2027.",
    "pisces": "Saturn in your money house, Mercury retrograde in your sign in February. Seven things not to do.",
}
DESC_AR = {
    "aries": "زحل ونبتون في برج الحمل خلال 2027. سبعة أشياء لا يجب أن تفعلها، مرتبطة بعبورات وتواريخ حقيقية.",
    "taurus": "أورانوس في بيت المال، وكيرون يدخل الثور، والمشتري في البيت الرابع. سبعة أشياء لا يجب أن تفعلها في 2027.",
    "leo": "المشتري في الأسد وكسوف شمسي كلي في برجك. سبعة أشياء لا يجب أن تفعلها في 2027.",
    "scorpio": "زحل في السادس وأورانوس في الثامن وبلوتو في الرابع. سنة أساسات: سبعة أشياء لا يجب أن تفعلها.",
    "gemini": "أورانوس في الجوزاء، والمشتري من البيت الثالث إلى الرابع. سبعة أشياء لا يجب أن تفعلها في 2027.",
    "cancer": "المشتري في بيت المال، وزحل في أعلى الخريطة، والمريخ متراجع في الربع الأول. سبعة أشياء لا يجب أن تفعلها.",
    "virgo": "المريخ متراجع في برجك، وخسوف في العذراء، ثم يصل المشتري في 26 يوليو. سبعة أشياء لا يجب أن تفعلها.",
    "libra": "زحل في البيت السابع طوال السنة، والمشتري ينسحب إلى الثاني عشر. سبعة أشياء لا يجب أن تفعلها.",
    "sagittarius": "المشتري في البيت التاسع ثم العاشر، وزحل يفرض إيجارًا على الحظ. سبعة أشياء لا يجب أن تفعلها.",
    "capricorn": "زحل في البيت الرابع، وخسوفان في الثاني، والمشتري في الثامن. سبعة أشياء لا يجب أن تفعلها.",
    "aquarius": "بلوتو في الدلو وخسوفان على محور البيت الأول. سبعة أشياء لا يجب أن تفعلها في 2027.",
    "pisces": "زحل في بيت المال، وعطارد متراجع في برجك في فبراير. سبعة أشياء لا يجب أن تفعلها.",
}

CSS = """
:root{--ink:#1b1a17;--muted:#6b6760;--line:#e2ddd3;--bg:#fbf9f4;--accent:#8a6a3b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:17px/1.75 -apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
.wrap{max-width:720px;margin:0 auto;padding:48px 22px 72px}
header.site{border-bottom:1px solid var(--line);padding-bottom:18px;margin-bottom:32px;
 display:flex;justify-content:space-between;align-items:baseline;gap:16px;flex-wrap:wrap}
header.site a{color:var(--ink);text-decoration:none;font-weight:600;letter-spacing:.01em}
header.site .langs a{font-weight:400;color:var(--muted);margin-inline-start:14px;font-size:15px}
h1{font-size:31px;line-height:1.3;margin:0 0 8px;letter-spacing:-.01em}
h2{font-size:20px;margin:38px 0 10px;line-height:1.4}
p{margin:0 0 18px}
a{color:var(--accent)}
.lede{color:var(--muted);font-size:15px;margin-bottom:26px}
footer{border-top:1px solid var(--line);margin-top:48px;padding-top:20px;
 color:var(--muted);font-size:14px}
footer a{color:var(--muted)}
ul.index{list-style:none;padding:0;margin:26px 0 0}
ul.index li{padding:14px 0;border-bottom:1px solid var(--line);display:flex;
 justify-content:space-between;gap:18px;flex-wrap:wrap}
ul.index .n{color:var(--muted);font-size:14px}
[dir="rtl"] body,[dir="rtl"]{font-family:"Segoe UI","Noto Naskh Arabic","Amiri",Tahoma,Arial,sans-serif}
[dir="rtl"] h1,[dir="rtl"] h2{letter-spacing:0}
.updated{color:var(--muted);font-size:14px}
"""

def page(title, desc, canonical, alternates, body, lang="en", extra_head=""):
    alt = "\n".join(f'<link rel="alternate" hreflang="{h}" href="{u}" />' for h, u in alternates)
    return f"""<!doctype html>
<html lang="{lang}"{' dir="rtl"' if lang == 'ar' else ''}>
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{title}</title>
<meta name="description" content="{desc}" />
<link rel="canonical" href="{canonical}" />
{alt}
<meta property="og:type" content="article" />
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{desc}" />
<meta property="og:url" content="{canonical}" />
<style>{CSS}</style>
{extra_head}
</head>
<body>
<div class="wrap">
{body}
</div>
</body>
</html>
"""

def header(lang, home):
    if lang == "ar":
        langs = f'<span class="langs"><a href="{home}">الرئيسية</a></span>'
        brand = '<a href="' + home + '">FateWoven · أبراج 2027</a>'
    else:
        langs = f'<span class="langs"><a href="{home}">Home</a></span>'
        brand = '<a href="' + home + '">FateWoven · 2027 by Sign</a>'
    return f'<header class="site">{brand}{langs}</header>'

def footer(lang, with_disclaimer=True):
    if lang == "ar":
        first = '<p>للتأمل والترفيه فقط. لا تُعد نصيحة طبية أو قانونية أو مالية.</p>' if with_disclaimer else ''
        return (f'<footer>{first}'
                f'<p>تطبيق مجاني للبطاقة اليومية والأبراج: <a href="{APP}">myfatewoven.com</a></p></footer>')
    first = '<p>For reflection and entertainment. Not medical, legal, or financial advice.</p>' if with_disclaimer else ''
    return (f'<footer>{first}'
            f'<p>Free daily card and horoscope app: <a href="{APP}">myfatewoven.com</a></p></footer>')

def strip_md_link_footer(md):
    # 文末那条指向 myfatewoven.com/horoscope/... 的内链在网页里换成按钮式调用
    return md

def convert(md_text, lang, sign, home):
    html = markdown.markdown(md_text, extensions=["extra"])
    # 把指向站内 .md 的相对链接改成同级 .html（首页用）
    html = re.sub(r'href="[^"]*?([a-z]+)-2027\.md"', r'href="\1.html"', html)
    return html

def build_article(sign, en_name, ar_name, lang):
    src = os.path.join(ROOT, lang, f"{sign}-2027.md")
    md = open(src, encoding="utf-8").read()
    html = markdown.markdown(md, extensions=["extra"])
    # 正文里的绝对链接保持；无相对 md 链接需要改
    CANON_MAIN = "https://myfatewoven.com"
    canonical = f"{CANON_MAIN}/horoscope/{sign}/2027" if lang == "en" else f"{CANON_MAIN}/horoscope/ar/{sign}/2027"
    en_url = f"{CANON_MAIN}/horoscope/{sign}/2027"
    ar_url = f"{CANON_MAIN}/horoscope/ar/{sign}/2027"
    alts = [("en", en_url), ("ar", ar_url), ("x-default", en_url)]
    if lang == "en":
        title = f"{en_name} in 2027: 7 Things You Should Not Do"
        desc = DESC[sign]
        other = f'<p class="updated"><a href="../ar/{sign}.html" lang="ar"><bdi>اقرأ بالعربية</bdi> (Arabic)</a></p>'
        back = '<p class="updated"><a href="../index.html">All signs</a></p>'
        body = header("en", "../index.html") + html + other + back + footer("en", False)
    else:
        title = f"برج {ar_name} في 2027: سبعة أشياء لا يجب أن تفعلها"
        desc = DESC_AR[sign]
        other = f'<p class="updated"><a href="../en/{sign}.html" lang="en"><bdi>Read in English</bdi></a></p>'
        back = '<p class="updated"><a href="../index.html"><bdi>كل الأبراج</bdi></a></p>'
        body = header("ar", "../index.html") + html + other + back + footer("ar", False)
    out = os.path.join(ROOT, lang, f"{sign}.html")
    open(out, "w", encoding="utf-8").write(page(title, desc, canonical, alts, body, lang))
    return out

def build_index():
    rows_en = "\n".join(
        f'<li><a href="en/{s}.html">{n} in 2027</a><span class="n">English</span></li>' for s, n, _ in SIGNS)
    rows_ar = "\n".join(
        f'<li><span dir="rtl"><a href="ar/{s}.html">برج {a} في 2027</a></span><span class="n">العربية</span></li>'
        for s, _, a in SIGNS)
    body = f"""{header('en', 'index.html')}
<h1>2027 by zodiac sign</h1>
<p class="lede">What the year's transits actually ask of you — and seven things worth not doing.
Written against the real 2027 sky: Saturn in Aries, Neptune in Aries, Uranus in Gemini,
Pluto in Aquarius, Jupiter from Leo into Virgo on 26 July, Mars retrograde from 10 January
to 1 April, and the five eclipses of 2027.</p>
<p class="lede">All twelve signs, in English and Arabic — each page built on the same set of 2027 transits.</p>
<h2>English</h2>
<ul class="index">{rows_en}</ul>
<h2>العربية</h2>
<ul class="index">{rows_ar}</ul>
{footer('en')}"""
    title = "2027 Horoscope by Sign — FateWoven"
    desc = "Plain-language 2027 guides for all twelve zodiac signs, in English and Arabic, built on the real 2027 transits."
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(
        page(title, desc, f"{SITE}/", [("en", f"{SITE}/"), ("ar", f"{SITE}/")], body))
    return os.path.join(ROOT, "index.html")


def build_sitemap():
    from datetime import date
    today = "2026-12-21"
    rows = [f"<url><loc>{SITE}/</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq></url>"]
    for s, n, a in SIGNS:
        en_url = f"{SITE}/en/{s}.html"
        ar_url = f"{SITE}/ar/{s}.html"
        alts = (f'<xhtml:link rel="alternate" hreflang="en" href="{en_url}"/>'
                f'<xhtml:link rel="alternate" hreflang="ar" href="{ar_url}"/>'
                f'<xhtml:link rel="alternate" hreflang="x-default" href="{en_url}"/>')
        rows.append(f"<url><loc>{en_url}</loc><lastmod>{today}</lastmod>{alts}</url>")
        rows.append(f"<url><loc>{ar_url}</loc><lastmod>{today}</lastmod>{alts}</url>")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml">' + "".join(rows) + "</urlset>")
    out = os.path.join(ROOT, "sitemap.xml")
    open(out, "w", encoding="utf-8").write(xml)
    return out

if __name__ == "__main__":
    for s, n, a in SIGNS:
        for lang in ("en", "ar"):
            print("built", build_article(s, n, a, lang))
    print("built", build_index())
    print("built", build_sitemap())
