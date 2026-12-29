#!/usr/bin/env python3
"""results/ → images/*.svg, docs/template.md → README.md → report.html. 숫자는 모두 results/에서 읽는다."""
import html, json, os, re, statistics as st
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=lambda *a: os.path.join(ROOT,*a)
S=json.load(open(P("results","summary.json"))); G=json.load(open(P("results","graded.json")))
D=[("rag","문서 추론"),("long","긴 문맥"),("extract","추출·선별"),("vision","그림 검수"),("coding","코딩"),("agent","에이전트 코딩"),("tool","도구 선택"),("scenario","시나리오")]
N={"qwen4":"Qwen4-35B-A3B","muse":"Muse Glimmer 1.5"}; C={"qwen4":"#257de0","muse":"#f47230"}
speed={}
COL=[("qwen4","fast","Qwen4 끔"),("qwen4","low","Qwen4 low"),("qwen4","think","Qwen4 high"),("muse","fast","Muse low"),("muse","think","Muse high")]   # muse의 fast = low
def best(v,f="{:.1f}"): t=[f.format(x) for x in v]; m=max(t,key=float); return [f"**{x}**" if x==m else x for x in t]
for n in N:
    speed[n]=[json.loads(l) for l in open(P("results",f"speed_{n}.txt")) if l.startswith("{")]
FONT="Pretendard,'Apple SD Gothic Neo','Noto Sans KR','Malgun Gothic',sans-serif"
def bars(title,sub,rows,mx,ticks,unit=""):
    """rows=[(이름,{모델:값})] 가로 막대 두 줄씩."""
    W,L,R,top,rh=760,130,60,86,46; H=top+rh*len(rows)+30; x=lambda v:L+(W-L-R)*v/mx; o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(title)}" font-family="{FONT}"><rect width="{W}" height="{H}" rx="10" fill="#ffffff"/><text x="20" y="30" font-size="17" font-weight="700" fill="#191919">{title}</text><text x="20" y="50" font-size="12" fill="#666">{sub}</text>']
    lx=20
    for n in N: o.append(f'<rect x="{lx}" y="61" width="11" height="11" rx="2" fill="{C[n]}"/><text x="{lx+16}" y="71" font-size="12.5" fill="#191919">{N[n]}</text>'); lx+=150
    for t in ticks: o.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{top}" y2="{H-28}" stroke="{"#bdbdbd" if t==0 else "#e9e9e9"}"/><text x="{x(t):.1f}" y="{H-12}" font-size="11" fill="#666" text-anchor="middle">{t:,}</text>')
    for i,(name,v) in enumerate(rows):
        y=top+i*rh+6; o.append(f'<text x="{L-10}" y="{y+21}" font-size="13" fill="#191919" text-anchor="end">{name}</text>')
        for k,n in enumerate(N):
            w=max(1,x(v[n])-L); yy=y+k*17; r=min(4,w/2)
            o.append(f'<path d="M{L},{yy}h{w-r:.1f}a{r},{r} 0 0 1 {r},{r}v{15-2*r}a{r},{r} 0 0 1 -{r},{r}h-{w-r:.1f}z" fill="{C[n]}"><title>{N[n]} · {name}: {v[n]:,}{unit}</title></path><text x="{L+w+6:.1f}" y="{yy+12}" font-size="11.5" fill="#191919">{v[n]:,.0f}{unit}</text>')
    return "\n".join(o)+"</svg>"
for f,qm,mm,t,sub in(("score_high","think","think","생각을 충분히 쓸 때 (둘 다 high)","100점 만점 · 분야마다 3번씩 돌린 평균"),("score_low","low","fast","생각을 짧게 쓸 때 (둘 다 low)","100점 만점 · 분야마다 3번씩 돌린 평균")):
    open(P("images",f+".svg"),"w").write(bars(t,sub,[(k,{"qwen4":S["qwen4"][qm]["domains"][d]["score"],"muse":S["muse"][mm]["domains"][d]["score"]}) for d,k in D],100,(0,25,50,75,100)))
