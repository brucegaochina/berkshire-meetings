"""Build the GitHub Pages site from ../BRK_Annual_Meetings_EN.

Outputs index.html (the report), transcripts/<year>.html and transcripts/md/<year>.md.
"""
import glob
import html
import os
import re
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BRK_Annual_Meetings_EN")
OUT = os.path.dirname(os.path.abspath(__file__))
REPORT = "巴菲特芒格投资理念分析报告.html"

EXTERNAL = {
    "1985": ("Kingswell 重建稿", "https://www.kingswell.io/p/rediscovering-berkshire-hathaways"),
    "1986": ("Kingswell 重建稿", "https://www.kingswell.io/p/piecing-together-berkshire-hathaways"),
    "1987": ("Kingswell 重建稿", "https://www.kingswell.io/p/piecing-together-berkshire-hathaways-8d8"),
    "1988": ("Kingswell 重建稿", "https://www.kingswell.io/p/piecing-together-berkshire-hathaways-8b8"),
    "1989": ("OID 会议笔记扫描件", "https://theoraclesclassroom.com/wp-content/uploads/2024/12/1989-23-Jun-IV-2.pdf"),
    "1991": ("OID 会议笔记扫描件", "https://theoraclesclassroom.com/wp-content/uploads/2020/10/OID-Berkshire-1991-Meeting.pdf"),
    "1992": ("OID 会议笔记扫描件", "https://theoraclesclassroom.com/wp-content/uploads/2020/10/OID-Berkshire-1992-Meeting.pdf"),
    "1993": ("摘录（GuruFocus）", "https://www.gurufocus.com/news/651432/buffett-and-munger-on-discount-rates-and-how-they-read-annual-reports-"),
}

PAGE_CSS = """
body{margin:0;background:#fafaf7;color:#1f2328;font:16px/1.75 -apple-system,"PingFang SC","Microsoft YaHei",Georgia,serif}
.wrap{max-width:820px;margin:0 auto;padding:28px 22px 80px}
.bar{position:sticky;top:0;background:#fafaf7ee;border-bottom:1px solid #e5e7eb;padding:10px 0;margin-bottom:18px;font-size:14px}
.bar a{color:#7a1f2b;text-decoration:none;margin-right:16px}
h1{font-size:28px;line-height:1.3} h2{font-size:22px;margin-top:40px;border-bottom:2px solid #7a1f2b;padding-bottom:4px}
h3{font-size:18px;margin-top:28px} a{color:#7a1f2b}
p{margin:0 0 12px} blockquote{margin:10px 0;padding:6px 14px;border-left:3px solid #ccc;background:#f3f3ef}
.note{color:#636c76;font-size:14px}
"""


COUNTER_URL = "https://abacus.jasoncameron.dev"
COUNTER_KEY = "brucegaochina-berkshire-meetings/index"

# Opening the file locally only reads the count, so local previews don't inflate it.
VIEW_COUNTER = f"""<p class="views" id="views" hidden>本报告已被浏览 <strong id="view-count">…</strong> 次</p>
<style>.views{{color:var(--muted);font-size:14px;margin:-12px 0 20px}}.views strong{{color:var(--accent)}}</style>
<script>
(function () {{
  var action = location.protocol === "file:" ? "get" : "hit";
  fetch("{COUNTER_URL}/" + action + "/{COUNTER_KEY}")
    .then(function (r) {{ return r.ok ? r.json() : Promise.reject(r.status); }})
    .then(function (d) {{
      if (typeof d.value !== "number") return;
      document.getElementById("view-count").textContent = d.value.toLocaleString("zh-CN");
      document.getElementById("views").hidden = false;
    }})
    .catch(function () {{}});
}})();
</script>"""


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)

    def link(m):
        label, url = m.group(1), m.group(2)
        if url.startswith("http"):
            return f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{label}</a>'
        return label

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)


