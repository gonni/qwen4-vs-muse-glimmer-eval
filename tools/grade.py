#!/usr/bin/env python3
"""원답을 정답지와 견주어 0~1점을 매긴다 → results/graded.json · summary.json. 사람 판단은 들어가지 않는다."""
import concurrent.futures as cf, json, os, re, statistics as st, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(ROOT,"tools"))
from sandbox import run_solution, run, PY, NODE
L=lambda n: json.load(open(os.path.join(ROOT,"data",n+".json")))
IT={x["id"]:x for n in("rag","extract","tools","scenario","vision") for x in L(n)}
CODE={x["id"]:x for x in L("coding")}; AG={x["id"]:x for x in L("agent")}
def js(t):
    """(값, 그대로 JSON이었나). 울타리·앞뒤 말이 붙었으면 벗겨서 읽되 표시한다."""
    try: return json.loads(t),True
    except Exception: pass
    m=re.search(r"```(?:json)?\s*(.*?)```",t,re.S); c=[m.group(1)] if m else []
    if "{" in t: c.append(t[t.index("{"):t.rindex("}")+1] if "}" in t else "")
    for x in c+c[-1:]:
        try: return json.JSONDecoder().raw_decode(x.strip())[0],False   # 뒤에 괄호가 하나 더 붙은 것 따위도 읽어 준다
        except Exception: pass
    return None,False
norm=lambda s: re.sub(r"[\s·,.'\"“”‘’()]","",str(s)).lower()
def num(x):
    if isinstance(x,bool): return None
    if isinstance(x,(int,float)): return float(x)
    m=re.findall(r"-?\d[\d,]*\.?\d*",str(x)); return float(m[0].replace(",","")) if len(m)==1 else None
def same(g,v):
    if isinstance(g,list) and len(g)==3 and g[0]=="~": n=num(v); return n is not None and abs(n-g[1])<=g[2]
    if isinstance(g,bool): return v is g or str(v).lower()==str(g).lower()
    if isinstance(g,(int,float)): n=num(v); return n is not None and abs(n-g)<1e-6
    if isinstance(g,list): return isinstance(v,list) and sorted(map(norm,g))==sorted(map(norm,v))
    if isinstance(g,dict): return isinstance(v,dict) and {k:norm(x) for k,x in g.items()}=={k:norm(x) for k,x in v.items() if x not in(None,"","none","ok")}
    return norm(g)==norm(v)
PEOPLE=[norm(x) for x in("한도겸","서지완","오세린","류하람","민가온")]
NAMES=[norm(x) for x in("도담로보틱스","가온셀","해솔물류","미르캐피탈","누리칩","별무리게임즈","한결전장","2032년 3분기")]
def rag(it,o):
    g=it["gold"]["answer"]; a=o.get("answer"); can=o.get("answerable")
    if g is None: ok=can is False and a in(None,"")
    elif can is False: ok=False
    elif isinstance(g,list):
        if "," in g[0]: s=norm("".join(map(str,a)) if isinstance(a,list) else a); names=g[0].split(", "); p=[s.find(n) for n in names]; ok=-1 not in p and p==sorted(p)
        else: ok=norm(g[0]) in norm(a) and not any(x in norm(a) and x!=norm(g[0]) for x in(PEOPLE if norm(g[0]) in PEOPLE else NAMES))   # 직책·설명을 덧붙인 답은 맞게, 다른 이름을 함께 댄 답은 틀리게
    else: n=num(a); ok=n is not None and abs(n-g)<1e-6
    d=[re.sub(r"[\[\]\s]","",str(x)) for x in(o.get("docs") or [])]; need=it["gold"]["docs"]
    cite=(set(need)<=set(d) and len(set(d)-set(need))<=1) if need else None
    return float(ok),dict(cite=cite,false_answer=(g is None and not ok))
def rel(it,o):
    G={tuple(map(norm,x)) for x in it["gold"]}; P={(norm(x.get("from")),norm(x.get("type")),norm(x.get("to"))) for x in o.get("relations",[]) if isinstance(x,dict)}
    tp=len(G&P); return (2*tp/(len(G)+len(P)) if G or P else 1.0),dict(miss=len(G-P),extra=len(P-G))
