import json, os, sys
from sandbox import run_solution
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad=0
for p in json.load(open(R+"/data/coding.json")):
    ok,out=run_solution(p["lang"],p["ref"],p["test"]); bad+=not ok; print(p["id"],p["title"],"통과" if ok else "실패\n"+out)
sys.exit(bad)