def md_to_html(md):
    out, para, in_list = [], [], False

    def flush():
        nonlocal para
        if para:
            out.append("<p>" + "<br>".join(inline(x) for x in para) + "</p>")
            para = []

    for raw in md.split("\n"):
        line = raw.rstrip().replace("\\.", ".")
        if not line.strip() or line.strip() == "---":
            flush()
            if in_list:
                out.append("</ul>")
                in_list = False
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            flush()
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
            continue
        if re.match(r"^\s*[-*]\s+", line):
            flush()
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append("<li>" + inline(re.sub(r"^\s*[-*]\s+", "", line)) + "</li>")
            continue
        if line.startswith(">"):
            flush()
            out.append("<blockquote>" + inline(line.lstrip("> ")) + "</blockquote>")
            continue
        para.append(line.strip())
    flush()
    if in_list:
        out.append("</ul>")
    return "\n".join(out)


def build():
    tdir = os.path.join(OUT, "transcripts")
    mdir = os.path.join(tdir, "md")
    os.makedirs(mdir, exist_ok=True)
    files = sorted(glob.glob(os.path.join(SRC, "*_Annual_Meeting.md")))
    years = [os.path.basename(f)[:4] for f in files if int(os.path.basename(f)[:4]) >= 1994]
    for i, y in enumerate(years):
        src = os.path.join(SRC, f"{y}_Annual_Meeting.md")
        md = open(src, encoding="utf-8").read()
        md = re.sub(r"\A\s*# [^\n]*\n", "", md)
        shutil.copy(src, os.path.join(mdir, f"{y}.md"))
        prev_link = f'<a href="{years[i-1]}.html">← {years[i-1]}</a>' if i > 0 else ""
        next_link = f'<a href="{years[i+1]}.html">{years[i+1]} →</a>' if i + 1 < len(years) else ""
        page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{y} Berkshire Hathaway Annual Meeting Transcript</title><style>{PAGE_CSS}</style></head>
<body><div class="wrap">
<div class="bar"><a href="../index.html">↩ 返回报告</a><a href="../index.html#sources">年份索引</a>{prev_link}{next_link}<a href="md/{y}.md">Markdown 原文</a></div>
<h1>{y} Berkshire Hathaway Annual Meeting</h1>
<p class="note">Transcript for personal study. Copyright belongs to Berkshire Hathaway, CNBC and the respective transcribers. Verify quotes against the
<a href="https://buffett.cnbc.com/annual-meetings/" target="_blank" rel="noopener">CNBC Warren Buffett Archive</a> video.</p>
{md_to_html(md)}
</div></body></html>"""
        open(os.path.join(tdir, f"{y}.html"), "w", encoding="utf-8").write(page)

    report = open(os.path.join(SRC, REPORT), encoding="utf-8").read()

    def fix_href(m):
        href = m.group(1)
        y = href[:4]
        if href.endswith(".md") and y.isdigit():
            if y in EXTERNAL:
                return f'href="{EXTERNAL[y][1]}" rel="noopener"'
            return f'href="transcripts/{y}.html"'
        if href == "README.md":
            return 'href="https://github.com/brucegaochina/berkshire-meetings#readme"'
        return m.group(0)

    report = re.sub(r'href="([^"#][^"]*)"', fix_href, report)
    for y, (label, _) in EXTERNAL.items():
        report = re.sub(rf'({y}<small>)[^<]*(</small>)', rf"\g<1>{label} ↗\g<2>", report)
    report = report.replace(
        "以下链接指向与本报告同一文件夹里的本地文件，会在新标签页中打开。",
        "1994–2026 年链接到本站的完整逐字稿；1985–1993 年没有逐字稿，链接到原始出处网站（标 ↗）。",
    )
    report = re.sub(r'<p class="note">提示：Chrome.*?</p>', "", report, flags=re.S)
    report = report.replace(
        "资料文件夹：BRK_Annual_Meetings_EN（同目录下各年份的 .md 文件）",
        '源代码与原文：<a href="https://github.com/brucegaochina/berkshire-meetings">github.com/brucegaochina/berkshire-meetings</a>',
    )
    report = report.replace("</header>", VIEW_COUNTER + "\n</header>", 1)
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(report)
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print(f"built {len(years)} transcript pages + index.html")


if __name__ == "__main__":
    build()