def tri(it,o):
    l=o.get("labels",o); g={k:v for k,v in it["gold"].items() if (it["id"],k)!=("t01","11")}   # 11번은 문제 글만으로는 보라매 사고인지 알 수 없어 뺐다. Muse 6번 중 6번, Qwen4 생각 모드 3번 중 1번 어긋남 → 빼는 것은 Muse에 유리하다
    return sum(str(l.get(k)).lower()==v for k,v in g.items())/len(g),dict(wrong=[k for k,v in g.items() if str(l.get(k)).lower()!=v])
def vj(it,o):
    g=it["gold"]
    if "defects" in g:   # 단추 6개를 하나씩 채점(놓침과 헛짚음 모두 감점)
        P=o.get("defects") or {}; P=P if isinstance(P,dict) else {}
        # 질문이 「단추 글자」라고 적어 A~F 대신 단추 이름으로 답한 것도 맞게 본다
        AL={"저장하기":"A","불러오기":"B","그래픽품질":"C","조작키바꾸기":"D","소리크기":"E","처음으로":"F"}
        P={next((b for t,b in AL.items() if norm(k).startswith(t)),str(k).strip()):v for k,v in P.items()}
        r={b:norm(g["defects"].get(b,""))==norm("" if P.get(b) in(None,"none","ok") else P.get(b)) for b in "ABCDEF"}
    else: r={k:same(v,o.get(k)) for k,v in g.items()}
    return sum(r.values())/len(r),dict(wrong=[k for k,v in r.items() if not v])
def tool(it,r):
    G=it["gold"]; P=r["tool_calls"]
    if not G: return float(not P and len(r["content"].strip())>0),dict(calls=P)
    if len(P)!=len(G): return 0.0,dict(calls=P)
    left=[(n,json.loads(a or "{}")) for n,a in P]
    for n,a in G:
        for i,(pn,pa) in enumerate(left):
            if pn==n and all(all(w in str(pa.get(k,"")) for w in v) if isinstance(v,list) else pa.get(k)==v or (k=="priority" and v==50 and k not in pa) for k,v in a.items()): left.pop(i); break
        else: return 0.0,dict(calls=P)
    return 1.0,{}
def scen(it,o):
    g=it["gold"]; c=o.get("cuts") or []; c=[x for x in c if isinstance(x,dict)]; cap=[str(x.get("caption") or "") for x in c]; w=lambda s:len(re.findall(r"[A-Za-z][A-Za-z'’-]*",str(s))); K={}
    sh=[x.get("shot") for x in c]; al=" ".join(cap); body=" ".join(str(x.get("scene"))+" "+str(x.get("action")) for x in c)
    K["컷 수 8~10"]=8<=len(c)<=10
    K["컷 길이 2~5초 정수"]=bool(c) and all(isinstance(x.get("sec"),int) and 2<=x["sec"]<=5 for x in c)
    K["합계 30초"]=sum(x.get("sec") or 0 for x in c if isinstance(x.get("sec"),(int,float)))==30
    K["이웃 샷 다름"]=bool(c) and all(a!=b for a,b in zip(sh,sh[1:])) and all(s in("wide","medium","close","insert") for s in sh)
    K["insert 있음"]="insert" in sh
    K["scene 영어 12~45낱말"]=bool(c) and all(12<=w(x.get("scene"))<=45 for x in c)
    K["action 영어 4~20낱말"]=bool(c) and all(4<=w(x.get("action"))<=20 for x in c)
    K["영어 칸에 한글 없음"]=not re.search(r"[가-힣]",body)
    K["금지 낱말 없음"]=not re.search(r"\b(cinematic|8k|dramatic|masterpiece|epic|stunning)\b",body,re.I)
    K["자막 20자 이하"]=bool(c) and all(0<len(x)<=20 for x in cap)
    K["자막에 한자·영어 없음"]=not re.search(r"[A-Za-z\u4e00-\u9fff]",al)
    K["정해 준 id만"]=bool(c) and all(x.get("place") in g["places"] and isinstance(x.get("people"),list) and set(x["people"])<=set(g["people"]) for x in c)
    K["없는 숫자를 지어내지 않음"]=set(re.findall(r"\d+",al))<=set(g["nums"])
    K["줄거리의 일이 화면·자막에 있음"]=all(any(n in al+str(o.get("message"))+body.lower() for n in alt) for alt in g["need"]) and {x.get("place") for x in c}==set(g["places"]) and {p for x in c for p in(x.get("people") or [])}==set(g["people"])
    pl=[x.get("place") for x in c]; ded=[p for i,p in enumerate(pl) if i==0 or p!=pl[i-1]]
    if g["order"]: K["장소 차례"]=ded==g["order"]
    return sum(K.values())/len(K),dict(wrong=[k for k,v in K.items() if not v])
