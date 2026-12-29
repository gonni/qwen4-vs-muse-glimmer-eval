#!/usr/bin/env python3
"""코딩 문제(난이도 셋) · 숨은 테스트 · 기준 풀이. 숨은 테스트는 기준 풀이로 먼저 검증한다(--check)."""
import json, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS="CommonJS로 쓰고 끝에서 module.exports로 내보낸다. 외부 모듈을 쓰지 않는다."; PY="표준 라이브러리만 쓴다."
P=[]
def add(i,lv,lang,title,spec,test,ref): P.append(dict(id=i,level=lv,lang=lang,title=title,spec=spec.strip()+"\n\n"+(JS if lang=="js" else PY),test=test.strip(),ref=ref.strip()))
add("c01","하","js","금액 표기","""함수 formatGold(n)을 만들어라. 정수 n을 억(10^8)·만(10^4) 단위로 나눠 0이 아닌 자리만 빈칸 하나로 이어 쓴다.
각 자리의 수에는 세 자리마다 쉼표를 넣는다(억 자리는 9999를 넘을 수 있다). 억·만 뒤에 단위를 붙이고 만 아래는 단위 없이 쓴다. 0은 "0", 음수는 맨 앞에 "-"를 붙인다.
예: 123456789 → "1억 2,345만 6,789", 100000000 → "1억", 50000 → "5만" """,
"""const {formatGold:f}=require('./sol');const eq=(a,b)=>{if(a!==b)throw Error(a+' != '+b)};
eq(f(0),"0");eq(f(123456789),"1억 2,345만 6,789");eq(f(100000000),"1억");eq(f(50000),"5만");eq(f(9999),"9,999");eq(f(100000001),"1억 1");eq(f(-20030),"-2만 30");eq(f(1234500000000),"12,345억");eq(f(1000200000005),"10,002억 5");""",
"""function formatGold(n){if(n===0)return "0";const s=n<0?"-":"";n=Math.abs(n);const c=x=>String(x).replace(/\\B(?=(\\d{3})+$)/g,",");const a=Math.floor(n/1e8),b=Math.floor(n%1e8/1e4),d=n%1e4;const o=[];if(a)o.push(c(a)+"억");if(b)o.push(c(b)+"만");if(d)o.push(c(d));return s+o.join(" ")}
module.exports={formatGold}""")
add("c02","하","py","시각 문자열 읽기","""함수 parse_time(s: str) -> int 를 만들어라. "MM:SS" 또는 "HH:MM:SS" 뒤에 선택으로 "."과 숫자 1~3자리(초의 소수 부분)가 붙은 문자열을 밀리초 정수로 바꾼다.
HH·MM·SS는 저마다 정확히 숫자 두 자리다. MM과 SS는 59까지다. ".5"는 500밀리초다. 앞뒤 빈칸을 비롯해 꼴이 다르면 모두 ValueError.""",
"""from sol import parse_time as p
assert p("01:02")==62000; assert p("00:00")==0; assert p("10:00:00.5")==36000500; assert p("99:59:59.999")==359999999; assert p("00:01.05")==1050; assert p("00:01.007")==1007
for b in ["1:02","60:00","00:60","00:00:60","01:60:00"," 01:02","01:02 ","01:02\\n","01:02.","01:02.1234","","aa:bb","01:02:03:04","-1:02","01:02,5"]:
    try: r=p(b)
    except ValueError: continue
    raise AssertionError((b,r))""",
"""import re
def parse_time(s):
    m=re.fullmatch(r"(?:([0-9]{2}):)?([0-5][0-9]):([0-5][0-9])(?:\\.([0-9]{1,3}))?",s)
    if not m: raise ValueError(s)
    h,a,b,f=m.groups()
    return (int(h or 0)*3600+int(a)*60+int(b))*1000+int((f or "0").ljust(3,"0"))""")