top=max(r["agg_tps"] for n in N for r in speed[n]); mx=(int(top/500)+1)*500
open(P("images","speed.svg"),"w").write(bars("생성 속도 (토큰/초, 합계)","GPU 한 장(48GB) · 요청마다 1,024토큰 · 우리 운영 설정 그대로",[(f"동시 {r['conc']}개",{n:speed[n][i]["agg_tps"] for n in N}) for i,r in enumerate(speed["qwen4"])],mx,range(0,mx+1,500)))
def tab(h,rows,t=1): return "| "+" | ".join(h)+" |\n|"+"|".join([" --- "]*t+[" ---: "]*(len(h)-t))+"|\n"+"\n".join("| "+" | ".join(map(str,r)) +" |" for r in rows)
T={}; H=[c[2] for c in COL]; X=lambda f:[f(S[n][m]) for n,m,_ in COL]
T["scores"]=tab(["분야",*H],[[k,*best(X(lambda v:v["domains"][d]["score"]))] for d,k in D]+[["**여덟 분야 평균**",*best(X(lambda v:v["overall"]))]])
T["perfect"]=tab(["분야",*H],[[k,*X(lambda v:f'{v["domains"][d]["perfect"]:.0f}%')] for d,k in D])
T["reps"]=tab(["분야",*H],[[k,*X(lambda v:" / ".join(f"{x:.0f}" for x in v["domains"][d]["reps"]))] for d,k in D])
ms=[("그대로 읽히는 JSON 비율","strict_json","%"),("근거 문서를 바르게 댄 비율","cite","%"),("자료에 없는데 지어낸 답","false_answers","건"),("외국 문자가 섞인 답 (252개 중)","han_answers","건"),("출력 토큰 합계","out_tokens","")]
T["quality"]=tab(["항목",*H],[[k,*X(lambda v:f"{v[f]:,}{u}")] for k,f,u in ms])
T["tokens"]=tab(["분야",*H],[[k,*X(lambda v:f'{v["domains"][d]["out"]:,}')] for d,k in D])
RAW={n:[json.loads(l) for l in open(P("results",f"raw_{n}.jsonl"))] for n in N}
T["latency"]=tab(["분야",*H],[[k,*[f'{st.median(r["sec"] for r in RAW[n] if r["mode"]==m and r["domain"]==d):.0f}초' if st.median(r["sec"] for r in RAW[n] if r["mode"]==m and r["domain"]==d)>=10 else f'{st.median(r["sec"] for r in RAW[n] if r["mode"]==m and r["domain"]==d):.1f}초' for n,m,_ in COL]] for d,k in D])
T["speed"]=tab(["동시 요청","Qwen4 합계","Muse 합계","Qwen4 요청 하나","Muse 요청 하나"],[[r["conc"],*[f'{speed[n][i]["agg_tps"]:,.0f}' for n in N],*[f'{speed[n][i]["per_req_tps"]:,.0f}' for n in N]] for i,r in enumerate(speed["qwen4"])])
CODE={x["id"]:x for x in json.load(open(P("data","coding.json")))}
def cnt(n,m,i): x=[g["score"]>.999 for g in G[n] if g["id"]==i and g["mode"]==m]; return f"{sum(x)}/{len(x)}"
T["coding"]=tab(["문제","난이도","언어",*H],[[c["title"],c["level"],{"js":"JavaScript","py":"Python"}[c["lang"]],*[cnt(n,m,i) for n,m,_ in COL]] for i,c in CODE.items()],3)
if os.path.exists(P("results","blind_result.json")):
    B=json.load(open(P("results","blind_result.json"))); T["blind"]=tab(["","Qwen4","Muse","비김"],[["더 나은 쪽으로 고른 횟수",B["wins"]["qwen4"],B["wins"]["muse"],B["wins"]["tie"]],["평균 점수(5점)",B["mean"]["qwen4"],B["mean"]["muse"],""]])
md=open(P("docs","template.md")).read()
for k,v in T.items(): md=md.replace("{{"+k+"}}",v)
assert "{{" not in md, re.findall(r"\{\{.*?\}\}",md)
open(P("README.md"),"w").write(md)
# ---- 작은 마크다운 변환기 ----
def inl(s):
    s=html.escape(s,quote=False); s=re.sub(r"`([^`]+)`",r"<code>\1</code>",s); s=re.sub(r"\*\*(.+?)\*\*",r"<strong>\1</strong>",s)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)",r'<a href="\2">\1</a>',s)