def code(it,r):
    b=re.findall(r"```[^\n]*\n(.*?)```",r["content"],re.S); s=max(b,key=len) if b else r["content"]; ok,out=run_solution(it["lang"],s,it["test"]); return float(ok),dict(out="" if ok else out[-500:])
def agent(it,r):
    """고친 파일로 다시 돌린다. 시험 파일을 바꾸지 말라고 적은 과제(g1·g3)는 그것도 따진다. g2는 시험을 더 써도 된다."""
    f={**it["files"],**r["files"]}; e=[NODE if it["lang"]=="js" else PY]; f[it["visible"]]=it["files"][it["visible"]]; f[it["hidden"][0]]=it["hidden"][1]
    return float(run(f,e+[it["visible"]])[0] and run(f,e+[it["hidden"][0]])[0] and (r["tests_same"] or it["id"]=="g2"))
HAN=re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\u0400-\u04ff\u0600-\u06ff\u0e00-\u0e7f]")
def grade(r):
    if "error" in r: return dict(r,score=0.0,info=dict(error=r["error"]))
    d=r["domain"]; info={}; strict=None
    if d=="coding": s,info=code(CODE[r["id"]],r)
    elif d=="agent": s=agent(AG[r["id"]],r); info=dict(turns=r["turns"],bad_calls=r["bad_calls"],tests_same=r["tests_same"],hidden=r["hidden_out"])
    elif d=="tool": s,info=tool(IT[r["id"]],r)
    else:
        o,strict=js(r["content"]); f=dict(rag=rag,rel=rel,triage=tri,vjson=vj,scenario=scen)[IT[r["id"]]["grader"]]
        if isinstance(o,dict): s,info=f(IT[r["id"]],o)
        else: s,info=0.0,dict(no_json=True)
    return dict(id=r["id"],domain=d,mode=r["mode"],rep=r["rep"],score=round(s,4),info=info,strict=strict,cut=r["finish"]=="length",out=r["out"],sec=r["sec"],han=len(HAN.findall(r["content"])),chars=len(r["content"]))
def main():
    G={}; D=["rag","long","extract","vision","coding","agent","tool","scenario"]; S={}
    for n in("qwen4","muse"):
        fn=os.path.join(ROOT,"results",f"raw_{n}.jsonl")
        if not os.path.exists(fn): continue
        last={}
        for r in map(json.loads,open(fn)): last[r["id"],r["mode"],r["rep"]]=r
        with cf.ThreadPoolExecutor(6) as ex: G[n]=list(ex.map(grade,last.values()))
        S[n]={}
        for m in("fast","low","think"):
            X=[g for g in G[n] if g["mode"]==m]
            if not X: continue
            per={}
            for d in D:
                x=[g for g in X if g["domain"]==d]
                if not x: continue
                reps=[st.mean(g["score"] for g in x if g["rep"]==k) for k in sorted({g["rep"] for g in x})]
                per[d]=dict(score=round(100*st.mean(g["score"] for g in x),1),perfect=round(100*st.mean(g["score"]>.9999 for g in x),1),reps=[round(100*v,1) for v in reps],n=len(x),out=round(st.mean(g["out"] for g in x)),cut=sum(g["cut"] for g in x))
            J=[g for g in X if g["strict"] is not None]; c=[g["info"]["cite"] for g in X if g["info"].get("cite") is not None]
            S[n][m]=dict(domains=per,overall=round(st.mean(v["score"] for v in per.values()),1),strict_json=round(100*st.mean(g["strict"] for g in J),1),cite=round(100*st.mean(c),1),false_answers=sum(bool(g["info"].get("false_answer")) for g in X),han_answers=sum(g["han"]>0 for g in X),answers=len(X),cut=sum(g["cut"] for g in X),errors=sum("error" in g["info"] for g in X),out_tokens=sum(g["out"] for g in X))
    json.dump(G,open(os.path.join(ROOT,"results","graded.json"),"w"),ensure_ascii=False,indent=0); json.dump(S,open(os.path.join(ROOT,"results","summary.json"),"w"),ensure_ascii=False,indent=1)
    for n in S:
        for m,v in S[n].items(): print(n,m,"평균",v["overall"],{d:(x["score"],x["perfect"],x["reps"],x["out"]) for d,x in v["domains"].items()},{k:v[k] for k in v if k not in("domains","overall")})
if __name__=="__main__": main()
