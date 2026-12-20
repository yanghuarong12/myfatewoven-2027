#!/usr/bin/env python3
"""FateWoven 2027 文章自检脚本 —— 把"我读过了"换成可复跑的断言。

用法: python3 check.py
任一 FAIL 都会以非零码退出。检查项:
  1. 结构: 每篇 7 条编号小节 + 结尾段
  2. 中英对齐: 同一星座的日期集合必须完全一致
  3. 宫位对齐: 英/阿宫位计数必须一致
  4. 链接: 每篇恰好 1 条内链, 指向本星座本语言页面
  5. 免责声明: 每篇必须有
  6. 篇幅: 英文 >=800 词, 阿语 >=600 词
  7. 去重: 英文任意两篇不得有 12 词以上重复句
  8. 排版: 无双空格、括号配对
"""
import re, sys, glob, os
from collections import Counter

ROOT = os.path.dirname(os.path.abspath(__file__))
SIGNS = ["aries", "taurus", "gemini", "cancer", "leo", "virgo",
         "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces"]
EN_M = dict(zip("January February March April May June July August September October November December".split(), range(1, 13)))
AR_M = dict(zip("يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر".split(), range(1, 13)))
EN_ORD = dict(zip("first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth".split(), range(1, 13)))
AR_ORD = {"الأول": 1, "الثاني": 2, "الثالث": 3, "الرابع": 4, "الخامس": 5, "السادس": 6,
          "السابع": 7, "الثامن": 8, "التاسع": 9, "العاشر": 10, "الحادي عشر": 11, "الثاني عشر": 12}

fails = []
def check(cond, label):
    print(("  PASS  " if cond else "  FAIL  ") + label)
    if not cond:
        fails.append(label)

def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()

def en_dates(t):
    return Counter((int(d), EN_M[m]) for d, m in
                   re.findall(r"(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December)", t))

def ar_dates(t):
    pat = r"(\d{1,2})\s+(" + "|".join(AR_M) + ")"
    return Counter((int(d), AR_M[m]) for d, m in re.findall(pat, t))

EN_ORDS = "first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth"
AR_ORDS = "الثاني عشر|الحادي عشر|الأول|الثاني|الثالث|الرابع|الخامس|السادس|السابع|الثامن|التاسع|العاشر"


def _expand_lists_en(t):
    # "sixth, eighth, and fourth houses" -> "sixth house eighth house fourth house"
    return re.sub(r"\b(" + EN_ORDS + r"),\s*(" + EN_ORDS + r"),?\s*and\s+(" + EN_ORDS + r")\s+houses?",
                  lambda m: f"{m.group(1)} house {m.group(2)} house {m.group(3)} house", t, flags=re.I)


def _expand_lists_ar(t):
    # "البيوت السادس والثامن والرابع" -> "البيت السادس البيت الثامن البيت الرابع"
    return re.sub(r"البيوت\s+(" + AR_ORDS + r")\s+و(" + AR_ORDS + r")\s+و(" + AR_ORDS + r")",
                  lambda m: f"البيت {m.group(1)} البيت {m.group(2)} البيت {m.group(3)}", t)


def en_houses(t):
    t = _expand_lists_en(t)
    return Counter(EN_ORD[m.lower()] for m in re.findall(r"\b(" + EN_ORDS + r")\s+houses?\b", t, re.I))


def ar_houses(t):
    t = _expand_lists_ar(t)
    return Counter(AR_ORD[m] for m in
                   re.findall(r"(?:البيت|بيتك|بيوتك|البيوت)\s+((?:" + AR_ORDS + r"))", t))


print("== 结构与对齐 ==")
for s in SIGNS:
    e, a = read(f"en/{s}-2027.md"), read(f"ar/{s}-2027.md")
    n_e = len(re.findall(r"^## \d\.", e, re.M))
    n_a = len(re.findall(r"^## \d\.", a, re.M))
    check(n_e == 7 and n_a == 7, f"{s}: 7 条小节 (EN={n_e}, AR={n_a})")
    de, da = en_dates(e), ar_dates(a)
    diff = (de - da) + (da - de)
    check(not diff, f"{s}: 中英日期一致 ({sum(de.values())} 处) 差异={dict(diff)}")
    he, ha = en_houses(e), ar_houses(a)
    hd = (he - ha) + (ha - he)
    check(not hd, f"{s}: 宫位计数一致 EN={dict(sorted(he.items()))} AR={dict(sorted(ha.items()))} 差异={dict(hd)}")

print("== 链接 ==")
for s in SIGNS:
    for lang, tpl in (("en", f"https://myfatewoven.com/horoscope/{s}"),
                      ("ar", f"https://myfatewoven.com/horoscope/ar/{s}")):
        t = read(f"{lang}/{s}-2027.md")
        links = re.findall(r"https://myfatewoven\.com[^\)\s]*", t)
        check(links == [tpl], f"{lang}/{s}: 唯一内链 = {tpl} (实际 {links})")

print("== 免责声明与篇幅 ==")
for s in SIGNS:
    e, a = read(f"en/{s}-2027.md"), read(f"ar/{s}-2027.md")
    check("Not medical, legal, or financial advice" in e, f"en/{s}: 免责声明")
    check("نصيحة طبية" in a, f"ar/{s}: 免责声明")
    check(len(e.split()) >= 800, f"en/{s}: 词数 {len(e.split())} >= 800")
    check(len(a.split()) >= 600, f"ar/{s}: 词数 {len(a.split())} >= 600")

print("== 跨篇重复 ==")
sents, dup = Counter(), []
for f in glob.glob(os.path.join(ROOT, "en/*.md")):
    for x in re.split(r"(?<=[.!?])\s+", read(os.path.relpath(f, ROOT))):
        if len(x.split()) >= 12:
            sents[x.strip()] += 1
dup = [x for x, c in sents.items() if c > 1]
check(not dup, f"英文 12 词以上重复句 {len(dup)} 条")

print("== 排版 ==")
for f in sorted(glob.glob(os.path.join(ROOT, "en/*.md")) + glob.glob(os.path.join(ROOT, "ar/*.md"))):
    t = read(os.path.relpath(f, ROOT))
    rel = os.path.relpath(f, ROOT)
    check("  " not in t, f"{rel}: 无连续空格")
    check(t.count("(") == t.count(")") and t.count("[") == t.count("]"), f"{rel}: 括号配对")

print()
print(f"结果: {'全部通过' if not fails else str(len(fails)) + ' 项失败'}")
sys.exit(1 if fails else 0)
