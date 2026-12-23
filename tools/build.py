"""교안.md 하나로 PDF 와 복사용 값 파일을 만든다.

실행: pip install markdown pymupdf  →  python tools/build.py
PDF 인쇄에는 Edge(윈도우 기본 설치)를 쓴다.
"""
import re
import subprocess
import tempfile
import time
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
    head = last = num = ""
    for m in re.finditer(r"^#{3,4} ([^\n]+)$|^```text\n(.*?)\n```", text, re.M | re.S):
        if m.group(1):
            head = m.group(1)
            n = re.match(r"\d+-\d+", head)
            if m.group(0).startswith("### "):
                num = n.group() if n else ""
            elif num:  # 작은 제목에도 절 번호를 붙여 찾기 쉽게 한다
                head = f"{num} {head}"
            continue
        if m.group(2).startswith("첫째 답"):  # 값이 아니라 AI 답 예시라서 뺀다
            continue
        if head != last:
            out += ["", f"[{head}]"]
            last = head
        out.append(m.group(2))
    # utf-8-sig : 메모장에서 한글이 깨지지 않게 한다
    (ROOT / "workflows" / "복사용_값.txt").write_text("\n".join(out) + "\n", encoding="utf-8-sig")


TITLE = "n8n 첫걸음"
REPO = "github.com/sinaboro/n8n-tutorial"
NAVY, ACCENT = "#1f3a5f", "#ea4b71"  # 다른 교안과 같은 남색 + n8n 분홍

CSS = """
@page { size: A4; margin: 22mm 18mm 18mm;
  @top-right { content: "%(title)s 학습 교안"; } @bottom-left { content: "강사 김대철"; }
  @bottom-center { content: counter(page); } @bottom-right { content: "%(repo)s"; } }
@page cover { margin: 0; @top-left { content: none; } @top-right { content: none; }
  @bottom-left { content: none; } @bottom-center { content: none; } @bottom-right { content: none; } }
* { box-sizing: border-box; }
body { font: 10.2pt/1.62 'Malgun Gothic', sans-serif; color: #222; word-break: keep-all; overflow-wrap: anywhere; margin: 0;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
/* 표지: 위 58%%는 남색, 아래는 흰색. 치수는 기존 교안과 같다 */
.cover { page: cover; position: relative; width: 210mm; height: 296mm; overflow: hidden; }
.cover div { position: absolute; left: 19.4mm; white-space: nowrap; line-height: 1; }
.cover .band { left: 0; top: 0; width: 210mm; height: 172.3mm; background: %(navy)s; border-bottom: 2.1mm solid %(accent)s; }
.cover .badge { top: 61mm; width: 34mm; height: 9mm; border-radius: 1mm; background: #f0a500; color: #fff; font-weight: bold;
  font-size: 11pt; line-height: 9mm; text-align: center; }
.cover .title { top: 86mm; color: #fff; font-size: 40pt; font-weight: bold; }
.cover .sub { top: 107mm; color: #fff; font-size: 19pt; font-weight: bold; line-height: 10mm; }
.cover .info { top: 135.5mm; color: #d6e2f0; font-size: 11.5pt; line-height: 8mm; }
.cover .teacher { top: 222mm; color: %(navy)s; font-size: 15pt; font-weight: bold; }
.cover .env { top: 231.5mm; color: #374151; font-size: 10.5pt; line-height: 8mm; }
.cover .note { top: 264mm; color: #6b7280; font-size: 8.5pt; line-height: 6mm; }
h2 { font-size: 18pt; line-height: 1.3; color: #fff; background: %(navy)s; border-left: 2.1mm solid %(accent)s; border-radius: 1.4mm;
  padding: 4mm 5mm; margin: 0 0 6mm; }
h3 { font-size: 13.5pt; color: %(navy)s; margin: 7mm 0 2mm; } h4 { font-size: 11.3pt; margin: 5mm 0 2mm; color: #03588c; }
h2, h3, h4, h3 + p, p:has(+ .step) { break-after: avoid; }
.toc a { display: flex; break-inside: avoid; color: #374151; text-decoration: none; font-size: 9.6pt; line-height: 4.6mm; padding-left: 6mm; }
.toc a.ch { color: #111; font-weight: bold; font-size: 10.8pt; line-height: 5.4mm; padding: 0; margin-top: .9mm; }
.toc i { flex: 1; overflow: hidden; white-space: nowrap; direction: rtl; margin: 0 2mm; font-style: normal; letter-spacing: 1.2mm; height: 4mm; }
.step, tr, blockquote, li, pre { break-inside: avoid; }
img { display: block; width: auto; max-width: 100%%; max-height: 92mm; margin: 2mm 0; border: 1px solid #c9d3df; }
img[src*='e3_14'] { max-height: 52mm; }  /* 아래가 거의 빈 화면이라 작게 */
p { margin: 2mm 0; } ol, ul { margin: 2mm 0; padding-left: 7mm; } li { margin: .8mm 0; }
code { font-family: D2Coding, Consolas, 'Malgun Gothic', monospace; color: #c2185b; font-size: 9.5pt; }
pre { background: #f6f8fa; border-left: .8mm solid #03588c; padding: 2.5mm 4mm; white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.5; margin: 2.5mm 0; }
pre code { color: #222; }
blockquote { margin: 3mm 0; padding: 2mm 4mm; background: #fff7e8; border-left: 1mm solid #e8890c; }
blockquote.ok { background: #eaf6ec; border-color: #2f9247; } blockquote p { margin: 0; }
td { overflow-wrap: break-word; }
table { border-collapse: collapse; width: 100%%; margin: 3mm 0; font-size: 9.6pt; line-height: 1.5; }
th, td { border: 1px solid #c9d3df; padding: 1.6mm 2.4mm; text-align: left; vertical-align: top; }
th { background: %(navy)s; color: #fff; white-space: nowrap; } tr:nth-child(even) td { background: #f7f9fb; }
""" % {"title": TITLE, "repo": REPO, "navy": NAVY, "accent": ACCENT}
# 쪽 위아래에 들어가는 작은 글씨 모양
for box in ("top-left", "top-right", "bottom-left", "bottom-center", "bottom-right"):
    line = "border-bottom: 1px solid #d1d9e3; padding-bottom: 1mm; vertical-align: bottom; margin-bottom: 3mm;" if box[0] == "t" else \
           "border-top: 1px solid #d1d9e3; padding-top: 1mm; vertical-align: top; margin-top: 4mm;"
    CSS = CSS.replace(f"@{box} {{ content: \"", f"@{box} {{ font: 8pt 'Malgun Gothic'; color: #6b7280; {line} content: \"")\
             .replace(f"@{box} {{ content: counter", f"@{box} {{ font: 8pt 'Malgun Gothic'; color: #6b7280; {line} content: counter")