o=[];lines=md.split("\n");i=0
while i<len(lines):
    l=lines[i]
    if l.startswith("```"):
        j=i+1
        while not lines[j].startswith("```"): j+=1
        o.append("<pre><code>"+html.escape("\n".join(lines[i+1:j]))+"</code></pre>"); i=j+1; continue
    m=re.match(r"!\[(.*?)\]\((.*?)\)",l)
    if m: o.append('<figure>'+(open(P(m[2])).read() if m[2].endswith(".svg") else f'<img src="{m[2]}" alt="{html.escape(m[1])}">')+'</figure>'); i+=1; continue
    m=re.match(r"(#+) (.*)",l)
    if m: o.append(f'<h{len(m[1])} id="{re.sub(r"[^0-9a-z가-힣_-]","",m[2].lower().replace(" ","-"))}">{inl(m[2])}</h{len(m[1])}>'); i+=1; continue
    if l.startswith("|"):
        r=[]
        while i<len(lines) and lines[i].startswith("|"): r.append([c.strip() for c in lines[i].strip("|").split("|")]); i+=1
        al=["num" if c.endswith(":") else "" for c in r[1]]; row=lambda t,cs:"<tr>"+"".join(f'<{t} class="{a}">{inl(c)}</{t}>' for c,a in zip(cs,al))+"</tr>"
        o.append('<div class="tw"><table><thead>'+row("th",r[0])+"</thead><tbody>"+"".join(row("td",x) for x in r[2:])+"</tbody></table></div>"); continue
    m=re.match(r"(- |\d+\. )",l)
    if m:
        t="ul" if m[1]=="- " else "ol"; o.append(f"<{t}>")
        while i<len(lines) and re.match(r"(- |\d+\. )",lines[i]): o.append("<li>"+inl(re.sub(r"^(- |\d+\. )","",lines[i]))+"</li>"); i+=1
        o.append(f"</{t}>"); continue
    if l.startswith("> "):
        q=[]
        while i<len(lines) and lines[i].startswith(">"): q.append(lines[i][1:].strip()); i+=1
        o.append("<blockquote>"+inl(" ".join(q))+"</blockquote>"); continue
    if l.strip(): o.append("<p>"+inl(l)+"</p>")
    i+=1
CSS=""":root{--bg:#f6f7f9;--card:#fff;--t:#191919;--t2:#5c5c5c;--line:#e2e4e8;--wash:#eef3fa;--a:#1d64b8}
@media(prefers-color-scheme:dark){:root{--bg:#121316;--card:#1b1d21;--t:#ececec;--t2:#a5a5a5;--line:#33363c;--wash:#202834;--a:#79b2f5}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t);font:16px/1.75 """+FONT+""";word-break:keep-all;overflow-wrap:anywhere}
main{max-width:860px;margin:0 auto;padding:40px 20px 80px}h1{font-size:30px;line-height:1.35;margin:0 0 12px}h2{font-size:22px;margin:48px 0 12px;padding-top:20px;border-top:1px solid var(--line)}h3{font-size:17px;margin:28px 0 8px}
a{color:var(--a)}code{background:var(--wash);padding:1px 5px;border-radius:4px;font-size:.88em}pre{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px;overflow-x:auto}pre code{background:none;padding:0}
blockquote{margin:16px 0;padding:10px 16px;background:var(--wash);border-radius:8px;color:var(--t2)}figure{margin:20px 0;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff}figure svg,figure img{display:block;width:100%;height:auto}figure path:hover{opacity:.75}
.tw{overflow-x:auto;margin:14px 0;border:1px solid var(--line);border-radius:10px;background:var(--card)}table{border-collapse:collapse;width:100%;font-size:14.5px}th,td{padding:8px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}tr:last-child td{border-bottom:0}th{background:var(--wash);font-weight:600}td:first-child,th:first-child{min-width:7.5em}td:nth-child(2):not(.num){min-width:6em}.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}"""
ti=re.search(r"^# (.*)",md,re.M)[1]
open(P("report.html"),"w").write(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{ti}</title><style>{CSS}</style></head><body><main>\n'+"\n".join(o)+"\n</main></body></html>\n")
print("README.md",len(md),"report.html")