add("c03","하","js","소지품 묶기","""함수 stackItems(items, maxStack)을 만들어라. items는 {id, qty}의 배열, maxStack은 {id: 최대 개수} 객체다(없는 id는 99).
같은 id를 합쳐 최대 개수씩 나눈 새 배열 [{id, qty}]을 돌려준다. id의 차례는 qty가 0보다 큰 항목으로 처음 나온 순서, 같은 id 안에서는 꽉 찬 묶음이 먼저다. qty가 0 이하인 항목은 무시한다. 입력을 바꾸지 않는다.""",
"""const {stackItems:f}=require('./sol');const A=require('assert').deepStrictEqual;
A(f([],{}),[]);A(f([{id:'a',qty:100}],{}),[{id:'a',qty:99},{id:'a',qty:1}]);A(f([{id:'b',qty:0},{id:'a',qty:3},{id:'b',qty:5},{id:'a',qty:4}],{a:5}),[{id:'a',qty:5},{id:'a',qty:2},{id:'b',qty:5}]);A(f([{id:'a',qty:-4},{id:'a',qty:10}],{a:5}),[{id:'a',qty:5},{id:'a',qty:5}]);
const i=[{id:'a',qty:1},{id:'a',qty:1}];f(i,{});A(i,[{id:'a',qty:1},{id:'a',qty:1}]);A(f([{id:'constructor',qty:2}],{}),[{id:'constructor',qty:2}]);""",
"""function stackItems(items,mx){const m=new Map();for(const {id,qty} of items)if(qty>0)m.set(id,(m.get(id)||0)+qty);const o=[];for(let [id,q] of m){const k=Object.hasOwn(mx||{},id)?mx[id]:99;while(q>0){const t=Math.min(k,q);o.push({id,qty:t});q-=t}}return o}
module.exports={stackItems}""")
add("c04","중","js","고정 간격 게임 루프","""클래스 FixedLoop을 만들어라. new FixedLoop(stepMs, maxSteps, update).
- tick(dtMs): 흐른 시간에 현재 배속을 곱해 쌓고, 쌓인 시간에서 stepMs씩 빼며 update(stepMs)를 부른다. 한 번의 tick에서 update는 최대 maxSteps번. 그래도 stepMs 이상 남으면 온전한 간격들은 버리고 나머지(간격보다 작은 부분)만 남긴다. {steps: 이번에 부른 횟수, alpha: 남은 시간/stepMs}를 돌려준다.
- setPaused(b): 멈춘 동안 tick은 시간을 쌓지 않고 {steps:0, alpha: 마지막 alpha}를 돌려준다. 처음 alpha는 0.
- setSpeed(s): 배속(기본 1). 이미 쌓인 시간에는 영향을 주지 않는다. 0 이하·유한하지 않은 값은 RangeError.
- dtMs가 음수이거나 유한하지 않으면 0으로 본다.
- update 안에서 setPaused(true)를 부르면 그 update를 마지막으로 이번 tick의 update를 멈춘다. 이때 남은 시간은 버리지 않고 그대로 두며(간격 이상이어도), alpha는 남은 시간/stepMs를 1로 상한해 돌려준다.""",
"""const {FixedLoop:L}=require('./sol');const A=require('assert').deepStrictEqual;
let n=0,l=new L(10,3,s=>{A(s,10);n++});A(l.tick(25),{steps:2,alpha:.5});A(l.tick(5),{steps:1,alpha:0});A(l.tick(98),{steps:3,alpha:.8});A(n,6);A(l.tick(-50),{steps:0,alpha:.8});A(l.tick(NaN),{steps:0,alpha:.8});
l.setPaused(true);A(l.tick(1000),{steps:0,alpha:.8});l.setPaused(false);A(l.tick(2),{steps:1,alpha:0});l.setSpeed(2);A(l.tick(5),{steps:1,alpha:0});l.setSpeed(.5);A(l.tick(10),{steps:0,alpha:.5});
for(const b of [0,-1,NaN,Infinity]){let t=0;try{l.setSpeed(b)}catch(e){t=e instanceof RangeError}A(t,true)}
let k=0;const m=new L(10,5,()=>{if(++k===2)m.setPaused(true)});A(m.tick(45),{steps:2,alpha:1});A(m.tick(100),{steps:0,alpha:1});m.setPaused(false);A(m.tick(0),{steps:2,alpha:.5});A(k,4);""",
"""class FixedLoop{constructor(s,m,u){this.s=s;this.m=m;this.u=u;this.a=0;this.p=false;this.v=1;this.al=0}
setPaused(b){this.p=!!b}
setSpeed(x){if(!Number.isFinite(x)||x<=0)throw new RangeError('speed');this.v=x}
tick(d){if(this.p)return{steps:0,alpha:this.al};if(!Number.isFinite(d)||d<0)d=0;this.a+=d*this.v;let n=0;while(this.a>=this.s&&n<this.m&&!this.p){this.a-=this.s;n++;this.u(this.s)}if(!this.p&&this.a>=this.s)this.a%=this.s;this.al=Math.min(1,this.a/this.s);return{steps:n,alpha:this.al}}}
module.exports={FixedLoop}""")
add("c05","중","py","검색용 글 나누기","""함수 chunk(text: str, max_len: int, overlap: int) -> list[str] 를 만들어라. 검색(RAG)용으로 글을 문장 단위로 나눈다.
1. 문장은 '.', '?', '!' 가운데 하나로 끝나고 바로 뒤가 공백 문자이거나 글의 끝인 곳에서 끊는다("3.5"는 끊지 않는다). 문장 앞뒤 공백은 없애고 빈 문장은 버린다.
2. max_len보다 긴 문장은 앞에서부터 max_len 글자씩 잘라 저마다 한 문장으로 본다.
3. 문장들을 빈칸 하나로 이어 붙이며, 길이가 max_len을 넘지 않는 한 계속 담는다. 넘게 되면 조각을 마치고 새 조각을 연다.
4. 새 조각은 바로 앞 조각의 마지막 overlap개 문장(앞 조각의 문장 수보다 많으면 전부)으로 시작하고 그 뒤에 새 문장이 온다. 그 상태로 새 문장을 더하면 max_len을 넘을 때는, 넘지 않을 때까지 겹치는 문장을 앞쪽부터 뺀다.
5. 겹치는 문장만으로 된 조각은 만들지 않는다. 빈 글이면 빈 목록.""",
"""from sol import chunk as c
assert c("",10,1)==[]; assert c("  \\n ",10,1)==[]
assert c("가. 나. 다. 라.",5,0)==["가. 나.","다. 라."]
assert c("가. 나. 다. 라.",5,1)==["가. 나.","나. 다.","다. 라."]
assert c("값은 3.5다. 끝!",100,2)==["값은 3.5다. 끝!"]
assert c("가나다라마바사. 아.",3,1)==["가나다","라마바","사.","아."] , c("가나다라마바사. 아.",3,1)
assert c("aa. bb. cccccc. d.",7,2)==["aa. bb.","cccccc.","d."] , c("aa. bb. cccccc. d.",7,2)
assert c("a. b. c. ddd. e.",8,2)==["a. b. c.","c. ddd.","ddd. e."], c("a. b. c. ddd. e.",8,2)
assert c("정말?  그래!\\n응.",100,0)==["정말? 그래! 응."]
assert c("끝없는 문장",3,0)==["끝없는"," 문장"] or c("끝없는 문장",3,0)==["끝없는","문장"]
assert c("뭐?! 응.",100,0)==["뭐?! 응."]
assert c("a. b. c.",5,5)==["a. b.","b. c."]""",
"""import re
def chunk(text,max_len,overlap):
    s=[]
    for x in re.split(r"(?<=[.?!])\\s+",text):
        x=x.strip()
        if not x: continue
        s+= [x] if len(x)<=max_len else [x[i:i+max_len] for i in range(0,len(x),max_len)]
    out=[];cur=[]
    for x in s:
        if cur and len(" ".join(cur+[x]))>max_len:
            out.append(" ".join(cur)); cur=cur[-overlap:] if overlap>0 else []
            while cur and len(" ".join(cur+[x]))>max_len: cur=cur[1:]
        cur=cur+[x]
    if cur: out.append(" ".join(cur))
    return out""")