COVER = f"""<div class="cover"><div class="band"></div><div class="badge">학습 교안</div><div class="title">{TITLE}</div>
<div class="sub">예제 4개로 배우는 업무 자동화<br>날씨 알림 · 밸런스 게임 · AI 고민 상담소 · 취업 뉴스 비서</div>
<div class="info">n8n 3.6.4 · Docker · Open-Meteo API · Gmail · OpenAI / Ollama<br>약 5시간 30분 · 예제 4개 · 코딩을 몰라도 되는 실습 과정</div>
<div class="teacher">강사&nbsp; 김대철</div>
<div class="env">작성일&nbsp; 2026.12.23<br>실습 환경&nbsp; Windows + Docker Desktop + Chrome/Edge<br>실습 저장소&nbsp; https://{REPO}</div>
<div class="note">교안의 화면과 결과는 실제로 실행해 얻은 것입니다. 날씨 · 시각 · AI 답장은<br>실행할 때마다 달라질 수 있으니, 내 화면과 조금 달라도 걱정하지 마세요.</div></div>"""


def build_html(pages=None):
    """pages: 제목 id → 쪽 번호. 첫 번째 인쇄에서는 아직 몰라서 비워 둔다."""
    pages = pages or {}
    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc"], extension_configs={"toc": {"toc_depth": "2-3"}})
    body = re.sub(r"^# .*?\n(?=## )", "", text, count=1, flags=re.S)
    body = re.sub(r"(?m)^(>.*)\n\n(?=>)", r"\1\n\n<!-- -->\n\n", body)  # 이어진 안내 상자가 하나로 합쳐지지 않게 한다
    html = md.convert(body)
    # 그림과 바로 뒤 번호 설명을 한 덩어리로 묶는다. 쪽이 바뀌어도 그림과 설명이 떨어지지 않는다
    html = re.sub(r"(<p><img[^>]*></p>)(\s*<ol>.*?</ol>)?", r'<div class="step">\1\2</div>', html, flags=re.S)
    html = re.sub(r"<blockquote>(?=\s*<p><strong>확인)", '<blockquote class="ok">', html)
    # 장마다 쪽 이름을 따로 주어, 쪽 왼쪽 위에 장 제목이 나오게 한다. 쪽 이름이 바뀌면 새 쪽에서 시작한다
    for c in md.toc_tokens:  # "완성 모습"은 장마다 있어서 목차에서 뺀다
        c["children"] = [k for k in c["children"] if k["name"] != "완성 모습"]
    css, toc, out = CSS, "", []
    names = ["목차"] + [c["name"] for c in md.toc_tokens]
    head = "font: 8pt 'Malgun Gothic'; color: #6b7280; border-bottom: 1px solid #d1d9e3; padding-bottom: 1mm; vertical-align: bottom; margin-bottom: 3mm;"
    for i, name in enumerate(names):
        css += f'@page c{i} {{ @top-left {{ {head} content: "{name}"; }} }}\n.c{i} {{ page: c{i}; }}\n'
    for c in md.toc_tokens:
        for t, cls in [(c, "ch")] + [(k, "") for k in c["children"]]:
            toc += f'<a class="{cls}" href="#{t["id"]}"><span>{t["name"]}</span><i>{"." * 120}</i><span>{pages.get(t["id"], "")}</span></a>'
    for i, part in enumerate(re.split(r"(?=<h2 )", html)[1:], 1):
        out.append(f'<section class="c{i}">{part}</section>')
    return (f"<!doctype html><html lang='ko'><meta charset='utf-8'><title>{TITLE} 학습 교안</title><style>{css}</style>"
            f"<body>{COVER}<section class='toc c0'><h2>목차</h2>{toc}</section>{''.join(out)}</body></html>"), md


