import re,html,sys,glob,os
def convert(md):
    out=[];in_code=False;code=[];lines=md.split("\n")
    def inline(t):
        t=html.escape(t)
        t=re.sub(r'`([^`]+)`',r'<code>\1</code>',t)
        t=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',t)
        t=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<em>\1</em>',t)
        t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',t)
        return t
    i=0
    while i<len(lines):
        l=lines[i]
        if l.strip().startswith("```"):
            if in_code:
                out.append("<pre><code>"+html.escape("\n".join(code))+"</code></pre>");code=[];in_code=False
            else: in_code=True
            i+=1;continue
        if in_code: code.append(l);i+=1;continue
        if l.startswith("|") and i+1<len(lines) and set(lines[i+1].replace("|","").replace(" ","")) <= set("-:"):
            i+=2
            rows=[]
            while i<len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]);i+=1
            t="<table>"+"".join("<tr>"+"".join(f"<td>{inline(c)}</td>" for c in r)+"</tr>" for r in rows)+"</table>"
            out.append(t);continue
        m=re.match(r'^(#{1,6})\s+(.*)',l)
        if m: out.append(f"<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>");i+=1;continue
        if re.match(r'^\s*[-*]\s+',l):
            items=[]
            while i<len(lines) and re.match(r'^\s*[-*]\s+',lines[i]):
                items.append(re.sub(r'^\s*[-*]\s+','',lines[i]));i+=1
            out.append("<ul>"+"".join(f"<li>{inline(x)}</li>" for x in items)+"</ul>");continue
        if re.match(r'^\s*\d+\.\s+',l):
            items=[]
            while i<len(lines) and re.match(r'^\s*\d+\.\s+',lines[i]):
                items.append(re.sub(r'^\s*\d+\.\s+','',lines[i]));i+=1
            out.append("<ol>"+"".join(f"<li>{inline(x)}</li>" for x in items)+"</ol>");continue
        if l.strip() in ('---','***','___'):
            out.append('<hr/>');i+=1;continue
        if l.strip()=="" : i+=1;continue
        buf=[l];i+=1
        while i<len(lines) and lines[i].strip()!="" and not re.match(r'^(#{1,6}\s|\s*[-*]\s|\s*\d+\.\s|\||```)',lines[i]):
            buf.append(lines[i]);i+=1
        out.append("<p>"+inline(" ".join(x.strip() for x in buf))+"</p>")
    return "\n".join(out)

md=open("/workspace/shorts/MASTER_ALGORITHM.md").read()
body=convert(md)
imgs=[]
for f in sorted(glob.glob("/workspace/frames/*_sheet.jpg")):
    b=os.path.basename(f)[:-4]
    n=b.split("_")[0]
    title=b
    imgs.append(f'<figure><img src="file://{f}"/><figcaption>Референс {n} — {b} (30 кадров, 1 кадр = 2.5 с)</figcaption></figure>')
html=f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 16mm 14mm; @bottom-center {{ content: counter(page); font-size:9pt; color:#888 }} }}
body {{ font-family: "DejaVu Sans", Arial, sans-serif; font-size:9.6pt; line-height:1.45; color:#1a1a1a }}
h1 {{ font-size:19pt; margin:0 0 6pt }} h2 {{ font-size:14pt; margin:16pt 0 5pt; border-bottom:1.5px solid #222; padding-bottom:2pt }}
h3 {{ font-size:11.5pt; margin:12pt 0 4pt }}
code {{ background:#f2f2f2; padding:1px 3px; border-radius:3px; font-size:9pt }}
pre {{ background:#f6f6f6; border-left:3px solid #bbb; padding:6pt 8pt; white-space:pre-wrap; font-size:8.6pt }}
pre code {{ background:none; padding:0 }}
table {{ border-collapse:collapse; width:100%; margin:6pt 0; font-size:8.8pt }}
td {{ border:1px solid #ccc; padding:3pt 5pt }}
tr:nth-child(odd) td {{ background:#fafafa }}
hr {{ border:none; border-top:1px solid #ddd; margin:10pt 0 }}
ul,ol {{ margin:4pt 0 8pt 16pt; padding:0 }} li {{ margin:2pt 0 }}
.pagebreak {{ page-break-before: always }}
figure {{ page-break-inside: avoid; margin:0 0 10pt }}
img {{ width:100%; border:1px solid #ddd }}
figcaption {{ font-size:8.4pt; color:#666; margin-top:2pt }}
</style></head><body>
{body}
<div class="pagebreak"><h1>Приложение: референс-кадры (20 роликов)</h1>
<p>Каждый лист — 30 кадров ролика, интервал 2.5 с, вертикальный 1080×1920. Это визуальный референс стиля: плоский 2D-персонаж в настоящей 3D-сцере, один практический источник света, длинные мягкие тени, субтитры по одному слову внизу по центру.</p>
{''.join(imgs)}
</div>
</body></html>"""
open("/workspace/files/master.html","w").write(html)
from weasyprint import HTML
HTML(string=html,base_url="/workspace/").write_pdf("/workspace/files/MASTER_ALGORITHM_RIKSCLIPS.pdf")
print("ok",os.path.getsize("/workspace/files/MASTER_ALGORITHM_RIKSCLIPS.pdf"))