add("c06","중","js","높낮이 있는 길찾기","""함수 pathCost(h, start, goal, maxStep)을 만들어라. h[행][열]은 칸의 높이(정수)이고 null은 벽이다. start와 goal은 [행, 열].
여덟 방향으로 움직인다. 곧게 한 칸 10, 대각선 한 칸 14의 비용이 들고, 올라갈 때는 높이 차 1마다 3이 더 든다(내려갈 때는 더 들지 않는다). 두 칸의 높이 차(절댓값)가 maxStep보다 크면 갈 수 없다.
대각선으로 갈 때는 그 사이에 낀 두 칸(곧게 붙은 두 이웃) 가운데 하나라도 벽이면 갈 수 없다(그 두 칸의 높이는 따지지 않는다).
가장 적은 비용을 돌려준다. 갈 수 없거나 start·goal이 벽이면 -1, start와 goal이 같으면 0. 300×300 지도도 1초 안에 끝나야 한다.""",
"""const {pathCost:f}=require('./sol');const eq=(a,b)=>{if(a!==b)throw Error(a+' != '+b)};const N=null;
eq(f([[0,0],[0,0]],[0,0],[1,1],1),14);eq(f([[0,N],[0,0]],[0,0],[1,1],1),20);eq(f([[0,2]],[0,0],[0,1],1),-1);eq(f([[0,2]],[0,0],[0,1],2),16);eq(f([[2,0]],[0,0],[0,1],2),10);eq(f([[N,0]],[0,0],[0,1],2),-1);eq(f([[5]],[0,0],[0,0],0),0);eq(f([[N]],[0,0],[0,0],0),-1);
eq(f([[0,9,0],[0,9,0],[0,0,0]],[0,0],[0,2],1),50-2);eq(f([[0,3,0],[0,0,0]],[0,0],[0,2],3),28);
const n=300,g=[];let s=7;for(let r=0;r<n;r++){g.push([]);for(let c=0;c<n;c++){s=(s*1103515245+12345)%2147483648;g[r].push(s%11===0&&r+c>0&&r+c<2*n-2?N:(s>>8)%4)}}const t=Date.now();const v=f(g,[0,0],[n-1,n-1],2);if(Date.now()-t>1500)throw Error('slow');eq(v,5001);""",
"""function pathCost(h,s,g,mx){const R=h.length,C=h[0].length;const S=s[0]*C+s[1],G=g[0]*C+g[1];if(h[s[0]][s[1]]===null||h[g[0]][g[1]]===null)return -1;if(S===G)return 0;const D=new Float64Array(R*C).fill(Infinity);D[S]=0;const q=[[0,S]];
const up=i=>{while(i){const p=i-1>>1;if(q[p][0]<=q[i][0])break;[q[p],q[i]]=[q[i],q[p]];i=p}};const dn=()=>{let i=0;for(;;){let k=2*i+1;if(k>=q.length)break;if(k+1<q.length&&q[k+1][0]<q[k][0])k++;if(q[i][0]<=q[k][0])break;[q[k],q[i]]=[q[i],q[k]];i=k}};
while(q.length){const [d,u]=q[0];const e=q.pop();if(q.length){q[0]=e;dn()}if(d>D[u])continue;if(u===G)return d;const r=u/C|0,c=u%C;for(let a=-1;a<2;a++)for(let b=-1;b<2;b++){if(!a&&!b)continue;const x=r+a,y=c+b;if(x<0||y<0||x>=R||y>=C||h[x][y]===null)continue;const z=h[x][y]-h[r][c];if(Math.abs(z)>mx)continue;if(a&&b&&(h[r][y]===null||h[x][c]===null))continue;const w=d+(a&&b?14:10)+Math.max(0,z)*3;const v=x*C+y;if(w<D[v]){D[v]=w;q.push([w,v]);up(q.length-1)}}}return -1}
module.exports={pathCost}""")
add("c07","중","py","호출 한도","""클래스 SlidingLimiter(limit: int, window: float)를 만들어라. 키마다 따로 센다. 시각 t는 부를 때마다 같거나 커진다.
- allow(key, t) -> bool: 구간 (t-window, t] 안에 허락한 호출이 limit개보다 적으면 허락하고 True, 아니면 False(거절한 호출은 세지 않는다).
- retry_after(key, t) -> float: 지금부터 몇 초 뒤에 허락되는지. 지금 되면 0. 상태를 바꾸지 않는다.
- active_keys(t) -> int: 구간 안에 허락한 호출이 하나라도 있는 키의 수.
키가 100만 개 생겼다가 쓰이지 않아도 메모리가 계속 늘지 않도록, 오래된 키는 스스로 치워야 한다: 어느 메서드든 시각 t로 부른 뒤에는 구간 안에 호출이 없는 키의 자료를 들고 있지 않는다. 메서드는 분할 상환으로 충분히 빨라야 한다(키 20만 개에 allow 20만 번이 3초 안).""",
"""from sol import SlidingLimiter as S
import time,gc
s=S(2,10); assert s.allow("a",0); assert s.allow("a",5); assert not s.allow("a",9.5); assert s.retry_after("a",9.5)==0.5; assert s.allow("a",10); assert not s.allow("a",14); assert s.retry_after("a",14)==1; assert s.retry_after("b",14)==0; assert s.allow("b",14); assert s.active_keys(14)==2; assert s.active_keys(20)==1; assert s.active_keys(24)==0; assert s.allow("a",24)
z=S(1,1)
t0=time.time()
for i in range(200000): assert z.allow(i,i*0.001)
assert time.time()-t0<3
assert z.active_keys(199.999)==1000, z.active_keys(199.999)
def size(o,seen,d=0):
    if id(o) in seen or d>6: return 0
    seen.add(id(o)); n=0
    if isinstance(o,dict): n=len(o)+sum(size(v,seen,d+1) for v in list(o.values()))
    elif isinstance(o,(list,set,tuple)) or type(o).__name__=="deque": n=len(o)+sum(size(v,seen,d+1) for v in list(o))
    elif hasattr(o,"__dict__"): n=size(vars(o),seen,d+1)
    return n
assert size(z,set())<20000, size(z,set())
q=S(0,5) if False else S(3,5)
for _ in range(3): assert q.allow("k",1)
assert q.retry_after("k",1)==5 and not q.allow("k",5.9) and q.allow("k",6)""",
"""from collections import deque
class SlidingLimiter:
    def __init__(self,limit,window): self.l=limit;self.w=window;self.q=deque();self.k={}
    def _c(self,t):
        while self.q and self.q[0][0]<=t-self.w:
            _,k=self.q.popleft(); d=self.k[k]; d.popleft()
            if not d: del self.k[k]
    def allow(self,key,t):
        self._c(t); d=self.k.get(key)
        if d is not None and len(d)>=self.l: return False
        if self.l<=0: return False
        if d is None: d=self.k[key]=deque()
        d.append(t); self.q.append((t,key)); return True
    def retry_after(self,key,t):
        self._c(t); d=self.k.get(key)
        return 0 if d is None or len(d)<self.l else d[0]+self.w-t
    def active_keys(self,t): self._c(t); return len(self.k)""")