def wait_pdf(path):
    """Edge 는 PDF 를 다 쓰기 전에 명령이 먼저 끝날 때가 있다. 파일 끝 표시(%%EOF)가 보일 때까지 기다린다."""
    for _ in range(120):
        if path.exists() and b"%%EOF" in path.read_bytes()[-1024:]:
            return
        time.sleep(1)
    raise TimeoutError(f"PDF 가 만들어지지 않았다: {path}")


def build_pdf():
    page = DOCS / "_print.html"  # 그림 상대 경로가 맞도록 docs 안에 잠깐 만든다
    pages = {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for n in range(2):  # 첫 번째는 쪽 번호를 알아내려고, 두 번째는 목차에 번호를 넣어 인쇄한다
            html, md = build_html(pages)
            page.write_text(html, encoding="utf-8")
            raw = Path(tmp) / f"raw{n}.pdf"
            subprocess.run([EDGE, "--headless", "--disable-gpu", f"--user-data-dir={tmp}/edge", "--no-pdf-header-footer",
                            f"--print-to-pdf={raw}", page.as_uri()], check=True, timeout=180, capture_output=True)
            wait_pdf(raw)
            doc = fitz.open(raw)
            ids = [(t["id"], t["name"], lv) for c in md.toc_tokens for t, lv in [(c, 1)] + [(k, 2) for k in c["children"]]]
            links = [k["page"] + 1 for p in doc for k in sorted(p.get_links(), key=lambda k: k["from"].y0) if k["kind"] in (fitz.LINK_GOTO, fitz.LINK_NAMED) and k.get("page", -1) >= 0]
            assert len(links) == len(ids), (len(links), len(ids))
            pages = {i: p for (i, _, _), p in zip(ids, links)}
        doc.set_toc([[lv, name, pages[i]] for i, name, lv in ids])  # PDF 책갈피
        doc.set_metadata({"title": f"{TITLE} 학습 교안", "author": "김대철"})
        doc.save(PDF, garbage=4, deflate=True)
        print(PDF.name, len(doc), "쪽", round(PDF.stat().st_size / 1e6, 1), "MB")
        doc.close()
    page.unlink()


copy_values()
build_pdf()
