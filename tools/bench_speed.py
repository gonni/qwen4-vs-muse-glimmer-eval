#!/usr/bin/env python3
"""같은 조건 속도 비교(Qwen4 ↔ Muse Glimmer 1.5) — 표준 라이브러리만.

동시 N개 요청을 스트리밍으로 보내 첫 토큰 시간·요청당 생성 속도·합계 처리량을 잰다.
생성 토큰 수는 서버가 돌려주는 usage.completion_tokens(추론 토큰 포함)를 쓴다.

  python3 bench.py --url http://HOST:8001/v1 --model qwen4-35b-a3b --conc 1,4,8,16 --tag qwen4
  python3 bench.py --url http://HOST:8002/v1 --model muse-glimmer-1.5 --conc 1,4,8,16 --tag muse
결과는 runs/bench_<tag>_<시각>.json 에 남는다.
"""
import argparse
import json
import os
import threading
import time
import urllib.request

PROMPTS = [
    "Write a Python function that parses an ISO-8601 duration string (e.g. 'P3DT4H5M') into total seconds. Include edge cases and a few doctests.",
    "Explain, step by step, how a three.js scene with a directional light, shadow maps and ACES tone mapping should be set up for a beach at sunset. Give the code.",
    "Implement an LRU cache class in JavaScript with O(1) get/put, then write five unit tests for it.",
    "Given a list of 3D points, write a function that returns the axis-aligned bounding box and the centroid. Use TypeScript and explain numeric pitfalls.",
]


def one(url, model, prompt, max_tokens, effort, out):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens,
            "stream": True, "stream_options": {"include_usage": True}, "temperature": 1.0, "top_p": 0.95}
    if effort:
        body["reasoning_effort"] = effort
    req = urllib.request.Request(url + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    first = None
    usage = None
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            for line in r:
                line = line.strip()
                if not line.startswith(b"data:"):
                    continue
                data = line[5:].strip()
                if data == b"[DONE]":
                    break
                d = json.loads(data)
                if d.get("usage"):
                    usage = d["usage"]
                for c in d.get("choices") or []:
                    dl = c.get("delta") or {}
                    if first is None and (dl.get("content") or dl.get("reasoning_content") or dl.get("reasoning")):
                        first = time.time()
        t1 = time.time()
        n = (usage or {}).get("completion_tokens") or 0
        gen = t1 - (first or t0)
        out.append({"ok": True, "ttft": (first or t1) - t0, "total": t1 - t0, "tokens": n,
                    "prompt_tokens": (usage or {}).get("prompt_tokens"), "tps": n / gen if gen > 0 else 0})
    except Exception as e:
        out.append({"ok": False, "error": "%s: %s" % (type(e).__name__, e), "total": time.time() - t0})


def run(url, model, conc, max_tokens, effort):
    out = []
    th = [threading.Thread(target=one, args=(url, model, PROMPTS[i % len(PROMPTS)], max_tokens, effort, out))
          for i in range(conc)]
    t0 = time.time()
    for t in th:
        t.start()
    for t in th:
        t.join()
    wall = time.time() - t0
    ok = [x for x in out if x["ok"]]
    toks = sum(x["tokens"] for x in ok)
    return {"conc": conc, "ok": len(ok), "fail": len(out) - len(ok), "wall": round(wall, 2),
            "agg_tps": round(toks / wall, 1) if wall else 0,
            "per_req_tps": round(sum(x["tps"] for x in ok) / len(ok), 1) if ok else 0,
            "ttft_avg": round(sum(x["ttft"] for x in ok) / len(ok), 2) if ok else None,
            "tokens": toks, "errors": [x["error"] for x in out if not x["ok"]][:3]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--conc", default="1,4,8,16")
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--effort", default="", help="reasoning_effort(비우면 서버 기본)")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    run(a.url, a.model, 1, 64, a.effort)       # 예열
    res = []
    for c in [int(x) for x in a.conc.split(",")]:
        r = run(a.url, a.model, c, a.max_tokens, a.effort)
        print(json.dumps(r, ensure_ascii=False), flush=True)
        res.append(r)
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs"), exist_ok=True)
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs",
                     "bench_%s_%s.json" % (a.tag or a.model, time.strftime("%Y%m%d-%H%M")))
    with open(p, "w") as f:
        json.dump({"url": a.url, "model": a.model, "max_tokens": a.max_tokens, "effort": a.effort, "results": res}, f, indent=1)
    print("saved", p)


if __name__ == "__main__":
    main()