add("c08","상","js","게임 일정표","""클래스 Scheduler를 만들어라. 게임 안 시각 now는 0에서 시작하는 숫자다.
- after(delay, fn): now+delay에 fn을 한 번 부른다. id를 돌려준다.
- every(interval, fn): now+interval에 처음 부르고, 부른 뒤마다 그 예정 시각+interval에 다시 부른다. id를 돌려준다. interval이 0 이하이면 RangeError.
- cancel(id): 앞으로 부를 것이 남아 있었으면 취소하고 true, 아니면 false. every의 fn 안에서 자기 자신을 취소하면 true이고 다시 부르지 않는다. after의 fn 안에서 자기 자신을 취소하면 false.
- advance(dt): 예정 시각이 now+dt 이하인 것을 모두 차례로 부르고 now를 정확히 now+dt로 만든다. 부른 횟수를 돌려준다. 부르는 동안 now는 그 예정 시각이다.
차례: 예정 시각이 빠른 것부터, 같으면 줄에 든 순서대로. every의 다음 차례는 fn이 끝난 뒤에 줄에 든다(fn 안에서 새로 넣은 것이 먼저다).
fn 안에서 after·every·cancel을 부를 수 있고, 새로 넣은 것이 이번 advance의 끝 시각 안이면 이번에 부른다(delay 0 포함). fn 안에서 advance를 부르면 Error를 던진다.
fn이 예외를 던지면 나머지를 끝까지 처리한 뒤 첫 예외를 advance에서 다시 던진다(now는 끝 시각이 되어 있고, 예외를 던진 every도 계속 되풀이된다).
일정 10만 개를 넣고 처리하는 데 1초를 넘지 않아야 한다.""",
"""const {Scheduler:S}=require('./sol');const A=require('assert').deepStrictEqual;
let s=new S(),o=[];s.after(5,()=>o.push('a'+s.now));s.after(3,()=>o.push('b'+s.now));s.after(5,()=>o.push('c'));A(s.advance(4),1);A(s.now,4);A(s.advance(1),2);A(o,['b3','a5','c']);
s=new S();o=[];const e=s.every(2,()=>{o.push('e'+s.now);s.after(2,()=>o.push('n'+s.now))});A(s.advance(5),3);A(o,['e2','n4','e4']);A(s.cancel(e),true);A(s.cancel(e),false);A(s.advance(10),1);
s=new S();let k=0,r;const f=s.every(1,()=>{if(++k===3)r=s.cancel(f)});A(s.advance(10),3);A(r,true);let q;const h=s.after(1,()=>{q=s.cancel(h)});s.advance(1);A(q,false);
s=new S();o=[];s.after(1,()=>{s.after(0,()=>o.push('z'));o.push('x')});s.after(1,()=>o.push('y'));A(s.advance(1),3);A(o,['x','y','z']);A(s.advance(0),0);s.after(0,()=>o.push('w'));A(s.advance(0),1);
s=new S();let er;s.after(1,()=>{try{s.advance(1)}catch(x){er=x instanceof Error}});s.advance(2);A(er,true);A(s.now,2);
s=new S();k=0;s.every(1,()=>{k++;throw Error('x'+k)});let m;try{s.advance(3)}catch(x){m=x.message}A(m,'x1');A(k,3);A(s.now,3);try{s.advance(1)}catch(x){m=x.message}A(m,'x4');
for(const b of[0,-1]){let t;try{s.every(b,()=>{})}catch(x){t=x instanceof RangeError}A(t,true)}
s=new S();let c=s.after(3,()=>{throw 1});s.after(2,()=>{A(s.cancel(c),true)});A(s.advance(5),1);A(s.cancel(999999),false);
s=new S();k=0;const T=Date.now();for(let i=0;i<1e5;i++)s.after((i*7919)%1000,()=>k++);A(s.advance(1000),1e5);if(Date.now()-T>1500)throw Error('slow');""",
"""class Scheduler{constructor(){this.now=0;this.h=[];this.q=0;this.i=0;this.m=new Map();this.b=false}
_l(a,b){return a.t<b.t||a.t===b.t&&a.q<b.q}
_p(e){e.q=this.q++;const h=this.h;h.push(e);let i=h.length-1;while(i){const p=i-1>>1;if(!this._l(h[i],h[p]))break;[h[i],h[p]]=[h[p],h[i]];i=p}}
_o(){const h=this.h,r=h[0],e=h.pop();if(h.length){h[0]=e;let i=0;for(;;){let k=2*i+1;if(k>=h.length)break;if(k+1<h.length&&this._l(h[k+1],h[k]))k++;if(!this._l(h[k],h[i]))break;[h[i],h[k]]=[h[k],h[i]];i=k}}return r}
after(d,f){const e={id:++this.i,t:this.now+d,f,v:0};this.m.set(e.id,e);this._p(e);return e.id}
every(v,f){if(!(v>0))throw new RangeError('interval');const e={id:++this.i,t:this.now+v,f,v};this.m.set(e.id,e);this._p(e);return e.id}
cancel(id){return this.m.delete(id)}
advance(dt){if(this.b)throw new Error('nested');this.b=true;const end=this.now+dt;let n=0,er=null;while(this.h.length&&this.h[0].t<=end){const e=this._o();if(!this.m.has(e.id))continue;this.now=e.t;if(!e.v)this.m.delete(e.id);n++;try{e.f()}catch(x){er=er||{x}}if(e.v&&this.m.has(e.id)){e.t+=e.v;this._p(e)}}this.now=end;this.b=false;if(er)throw er.x;return n}}
module.exports={Scheduler}""")
add("c09","상","py","대화 조건식","""함수 evaluate(expr: str, env: dict) 를 만들어라. 게임 대화의 조건식을 셈한다. eval·exec·ast를 쓰지 않는다.
값: 정수(0 이상 숫자들), 문자열('…', 안에 \\' 와 \\\\ 를 쓸 수 있다), true, false, 이름(영문자·밑줄로 시작, 영문자·숫자·밑줄·점), 목록 [식, …](빈 목록 가능, 끝 쉼표 불가).
이름의 값은 env에서 찾고 없으면 None. has(이름)은 env에 그 이름이 있으면 True, 없으면 False.
연산자(낮은 것부터): or / and / not(앞에 붙음, 겹쳐 쓸 수 있음) / 비교 == != < <= > >= in / + - (왼쪽부터) / 앞에 붙는 -. 괄호로 묶을 수 있다.
비교는 이어 쓸 수 없다("1<2<3"은 오류). and·or는 앞에서 정해지면 뒤를 셈하지 않고(문법은 검사한다) 결과는 늘 True/False다. not도 True/False.
< <= > >= 는 한쪽이라도 None이면 False. + -에서 None은 0으로 본다. in의 오른쪽이 None이면 False. 그 밖의 맞지 않는 자료형은 TypeError.
문법이 틀리면(빈 식, 남는 글자, 모르는 기호 포함) env와 상관없이 ValueError. true false and or not in has 는 이름으로 쓸 수 없다.""",
"""from sol import evaluate as e
E={"gold":50,"npc.mood":"happy","bag":["key","rope"],"zero":0,"none":None}
for x,w in [("1+2-4",-1),("10-3-2",5),("gold>=50 and 'key' in bag",True),("not gold > 100",True),("not not zero",False),("1 or missing",True),("0 or ''",False),("npc.mood == 'happy'",True),("missing < 5",False),("missing >= 0",False),("missing + 3",3),("missing == none",True),("has(none)",True),("has(missing)",False),("'a\\\\'b'","a'b"),("'a\\\\\\\\'","a\\\\"),("2 in [1, 1+1]",True),("1 in []",False),("1 in missing",False),("true and (false or 1)",True),("-3 + 5",2),("--3",3),("1 - -1",2),("false and (1 < 'a')",False),("1 or (1 < 'a')",True),("a_1.b2",None),("not 1 == 2",True),("1 == 1 and 2 != 2 or 3 > 2",True),("gold-20",30),("[1,'a']",[1,"a"]),("(1 < 2) == true",True),("trueish",None)]:
    r=e(x,E); assert r==w and type(r)==type(w),(x,r,w)
for b in ["","  ","1 +","1 < 2 < 3","(1","1)","a = 1","'abc","1 2","and","[1,]","has(1)","has()","has(true)","true or (","x & y","0 and )","in","has","1 == not 2","[1 2]","3a"]:
    try: r=e(b,E)
    except ValueError: continue
    raise AssertionError((b,r))
for b in ["1 < 'a'","'a' - 1"]:
    try: e(b,E); raise SystemExit("no TypeError "+b)
    except TypeError: pass""",
"""import re
K={"true","false","and","or","not","in","has"}
R=re.compile(r"\\s*(?:(?P<n>[0-9]+(?![A-Za-z0-9_.]))|(?P<s>'(?:[^'\\\\]|\\\\['\\\\])*')|(?P<i>[A-Za-z_][A-Za-z0-9_.]*)|(?P<o>==|!=|<=|>=|[<>+\\-()\\[\\],]))")
def tok(s):
    s=s.rstrip();p=0;o=[]
    while p<len(s):
        m=R.match(s,p)
        if not m: raise ValueError(p)
        p=m.end();k=m.lastgroup;v=m.group(k)
        if k=="n":o.append(("v",int(v)))
        elif k=="s":o.append(("v",re.sub(r"\\\\(.)",r"\\1",v[1:-1])))
        elif k=="i":o.append(("k",v) if v in K else ("i",v))
        else:o.append(("o",v))
    return o+[("e",None)]
def evaluate(expr,env):
    t=tok(expr);p=[0]
    def nx():
        x=t[p[0]];p[0]+=1;return x
    def at(*v): return t[p[0]][0] in "ok" and t[p[0]][1] in v
    def need(v):
        if not at(v): raise ValueError(v)
        p[0]+=1
    def orr():
        a=[andd()]
        while at("or"): nx();a.append(andd())
        return a[0] if len(a)==1 else (lambda:any(bool(x()) for x in a))
    def andd():
        a=[nott()]
        while at("and"): nx();a.append(nott())
        return a[0] if len(a)==1 else (lambda:all(bool(x()) for x in a))
    def nott():
        if at("not"): nx();x=nott();return lambda:not x()
        return cmpp()
    C=("==","!=","<","<=",">",">=","in")
    def cmpp():
        a=add()
        if at(*C):
            o=nx()[1];b=add()
            if at(*C): raise ValueError("chain")
            def f():
                x,y=a(),b()
                if o=="==":return x==y
                if o=="!=":return x!=y
                if o=="in":return False if y is None else x in y
                if x is None or y is None:return False
                return {"<":lambda:x<y,"<=":lambda:x<=y,">":lambda:x>y,">=":lambda:x>=y}[o]()
            return f
        return a
    def add():
        a=un()
        while at("+","-"):
            o=nx()[1];b=un()
            def f(a=a,b=b,o=o):
                x,y=a(),b();x=0 if x is None else x;y=0 if y is None else y
                return x+y if o=="+" else x-y
            a=f
        return a
    def un():
        if at("-"): nx();x=un();return lambda:-(x() or 0)
        return prim()
    def prim():
        k,v=nx()
        if k=="v":return lambda:v
        if k=="i":return lambda:env.get(v)
        if k=="k" and v in("true","false"):return lambda:v=="true"
        if k=="k" and v=="has":
            need("(");k2,v2=nx()
            if k2!="i":raise ValueError
            need(")");return lambda:v2 in env
        if k=="o" and v=="(":
            x=orr();need(")");return x
        if k=="o" and v=="[":
            L=[]
            if at("]"):nx();return lambda:[]
            L.append(orr())
            while at(","):nx();L.append(orr())
            need("]");return lambda:[x() for x in L]
        raise ValueError(v)
    x=orr()
    if t[p[0]][0]!="e":raise ValueError("tail")
    return x()""")
