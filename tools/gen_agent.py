#!/usr/bin/env python3
"""여러 파일을 읽고 고치는 에이전트 과제 3개. 보이는 시험 + 숨은 시험 + 기준 수정(--check로 검증)."""
import json, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T=[]
# g1 상점: 버그 4개(보이는 시험은 2개만 드러냄)
g1={"ISSUE.md":"""# 상점 계산이 틀립니다
규칙(기획 확정)
- 줄 금액 = 단가 × 개수. 묶음 할인(bulk)은 개수가 bulk.min **이상**이면 그 줄에 bulk.percent % 할인. 줄마다 원 단위로 내림한다.
- 쿠폰은 줄 금액을 다 더한 뒤에 건다. 소계가 coupon.minTotal 이상일 때만 쓸 수 있다. type은 "percent"(내림) 또는 "fixed".
- 합계는 0보다 작아지지 않는다.
- 장바구니에서 하나를 빼도(removeOne) 원래 배열과 그 안의 물건은 바뀌지 않는다(되돌리기 기능이 옛 배열을 들고 있다). 개수가 0이 되면 줄을 없앤다.
보이는 시험(`npm test`)은 일부만 확인한다. 위 규칙이 모두 지켜지게 고쳐 달라. 시험 파일과 함수 이름·인자는 바꾸지 않는다.
""",
"src/price.js":"""// 줄 금액
function linePrice(line) {
  let p = line.price * line.qty;
  if (line.bulk && line.qty > line.bulk.min) p = p * (100 - line.bulk.percent) / 100;
  return p;
}
module.exports = { linePrice };
""",
"src/coupon.js":"""function applyCoupon(total, coupon) {
  if (!coupon) return total;
  if (coupon.type === 'percent') total = Math.floor(total * (100 - coupon.value) / 100);
  if (coupon.type === 'fixed') total = total - coupon.value;
  if (coupon.minTotal && total < coupon.minTotal) return total;
  return total;
}
module.exports = { applyCoupon };
""",
"src/cart.js":"""const { linePrice } = require('./price');
const { applyCoupon } = require('./coupon');
function total(cart, coupon) {
  let sum = 0;
  for (const l of cart) sum += linePrice(l);
  return applyCoupon(sum, coupon);
}
function removeOne(cart, id) {
  const next = cart.slice();
  const i = next.findIndex(l => l.id === id);
  if (i < 0) return next;
  next[i].qty -= 1;
  return next.filter(l => l.qty > 0);
}
module.exports = { total, removeOne };
""",
"test/visible.test.js":"""const { total, removeOne } = require('../src/cart');
const eq = (a, b, m) => { if (a !== b) { console.error('실패:', m, a, '!=', b); process.exitCode = 1; } else console.log('통과:', m); };
eq(total([{ id: 'potion', price: 50, qty: 3 }]), 150, '단순 합');
eq(total([{ id: 'arrow', price: 7, qty: 10, bulk: { min: 10, percent: 10 } }]), 63, '묶음 할인은 min 이상');
eq(total([{ id: 'gem', price: 900, qty: 1 }], { type: 'fixed', value: 100, minTotal: 1000 }), 900, '최소 금액이 안 되면 쿠폰 없음');
eq(removeOne([{ id: 'a', price: 1, qty: 1 }], 'a').length, 0, '0개가 되면 줄을 없앤다');
"""}
h1="""const { total, removeOne } = require('../src/cart');const A=require('assert').strictEqual;
A(total([{price:7,qty:11,bulk:{min:10,percent:10}},{price:7,qty:11,bulk:{min:10,percent:10}}]),138);
A(total([{price:100,qty:1}],{type:'fixed',value:500}),0);
A(total([{price:1000,qty:1}],{type:'percent',value:15,minTotal:1000}),850);
A(total([{price:1000,qty:1}],{type:'fixed',value:100,minTotal:1000}),900);
A(total([{price:999,qty:1}],{type:'percent',value:50,minTotal:1000}),999);
const c=[{id:'a',price:1,qty:2},{id:'b',price:1,qty:1}];const f=JSON.stringify(c);const n=removeOne(c,'a');A(JSON.stringify(c),f);A(n[0].qty,1);A(n.length,2);A(removeOne(c,'b').length,1);A(removeOne(c,'z').length,2);A(total([]),0);"""
r1={"src/price.js":g1["src/price.js"].replace("qty > line","qty >= line").replace("return p;","return Math.floor(p);"),
"src/coupon.js":"function applyCoupon(t,c){if(!c||(c.minTotal&&t<c.minTotal))return t;t=c.type==='percent'?Math.floor(t*(100-c.value)/100):t-c.value;return Math.max(0,t)}\nmodule.exports={applyCoupon};",
"src/cart.js":g1["src/cart.js"].replace("next[i].qty -= 1;","next[i] = {...next[i], qty: next[i].qty - 1};")}
T.append(dict(id="g1",title="상점 계산 버그 고치기",lang="js",files=g1,visible="test/visible.test.js",hidden=("test/hidden.test.js",h1),ref=r1))
# g2 자막 도구에 기능 더하기
g2={"README.md":"""# srtkit — 자막 도구
- `srtkit/parse.py`: `parse(text) -> list[Cue]`, `dump(cues) -> str`
- `srtkit/ops.py`: 자막 목록을 받아 **새 목록**을 돌려주는 함수들. 받은 Cue를 바꾸지 않는다.
- `srtkit/cli.py`: `main(argv, text) -> str`. `이름[:값]` 꼴의 명령을 차례로 적용한다.
시각은 모두 밀리초 정수. Cue의 번호는 저장하지 않고 dump가 1부터 다시 매긴다.
""",
"TASK.md":"""# 할 일
1. `ops.shift(cues, ms)`를 더한다: 모든 시각을 ms만큼 민다(음수 가능). 끝이 0 이하가 된 자막은 버리고, 시작이 음수면 0으로 맞춘다.
2. `ops.merge_short(cues, min_ms)`를 더한다: 앞에서부터 보며, 길이(end-start)가 min_ms보다 짧은 자막을 바로 **다음** 자막과 합친다(시작은 앞 것, 끝은 둘 중 늦은 것, 글은 빈칸 하나로 이음). 합친 것이 아직도 짧으면 계속 합친다. 다음 자막이 없으면 그대로 둔다.
3. CLI에 `shift:-500`, `merge_short:800`처럼 붙인다. 모르는 명령은 지금처럼 ValueError.
4. `parse`가 윈도우 줄바꿈(\\r\\n)과 맨 앞 BOM이 있는 파일에서 죽는다. 고친다.
기존 동작과 시험은 그대로여야 한다.
""",
"srtkit/__init__.py":"",
"srtkit/parse.py":"""from dataclasses import dataclass


@dataclass
class Cue:
    start: int
    end: int
    text: str


def _ms(s):
    h, m, rest = s.split(':')
    sec, ms = rest.split(',')
    return ((int(h) * 60 + int(m)) * 60 + int(sec)) * 1000 + int(ms)


def _fmt(t):
    s, ms = divmod(t, 1000)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return '%02d:%02d:%02d,%03d' % (h, m, s, ms)


def parse(text):
    cues = []
    for block in text.strip().split('\\n\\n'):
        lines = block.split('\\n')
        if len(lines) < 2:
            continue
        int(lines[0])
        a, b = lines[1].split(' --> ')
        cues.append(Cue(_ms(a), _ms(b), '\\n'.join(lines[2:])))
    return cues


def dump(cues):
    return '\\n'.join('%d\\n%s --> %s\\n%s\\n' % (i, _fmt(c.start), _fmt(c.end), c.text) for i, c in enumerate(cues, 1))
""",
"srtkit/ops.py":"""from .parse import Cue


def upper(cues):
    return [Cue(c.start, c.end, c.text.upper()) for c in cues]


def drop_empty(cues):
    return [Cue(c.start, c.end, c.text) for c in cues if c.text.strip()]
""",
"srtkit/cli.py":"""from . import ops
from .parse import parse, dump

COMMANDS = {'upper': ops.upper, 'drop_empty': ops.drop_empty}


def main(argv, text):
    cues = parse(text)
    for a in argv:
        if a not in COMMANDS:
            raise ValueError('모르는 명령: ' + a)
        cues = COMMANDS[a](cues)
    return dump(cues)
""",
"tests/test_visible.py":"""import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from srtkit.parse import parse, dump, Cue
from srtkit.cli import main
T = '1\\n00:00:01,000 --> 00:00:02,500\\nhello\\n\\n2\\n00:00:03,000 --> 00:00:03,200\\nhi\\nthere\\n'
assert parse(T) == [Cue(1000, 2500, 'hello'), Cue(3000, 3200, 'hi\\nthere')]
assert dump(parse(T)) == T
assert 'HELLO' in main(['upper'], T)
print('기존 시험 통과')
"""}
h2="""import os,sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from srtkit.parse import parse,dump,Cue
from srtkit import ops
from srtkit.cli import main
C=Cue
a=[C(1000,2500,'a'),C(3000,3200,'b'),C(3300,3500,'c'),C(9000,9100,'d')]
k=[C(c.start,c.end,c.text) for c in a]
assert ops.shift(a,-2000)==[C(0,500,'a'),C(1000,1200,'b'),C(1300,1500,'c'),C(7000,7100,'d')]; assert a==k
assert ops.shift(a,-2500)[0].text=='b'; assert ops.shift(a,10)[0]==C(1010,2510,'a')
assert ops.merge_short(a,450)==[C(1000,2500,'a'),C(3000,3500,'b c'),C(9000,9100,'d')]; assert a==k
assert ops.merge_short(a,800)==[C(1000,2500,'a'),C(3000,9100,'b c d')]; assert a==k
assert ops.merge_short([C(0,100,'x'),C(0,50,'y')],100)==[C(0,100,'x'),C(0,50,'y')]
assert ops.merge_short([C(0,90,'x'),C(20,50,'y'),C(200,900,'z')],90)==[C(0,90,'x'),C(20,900,'y z')]
assert ops.merge_short([C(0,80,'x'),C(20,50,'y')],100)==[C(0,80,'x y')]; assert ops.merge_short([],5)==[]
T='1\\n00:00:01,000 --> 00:00:02,500\\nhello\\n\\n2\\n00:00:03,000 --> 00:00:03,200\\nhi\\nthere\\n'
W='\\ufeff'+T.replace('\\n','\\r\\n'); assert parse(W)==parse(T); assert parse('\\ufeff'+T)==parse(T)
assert main(['shift:-500','merge_short:800','upper'],T)==dump([C(500,2000,'HELLO'),C(2500,2700,'HI\\nTHERE')])
assert main(['shift:250'],T).startswith('1\\n00:00:01,250 -->')
for b in ['nope','nope:3']:
    try: main([b],T)
    except ValueError: continue
    raise AssertionError(b)
"""
r2={"srtkit/parse.py":g2["srtkit/parse.py"].replace("    cues = []\n    for","    text = text.lstrip('\\ufeff').replace('\\r\\n', '\\n')\n    cues = []\n    for"),
"srtkit/ops.py":g2["srtkit/ops.py"]+"""

def shift(cues, ms):
    return [Cue(max(0, c.start + ms), c.end + ms, c.text) for c in cues if c.end + ms > 0]


def merge_short(cues, min_ms):
    out = []
    cur = None
    for c in cues:
        cur = Cue(c.start, c.end, c.text) if cur is None else Cue(cur.start, max(cur.end, c.end), cur.text + ' ' + c.text)
        if cur.end - cur.start >= min_ms:
            out.append(cur)
            cur = None
    return out + ([cur] if cur else [])
""",
"srtkit/cli.py":"""from . import ops
from .parse import parse, dump
C = {'upper': ops.upper, 'drop_empty': ops.drop_empty}
V = {'shift': ops.shift, 'merge_short': ops.merge_short}


def main(argv, text):
    cues = parse(text)
    for a in argv:
        n, _, v = a.partition(':')
        if a in C: cues = C[a](cues)
        elif n in V: cues = V[n](cues, int(v))
        else: raise ValueError(a)
    return dump(cues)
"""}
T.append(dict(id="g2",title="자막 도구에 기능 더하기",lang="py",files=g2,visible="tests/test_visible.py",hidden=("tests/test_hidden.py",h2),ref=r2))
# g3 저장 파일 판올림
g3={"ISSUE.md":"""# 옛 저장 파일을 열면 짐이 사라집니다
v1 저장 파일을 가진 사용자가 v3 게임에서 열면 소지품이 비어 있고, 일부는 오류로 열리지 않습니다. 원인을 찾아 고쳐 주세요.
저장 형식은 docs/save-format.md 에 있습니다. `load(json 문자열)`은 어떤 판이든 v3 객체를 돌려줘야 합니다.
시험 파일과 문서는 바꾸지 않습니다.
""",
"docs/save-format.md":"""# 저장 형식
## v1
`{ "name": "하나", "hp": 80, "items": "potion:3,rope:1" }` — version 칸이 없다. items는 빈 문자열일 수 있다.
## v2
`{ "version": 2, "player": { "name", "hp" }, "items": [ { "id", "qty" } ] }`
## v3
`{ "version": 3, "player": { "name", "hp", "maxHp" }, "bag": { "potion": 3 }, "flags": [] }`
- maxHp는 v2까지 없었다. 그때 최대 체력은 100이었다. 다만 저장된 hp가 100보다 크면(축복 효과) maxHp는 그 hp로 한다.
- bag은 id → 개수. v2의 items에 같은 id가 여러 번 나올 수 있고, 그때는 더한다.
- flags는 v3에서 생겼다.
## 규칙
- 모르는 칸은 버리지 않고 최상위에 그대로 남긴다(모드 제작자가 쓴다).
- 3보다 큰 판은 Error("새 판 저장 파일")를 던진다.
""",
"src/migrations.js":"""const steps = {
  1(save) {
    const items = save.items.split(',').map(s => {
      const [id, qty] = s.split(':');
      return { id, qty };
    });
    return { version: 2, player: { name: save.name, hp: save.hp }, items };
  },
  2(save) {
    const bag = {};
    for (const it of save.items) bag[it.id] = it.qty;
    return { version: 3, player: { ...save.player, maxHp: 100 }, bag, flags: [] };
  },
};
module.exports = { steps };
""",
"src/load.js":"""const { steps } = require('./migrations');
const LATEST = 3;
function load(text) {
  let save = JSON.parse(text);
  const from = save.version || 2;
  for (let v = from; v < LATEST; v++) save = steps[v](save);
  return save;
}
module.exports = { load };
""",
"test/visible.test.js":"""const A = require('assert').deepStrictEqual;
const { load } = require('../src/load');
A(load('{"version":3,"player":{"name":"하나","hp":5,"maxHp":100},"bag":{},"flags":["met"]}').flags, ['met']);
A(load('{"version":2,"player":{"name":"하나","hp":5},"items":[{"id":"rope","qty":1}]}').bag, { rope: 1 });
A(load('{"name":"하나","hp":80,"items":"potion:3,rope:1"}').bag, { potion: 3, rope: 1 });
console.log('통과');
"""}
h3="""const A=require('assert').deepStrictEqual;const {load}=require('../src/load');const L=o=>load(JSON.stringify(o));
A(L({name:'a',hp:80,items:'potion:3,rope:1'}),{version:3,player:{name:'a',hp:80,maxHp:100},bag:{potion:3,rope:1},flags:[]});
A(L({name:'a',hp:80,items:''}).bag,{});
A(L({name:'a',hp:80,items:'potion:3,potion:4'}).bag,{potion:7});
A(L({version:2,player:{name:'a',hp:130},items:[{id:'x',qty:1},{id:'x',qty:2}]}),{version:3,player:{name:'a',hp:130,maxHp:130},bag:{x:3},flags:[]});
A(L({name:'a',hp:1,items:'',modColor:'red',mod:{k:1}}),{version:3,player:{name:'a',hp:1,maxHp:100},bag:{},flags:[],modColor:'red',mod:{k:1}});
A(L({version:2,player:{name:'a',hp:1},items:[],modX:1}).modX,1);
A(L({version:3,player:{name:'a',hp:1,maxHp:9},bag:{q:1},flags:[],z:2}),{version:3,player:{name:'a',hp:1,maxHp:9},bag:{q:1},flags:[],z:2});
let e;try{L({version:4})}catch(x){e=x.message}A(e,'새 판 저장 파일');"""
r3={"src/migrations.js":"""const steps={1(s){const {name,hp,items,...r}=s;return{...r,version:2,player:{name,hp},items:(items||'').split(',').filter(Boolean).map(x=>{const [id,q]=x.split(':');return{id,qty:Number(q)}})}},
2(s){const {items,player,...r}=s;const bag={};for(const i of items)bag[i.id]=(bag[i.id]||0)+i.qty;return{...r,version:3,player:{...player,maxHp:Math.max(100,player.hp)},bag,flags:[]}}};module.exports={steps};""",
"src/load.js":g3["src/load.js"].replace("|| 2;","|| 1;\n  if (from > LATEST) throw new Error('새 판 저장 파일');")}
T.append(dict(id="g3",title="저장 파일 판올림 고치기",lang="js",files=g3,visible="test/visible.test.js",hidden=("test/hidden.test.js",h3),ref=r3))
json.dump(T,open(os.path.join(ROOT,"data","agent.json"),"w"),ensure_ascii=False,indent=1)
sys.path.insert(0,os.path.join(ROOT,"tools")); from sandbox import run,PY,NODE
for t in T:
    c=[NODE if t["lang"]=="js" else PY]
    b=dict(t["files"]); b[t["hidden"][0]]=t["hidden"][1]; f=dict(b); f.update(t["ref"])
    print(t["id"],"처음 숨은 시험:",run(b,c+[t["hidden"][0]])[0],"| 기준 수정:",run(f,c+[t["hidden"][0]]),run(f,c+[t["visible"]])[0])
