#!/usr/bin/env python3
"""문제를 모델에 보내고 원답을 results/raw_<이름>.jsonl에 남긴다(이어 하기 됨). 채점은 grade.py.
  python3 tools/run_eval.py --url http://HOST:8001/v1 --model qwen4-35b-a3b --name qwen4 --modes fast,think --conc 16"""
import argparse, base64, concurrent.futures as cf, json, os, sys, threading, time, urllib.request
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(ROOT,"tools"))
from sandbox import run, PY, NODE
L=lambda n: json.load(open(os.path.join(ROOT,"data",n+".json")))
# 빠른 모드 = 생각을 끄거나(Qwen4) 가장 낮춤(Muse는 끌 수 없음), 생각 모드 = 둘 다 high. 온도 등은 모델이 정한 기본값.
MODE={"qwen4":{"fast":dict(chat_template_kwargs={"enable_thinking":False}),"low":dict(reasoning_effort="low"),"think":dict(reasoning_effort="high")},
      "muse":{"fast":dict(reasoning_effort="low"),"think":dict(reasoning_effort="high")}}
def T(n,d,p,req): return {"type":"function","function":{"name":n,"description":d,"parameters":{"type":"object","properties":p,"required":req}}}
S={"type":"string"}
ATOOLS=[T("list_files","파일 목록",{},[]),T("read_file","파일 읽기",{"path":S},["path"]),T("write_file","파일 전체를 새 내용으로 쓰기",{"path":S,"content":S},["path","content"]),T("run_tests","보이는 시험 돌리기",{},[])]
def call(a,body):
    err=None
    for k in range(3):
        try:
            r=urllib.request.Request(a.url+"/chat/completions",json.dumps(body).encode(),{"Content-Type":"application/json"}); t=time.time()
            with urllib.request.urlopen(r,timeout=1500) as f: d=json.load(f)
            c=d["choices"][0]; return dict(msg=c["message"],finish=c["finish_reason"],usage=d["usage"],sec=time.time()-t)
        except Exception as e:
            err=f"{type(e).__name__}: {e} "+(e.read().decode()[:300] if hasattr(e,"read") else ""); time.sleep(3)
    return dict(error=err)
def one(a,it,mode,rep):
    base=dict(model=a.model,max_tokens=32000 if mode!="fast" else 12000,seed=1000+rep,**MODE[a.name][mode]); d=it["domain"]
    if d=="agent": return agent(a,it,base)
    if d=="coding":
        ms=[{"role":"user","content":f"다음 요구대로 {'JavaScript(Node.js)' if it['lang']=='js' else 'Python 3'} 코드를 써라. 완성된 파일 전체를 코드 블록 하나로만 답하라.\n\n{it['spec']}"}]
    else:
        u=it["user"]
        if it.get("images"): u=[{"type":"image_url","image_url":{"url":"data:image/png;base64,"+base64.b64encode(open(os.path.join(ROOT,p),"rb").read()).decode()}} for p in it["images"]]+[{"type":"text","text":u}]
        ms=[{"role":"system","content":it["system"]},{"role":"user","content":u}]
    if it.get("tools"): base["tools"]=it["tools"]
    r=call(a,dict(base,messages=ms))
    if "error" in r: return r
    m=r["msg"]
    return dict(content=m.get("content") or "",reasoning=m.get("reasoning") or m.get("reasoning_content") or "",tool_calls=[(t["function"]["name"],t["function"]["arguments"]) for t in m.get("tool_calls") or []],finish=r["finish"],out=r["usage"]["completion_tokens"],inp=r["usage"]["prompt_tokens"],sec=round(r["sec"],2))