add("c10","상","js","움직이는 상자 충돌","""함수 sweep(a, vx, vy, boxes)를 만들어라. 상자는 {x, y, w, h}(왼쪽 위 모서리와 크기)다. a가 한 프레임 동안 (vx, vy)만큼 곧게 움직일 때 boxes 가운데 가장 먼저 부딪히는 것을 찾는다.
- 부딪힘은 두 상자의 안쪽이 겹치기 시작하는 것이다. 변이나 모서리만 닿은 채 미끄러지거나 스쳐 지나가는 것, 정확히 t=1에 닿기만 하는 것은 부딪힘이 아니다.
- 돌려주는 값은 {t, nx, ny, index}: t는 0 이상 1 미만의 시각, (nx, ny)는 부딪힌 면의 바깥 방향(a가 오른쪽으로 가다 부딪히면 nx=-1, ny=0). 두 축이 정확히 같은 때에 부딪히면 x축 면으로 본다.
- 처음부터 안쪽이 겹쳐 있으면 t=0, nx=0, ny=0.
- t가 같으면 index가 작은 것. 부딪히는 것이 없으면 null. -0이 나오지 않게 한다.""",
"""const {sweep:f}=require('./sol');const A=require('assert').deepStrictEqual;const a={x:0,y:0,w:10,h:10};const B=(x,y,w=10,h=10)=>({x,y,w,h});
A(f(a,20,0,[B(20,0)]),{t:.5,nx:-1,ny:0,index:0});A(f(a,10,0,[B(20,0)]),null);A(f(a,-20,0,[B(-20,5)]),{t:.5,nx:1,ny:0,index:0});A(f(a,0,40,[B(0,20),B(5,20)]),{t:.25,nx:0,ny:-1,index:0});A(f(a,0,-40,[B(3,-50),B(3,-30)]),{t:.5,nx:0,ny:1,index:1});
A(f(a,30,0,[B(15,10)]),null);A(f(a,0,30,[B(10,5)]),null);A(f(a,0,0,[B(5,5)]),{t:0,nx:0,ny:0,index:0});A(f(a,0,0,[B(10,0)]),null);A(f(a,5,0,[B(10,0)]),{t:0,nx:-1,ny:0,index:0});A(f(a,-5,0,[B(10,0)]),null);
A(f(a,20,20,[B(20,20)]),{t:.5,nx:-1,ny:0,index:0});A(f(a,20,10,[B(20,10)]),{t:.5,nx:-1,ny:0,index:0});A(f(a,40,20,[B(20,15)]),{t:.25,nx:0,ny:-1,index:0}.t===.25&&{t:.25,nx:-1,ny:0,index:0});
A(f(a,20,-20,[B(20,10)]),null);A(f(a,100,0,[B(50,0),B(30,0),B(30,2)]),{t:.2,nx:-1,ny:0,index:1});A(f(a,10,10,[]),null);A(f(a,20,20,[B(10,20)]),{t:.5,nx:0,ny:-1,index:0});A(f(a,20,-20,[B(10,-20)]),{t:.5,nx:0,ny:1,index:0});""",
"""function sweep(a,vx,vy,bs){let best=null;const ax=(p,s,v,q,z)=>{if(v===0)return p<q+z&&q<p+s?[-Infinity,Infinity]:null;const e=(v>0?q-(p+s):q+z-p)/v,x=(v>0?q+z-p:q-(p+s))/v;return[e,x]};
bs.forEach((b,i)=>{let r=null;if(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h)r={t:0,nx:0,ny:0,index:i};else{const X=ax(a.x,a.w,vx,b.x,b.w),Y=ax(a.y,a.h,vy,b.y,b.h);if(!X||!Y)return;const e=Math.max(X[0],Y[0]),o=Math.min(X[1],Y[1]);if(!(e<o)||e<0||e>=1)return;r=X[0]>=Y[0]?{t:e+0,nx:vx>0?-1:1,ny:0,index:i}:{t:e+0,nx:0,ny:vy>0?-1:1,index:i};if(r.t===0)r.t=0}if(!best||r.t<best.t)best=r});return best}
module.exports={sweep}""")
add("c11","상","py","GPU 작업 줄 흉내","""함수 plan(jobs: list[dict], vram: list[int], ram: int) -> dict 를 만들어라. GPU 서버의 작업 줄을 흉내 낸다.
vram[i]는 i번 GPU의 메모리, ram은 본체 메모리. 작업은 {"id","arrive","dur","vram","ram","gpu","prio"}(시각·크기는 정수, dur ≥ 1, gpu는 번호 또는 None = 아무 GPU).
작업은 시작부터 끝까지 GPU 메모리와 본체 메모리를 차지하고, 시각 s에 시작하면 s+dur에 끝난다. 한 GPU에 메모리가 되는 만큼 여럿이 함께 돌 수 있다.
작업이 도착하거나 끝나는 시각마다: 먼저 그때 끝나는 것들의 자리를 모두 비우고 도착한 것들을 모두 줄에 넣은 뒤, 줄을 차례대로 한 번 훑으며 들어갈 수 있는 것을 시작한다.
- 차례: prio가 큰 것, arrive가 빠른 것, jobs에서 앞선 것.
- gpu가 None이면 들어갈 수 있는 GPU 가운데 넣은 뒤 남는 메모리가 가장 적은 곳(같으면 번호가 작은 곳).
- 들어갈 수 없는 작업은 건너뛰고 뒤의 것을 시작해도 된다. 다만 도착한 지 60 이상 지난 작업이 못 들어가면, 그 훑기에서는 그 뒤의 작업을 시작하지 않는다(굶지 않게).
- 서버가 비어 있어도 들어갈 수 없는 작업은 줄에 넣지 않는다.
돌려주는 값은 {id: (시작 시각, GPU 번호)}이고 들어갈 수 없는 작업은 None.""",
"""from sol import plan as p
def j(i,a,d,v,r,g=None,q=50): return dict(id=i,arrive=a,dur=d,vram=v,ram=r,gpu=g,prio=q)
V=[16,48]
assert p([],V,96)=={}
assert p([j("a",0,10,10,10)],V,96)=={"a":(0,0)}
assert p([j("a",0,10,10,10),j("b",0,10,10,10)],V,96)=={"a":(0,0),"b":(0,1)}
assert p([j("a",0,10,17,10,0)],V,96)=={"a":None}
assert p([j("a",0,10,4,97)],V,96)=={"a":None}
assert p([j("a",0,10,10,60,0),j("b",1,5,10,60,1),j("c",2,5,10,30,1)],V,96)=={"a":(0,0),"b":(10,1),"c":(2,1)}
assert p([j("a",0,10,40,1,1),j("lo",1,5,40,1,1,30),j("hi",2,5,40,1,1,90)],V,96)=={"a":(0,1),"hi":(10,1),"lo":(15,1)}
# 굶지 않게: big이 60 이상 기다리면 뒤의 작은 것이 새치기하지 못한다
J=[j("s0",0,50,30,1,1),j("big",1,10,48,1,1)]+[j(f"s{k}",k*20,50,30 if k%2==0 else 18,1,1) for k in range(1,8)]
r=p(J,V,96)
assert r=={"s0":(0,1),"big":(100,1),"s1":(20,1),"s2":(50,1),"s3":(110,1),"s4":(110,1),"s5":(160,1),"s6":(160,1),"s7":(210,1)},r
assert p([j("x",5,5,48,1,1),j("y",0,5,48,1,1)],V,96)=={"x":(5,1),"y":(0,1)}
assert p([j("a",0,5,8,1),j("b",0,9,8,1),j("c",5,1,8,1),j("d",0,3,8,1)],V,96)=={"a":(0,0),"b":(0,0),"d":(0,1),"c":(5,0)}
assert p([j("a",0,5,8,1)],[16,16],96)=={"a":(0,0)}""",
"""def plan(jobs,vram,ram):
    res={};n=len(vram);wait=[];run=[];fv=list(vram);fr=ram
    J=[]
    for i,x in enumerate(jobs):
        gs=range(n) if x["gpu"] is None else [x["gpu"]]
        if x["ram"]>ram or not any(0<=g<n and x["vram"]<=vram[g] for g in gs): res[x["id"]]=None
        else: J.append((x["arrive"],i,x))
    J.sort(key=lambda a:a[:2]);k=0
    while k<len(J) or run:
        t=min([J[k][0]] if k<len(J) else [r[0] for r in run]) if not run else min([r[0] for r in run]+([J[k][0]] if k<len(J) else []))
        for r in [r for r in run if r[0]==t]: run.remove(r);fv[r[1]]+=r[2]["vram"];fr+=r[2]["ram"]
        while k<len(J) and J[k][0]==t: wait.append(J[k]);k+=1
        wait.sort(key=lambda a:(-a[2]["prio"],a[0],a[1]))
        for w in list(wait):
            x=w[2];gs=[g for g in (range(n) if x["gpu"] is None else [x["gpu"]]) if x["vram"]<=fv[g]]
            if x["ram"]<=fr and gs:
                g=min(gs,key=lambda g:(fv[g]-x["vram"],g));fv[g]-=x["vram"];fr-=x["ram"];run.append((t+x["dur"],g,x));wait.remove(w);res[x["id"]]=(t,g)
            elif t-w[0]>=60: break
    return res""")
json.dump(P,open(os.path.join(ROOT,"data","coding.json"),"w"),ensure_ascii=False,indent=1); print("coding",len(P))
