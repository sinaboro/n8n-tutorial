"""교안.md 하나로 PDF 와 복사용 값 파일을 만든다.

실행: pip install markdown pymupdf  →  python tools/build.py
PDF 인쇄에는 Edge(윈도우 기본 설치)를 쓴다.
"""
import re
import subprocess
import tempfile
from pathlib import Path

import fitz
import markdown

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PDF = ROOT / "n8n_첫걸음_교안.pdf"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
text = (DOCS / "교안.md").read_text(encoding="utf-8")


def copy_values():
    """본문의 text 상자를 절 제목과 함께 모아 복사용_값.txt 로 만든다."""
    out = ["n8n 첫걸음 - 복사용 값", "", "{{ }} 가 들어간 값은 칸에 = 를 먼저 친 다음 붙여넣으세요."]
    head = last = ""
    for m in re.finditer(r"^#{3,4} ([^\n]+)$|^```text\n(.*?)\n```", text, re.M | re.S):
        if m.group(1):
            head = m.group(1)
            continue
        if head.startswith("4-10"):  # 값이 아니라 AI 답 예시라서 뺀다
            continue
        if head != last:
            out += ["", f"[{head}]"]
            last = head
        out.append(m.group(2))
    # utf-8-sig : 메모장에서 한글이 깨지지 않게 한다
    (ROOT / "workflows" / "복사용_값.txt").write_text("\n".join(out) + "\n", encoding="utf-8-sig")


CSS = """
@page { size: A4; margin: 16mm 17mm 17mm; }
* { box-sizing: border-box; }
body { font: 10.5pt/1.7 'Malgun Gothic', sans-serif; color: #222; word-break: keep-all; overflow-wrap: anywhere; }
.cover { height: 255mm; break-after: page; display: flex; flex-direction: column; justify-content: center; }
.cover h1 { font-size: 44pt; margin: 0; color: #c2304b; line-height: 1.2; }
.cover p { font-size: 15pt; margin: 4mm 0; }
.cover small { font-size: 11pt; color: #555; }
.toc { break-after: page; } .toc ul { list-style: none; padding-left: 0; } .toc ul ul { padding-left: 7mm; }
.toc > .toc { columns: 2; } .toc > .toc > ul { margin: 0; }
.toc > .toc > ul > li { break-inside: avoid; margin-top: 3mm; font-weight: bold; } .toc ul ul li { font-weight: normal; line-height: 1.6; }
.toc a { color: #222; text-decoration: none; }
h2 { break-before: page; font-size: 20pt; color: #c2304b; border-bottom: 2px solid #c2304b; padding-bottom: 2mm; margin: 0 0 5mm; }
h2.first { break-before: auto; }
h3 { font-size: 13.5pt; margin: 7mm 0 2mm; } h4 { font-size: 11.5pt; margin: 5mm 0 2mm; color: #c2304b; }
h2, h3, h4, h3 + p, p:has(+ .step) { break-after: avoid; }
.step, tr, blockquote, li, pre { break-inside: avoid; }
img { display: block; width: 100%; max-height: 98mm; object-fit: contain; object-position: left; margin: 2mm 0; }
.step img { border: 1px solid #bbb; width: auto; max-width: 100%; }
p { margin: 2mm 0; } ol, ul { margin: 2mm 0; padding-left: 7mm; } li { margin: .8mm 0; }
code { font-family: D2Coding, Consolas, 'Malgun Gothic', monospace; background: #f0f1f3; padding: 0 1mm; font-size: 9.5pt; }
pre { background: #f0f1f3; border-left: 3px solid #888; padding: 2.5mm 4mm; white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.5; margin: 2.5mm 0; }
pre code { padding: 0; background: none; }
blockquote { margin: 3mm 0; padding: 2mm 4mm; background: #fff6e5; border-left: 3px solid #e69a17; }
blockquote.ok { background: #eaf6ec; border-color: #2f9247; } blockquote p { margin: 0; }
td { overflow-wrap: break-word; }
table { border-collapse: collapse; width: 100%; margin: 3mm 0; font-size: 9.8pt; line-height: 1.5; }
th, td { border: 1px solid #ccc; padding: 1.6mm 2.4mm; text-align: left; vertical-align: top; } th { background: #f5e3e6; }
"""


def build_html():
    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc"], extension_configs={"toc": {"toc_depth": "2-3"}})
    body = re.sub(r"^# .*?\n(?=## )", "", text, count=1, flags=re.S)
    body = re.sub(r"(?m)^(>.*)\n\n(?=>)", r"\1\n\n<!-- -->\n\n", body)  # 이어진 안내 상자가 하나로 합쳐지지 않게 한다
    html = md.convert(body)
    # 그림과 바로 뒤 번호 설명을 한 덩어리로 묶는다. 쪽이 바뀌어도 그림과 설명이 떨어지지 않는다
    html = re.sub(r"(<p><img[^>]*></p>)(\s*<ol>.*?</ol>)?", r'<div class="step">\1\2</div>', html, flags=re.S)
    html = re.sub(r"<blockquote>(?=\s*<p><strong>확인)", '<blockquote class="ok">', html)
    html = html.replace("<h2 ", '<h2 class="first" ', 1)
    cover = ("<div class='cover'><h1>n8n 첫걸음</h1><p>예제 3개로 배우는 업무 자동화</p>"
             "<small>n8n 3.6.4 · Docker · 화면을 보며 따라 하는 실습 교안<br>강사 김대철</small></div>")
    return (f"<!doctype html><html lang='ko'><meta charset='utf-8'><title>n8n 첫걸음</title><style>{CSS}</style>"
            f"<body>{cover}<div class='toc'><h2 class='first'>차례</h2>{md.toc}</div>{html}</body></html>")


def build_pdf():
    page = DOCS / "_print.html"  # 그림 상대 경로가 맞도록 docs 안에 잠깐 만든다
    page.write_text(build_html(), encoding="utf-8")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        raw = Path(tmp) / "raw.pdf"
        subprocess.run([EDGE, "--headless", "--disable-gpu", f"--user-data-dir={tmp}/edge", "--no-pdf-header-footer",
                        f"--print-to-pdf={raw}", page.as_uri()], check=True, timeout=180, capture_output=True)
        doc = fitz.open(raw)
        for i, p in enumerate(doc):  # 표지를 뺀 모든 쪽 아래에 쪽 번호를 찍는다
            if i:
                p.insert_text((p.rect.width / 2 - 6, p.rect.height - 22), str(i + 1), fontsize=9, color=(.4, .4, .4))
        doc.save(PDF, garbage=4, deflate=True)
        print(PDF.name, len(doc), "쪽", round(PDF.stat().st_size / 1e6, 1), "MB")
        doc.close()
    page.unlink()


copy_values()
build_pdf()