def agent(a,it,base):
    fs=dict(it["files"]); exe=[NODE if it["lang"]=="js" else PY]; hf,ht=it["hidden"]; bad=0; out=inp=0; sec=0; trace=[]; fin="turn_limit"
    ms=[{"role":"system","content":"당신은 코드 저장소를 고치는 에이전트입니다. 도구로 파일을 읽고 고치고 시험을 돌립니다. 다 끝났으면 도구를 부르지 말고 무엇을 고쳤는지 한국어로 짧게 보고하세요."},{"role":"user","content":"저장소의 ISSUE.md 또는 TASK.md를 읽고 그대로 처리해 주세요."}]
    for turn in range(30):
        r=call(a,dict(base,messages=ms,tools=ATOOLS))
        if "error" in r: return r
        m=r["msg"]; out+=r["usage"]["completion_tokens"]; inp+=r["usage"]["prompt_tokens"]; sec+=r["sec"]; tc=m.get("tool_calls") or []
        am={"role":"assistant","content":m.get("content") or ""}
        rs=m.get("reasoning") or m.get("reasoning_content")
        if rs: am["reasoning"]=rs
        if tc: am["tool_calls"]=[{"id":t["id"],"type":"function","function":{"name":t["function"]["name"],"arguments":t["function"]["arguments"]}} for t in tc]
        ms.append(am)
        if not tc: fin=r["finish"]; break
        for t in tc:
            n=t["function"]["name"]
            try:
                g=json.loads(t["function"]["arguments"] or "{}"); p=(g.get("path") or "").lstrip("./")
                if n=="list_files": o="\n".join(sorted(fs))
                elif n=="read_file": o=fs[p] if p in fs else "오류: 그런 파일이 없습니다"; bad+=p not in fs
                elif n=="write_file": fs[p]=g["content"]; o="저장했습니다"
                elif n=="run_tests": k,x=run(fs,exe+[it["visible"]]); o=("종료 코드 0\n" if k else "시험 실패\n")+x
                else: o="오류: 모르는 도구"; bad+=1
            except Exception as e: o=f"오류: {type(e).__name__}: {e}"; bad+=1
            trace.append(n+(":"+p if n in("read_file","write_file") and not o.startswith("오류") else "")); ms.append({"role":"tool","tool_call_id":t["id"],"content":o})
    tests_same=all(fs.get(k)==v for k,v in it["files"].items() if k.startswith("test"))
    h=dict(fs); h[hf]=ht; h[it["visible"]]=it["files"][it["visible"]]
    k,x=run(h,exe+[hf]); v,_=run(h,exe+[it["visible"]])
    return dict(content=ms[-1]["content"] if ms[-1]["role"]=="assistant" else "",reasoning="",tool_calls=[],passed=k and v and tests_same,visible=v,tests_same=tests_same,hidden_out=x[-600:],turns=turn+1,bad_calls=bad,trace=trace,files={k2:v2 for k2,v2 in fs.items() if it["files"].get(k2)!=v2},finish=fin,out=out,inp=inp,sec=round(sec,2))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--url",required=True); ap.add_argument("--model",required=True); ap.add_argument("--name",required=True,choices=list(MODE)); ap.add_argument("--modes",default="fast,think"); ap.add_argument("--conc",type=int,default=16); ap.add_argument("--reps",default="fast=3,low=3,think=3"); ap.add_argument("--only",default=""); a=ap.parse_args()
    items=[]
    for n in("rag","extract","tools","scenario","vision"): items+=L(n)
    items+=[dict(x,domain="coding") for x in L("coding")]+[dict(x,domain="agent") for x in L("agent")]
    if a.only: items=[x for x in items if x["domain"] in a.only.split(",")]
    reps=dict(x.split("=") for x in a.reps.split(",")); fn=os.path.join(ROOT,"results",f"raw_{a.name}.jsonl"); done=set()
    if os.path.exists(fn): done={(j["id"],j["mode"],j["rep"]) for j in map(json.loads,open(fn)) if "error" not in j}
    lock=threading.Lock(); f=open(fn,"a")
    for mode in a.modes.split(","):
        t0=time.time()
        # 긴 문맥은 접두사 캐시를 함께 쓰도록 하나를 먼저 보낸다
        jobs=[(it,rep) for rep in range(int(reps[mode])) for it in items if (it["id"],mode,rep) not in done]
        jobs.sort(key=lambda j:{"long":0,"coding":1,"agent":1}.get(j[0]["domain"],2))
        def go(j):
            it,rep=j; r=one(a,it,mode,rep); r.update(id=it["id"],domain=it["domain"],mode=mode,rep=rep)
            with lock: f.write(json.dumps(r,ensure_ascii=False)+"\n"); f.flush()
            return r
        n=0;tk=0
        if jobs: go(jobs[0]); jobs=jobs[1:]
        with cf.ThreadPoolExecutor(a.conc) as ex:
            for r in ex.map(go,jobs): n+=1; tk+=r.get("out",0); ("error" in r) and print("오류",r["id"],r["error"][:200],flush=True)
        print(f"{a.name} {mode}: {n+1}건 {time.time()-t0:.0f}초 출력 {tk}토큰",flush=True)
main()
