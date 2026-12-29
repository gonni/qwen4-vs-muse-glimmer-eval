#!/usr/bin/env python3
"""시나리오 이야기 품질의 눈가림 비교. make: 어느 모델인지 가린 A/B 묶음을 만든다(열쇠는 따로). score: 판정(judgments.json)을 열쇠로 푼다."""
import json, os, random, sys, hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from grade import js, ROOT
R=lambda n:{(r["id"],r["mode"],r["rep"]):r for r in map(json.loads,open(f"{ROOT}/results/raw_{n}.jsonl")) if r["domain"]=="scenario" and "error" not in r}
def main():
    if sys.argv[1]=="make":
        q,m=R("qwen4"),R("muse"); rnd=random.Random(int(hashlib.sha1(os.urandom(8)).hexdigest(),16)); key={}; out=[]
        for k in sorted(set(q)&set(m)):
            if k[1]!="think": continue
            f=rnd.random()<.5; key["-".join(map(str,k))]={"A":"qwen4" if f else "muse","B":"muse" if f else "qwen4"}
            for l,r in zip("AB",(q[k],m[k]) if f else (m[k],q[k])):
                o,_=js(r["content"]); o=o or {}
                out.append(f"\n### {'-'.join(map(str,k))} [{l}] {o.get('title')} — {o.get('message')}\n"+"\n".join(f"{c.get('no')}. ({c.get('sec')}초 {c.get('shot')} {c.get('place')}) {c.get('caption')} | {c.get('scene')} > {c.get('action')}" for c in o.get("cuts",[])))
        json.dump(key,open(f"{ROOT}/results/blind_key.json","w"),indent=1); open(f"{ROOT}/results/blind_sheet.md","w").write("\n".join(out))
    else:
        key=json.load(open(f"{ROOT}/results/blind_key.json")); J=json.load(open(f"{ROOT}/results/judgments.json")); w={"qwen4":0,"muse":0,"tie":0}; S={"qwen4":[],"muse":[]}
        for k,v in J.items():
            w["tie" if v["win"]=="=" else key[k][v["win"]]]+=1
            for l in "AB": S[key[k][l]].append(v[l])
        r=dict(wins=w,mean={n:round(sum(x)/len(x),2) for n,x in S.items()},n=len(J)); json.dump(r,open(f"{ROOT}/results/blind_result.json","w"),indent=1); print(r)
main()
