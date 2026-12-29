#!/usr/bin/env python3
"""정답을 아는 그림을 그린다(PIL). 사진 6장은 생성 모델로 만들고 사람이 보고 참/거짓을 정했다."""
import json, os, random, math
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); IM=os.path.join(ROOT,"images","synthetic"); os.makedirs(IM,exist_ok=True)
F="/System/Library/Fonts/AppleSDGothicNeo.ttc"
def f(s): return ImageFont.truetype(F,s)
items=[]
def add(i,kind,imgs,q,gold,grader="vjson"):
    items.append(dict(id=i,domain="vision",kind=kind,system="당신은 게임·영상 제작물의 그림 검수자입니다. 그림에서 실제로 보이는 것만 근거로 답합니다. JSON 하나만 출력합니다.",user=q,images=imgs,gold=gold,grader=grader))
def sv(im,n): im.save(os.path.join(IM,n+".png")); return "images/synthetic/"+n+".png"
# 1 HUD 읽기
im=Image.new("RGB",(1280,720),(58,84,70)); d=ImageDraw.Draw(im)
for k in range(160):
    x=(k*97)%1280;y=(k*61)%720;d.ellipse((x,y,x+60,y+30),fill=(50+(k*7)%30,80+(k*5)%30,60))
d.rectangle((20,20,330,50),fill=(30,30,30)); d.rectangle((22,22,22+int(306*.64),48),fill=(200,50,50)); d.text((130,22),"742 / 1160",font=f(20),fill="white")
d.rectangle((20,58,330,82),fill=(30,30,30)); d.rectangle((22,60,190,80),fill=(60,90,210)); d.text((130,58),"318 / 575",font=f(18),fill="white")
d.text((1090,24),"골드 28,415",font=f(24),fill=(255,220,90)); d.rounded_rectangle((900,90,1260,220),10,fill=(20,24,28)); d.text((916,100),"퀘스트: 잃어버린 등불",font=f(22),fill=(255,230,160)); d.text((916,136),"폐광에서 등불 조각 모으기  5/8",font=f(20),fill="white"); d.text((916,170),"남은 시간  03:47",font=f(20),fill=(255,150,150))
for k in range(6):
    x=430+k*72; d.rectangle((x,640,x+62,702),fill=(35,35,40),outline=(210,190,120),width=2); d.text((x+4,642),str(k+1),font=f(14),fill="white")
    n=[12,0,3,27,0,8][k]
    if n: d.ellipse((x+14,656,x+46,688),fill=[(200,60,60),0,(80,180,220),(120,200,90),0,(220,170,60)][k]); d.text((x+36,680),str(n),font=f(16),fill="white")
p=sv(im,"v01_hud")
add("v01","화면 글자 읽기",[p],'게임 화면의 값을 읽어라. {"hp":현재 체력,"mp":현재 마나,"gold":골드,"quest_done":모은 조각,"quest_total":필요한 조각,"time":"MM:SS","empty_slots":[아래 칸 1~6 중 빈 칸 번호],"slot4":4번 칸의 개수}',dict(hp=742,mp=318,gold=28415,quest_done=5,quest_total=8,time="03:47",empty_slots=[2,5],slot4=27))
# 2 개수
rnd=random.Random(3); im=Image.new("RGB",(1000,700),(236,228,205)); d=ImageDraw.Draw(im); cells=[(c,r) for c in range(8) for r in range(5)]; rnd.shuffle(cells)
kinds=["tree"]*11+["rock"]*7+["chest"]*4
for (c,r),k in zip(cells,kinds):
    x=60+c*120+rnd.randint(-14,14);y=70+r*132+rnd.randint(-14,14)
    if k=="tree": d.rectangle((x-6,y+10,x+6,y+38),fill=(110,75,40)); d.polygon([(x,y-42),(x-32,y+14),(x+32,y+14)],fill=(50,130,60))
    elif k=="rock": d.polygon([(x-30,y+20),(x-20,y-14),(x+8,y-22),(x+30,y),(x+26,y+22)],fill=(135,135,140))
    else: d.rectangle((x-28,y-16,x+28,y+22),fill=(150,90,30),outline=(80,45,10),width=3); d.rectangle((x-6,y-4,x+6,y+8),fill=(250,210,60))
add("v02","개수 세기",[sv(im,"v02_count")],'지도에 놓인 물체의 개수를 세라. {"tree":초록 나무,"rock":회색 바위,"chest":보물 상자}',dict(tree=11,rock=7,chest=4))
# 3,4 UI 결함 / 결함 없음
def ui(bad):
    im=Image.new("RGB",(1100,640),(245,246,248)); d=ImageDraw.Draw(im); d.text((40,24),"설정",font=f(34),fill=(30,30,30))
    L=["저장하기","불러오기","그래픽 품질","조작 키 바꾸기","소리 크기","처음으로"]
    for k,t in enumerate(L):
        x=40+(k%3)*350;y=110+(k//3)*230; b=chr(65+k); d.text((x,y-32),b,font=f(20),fill=(120,120,120))
        w=300; dy=0
        if bad and k==1: dy=26                                   # B: 줄 어긋남
        d.rounded_rectangle((x,y+dy,x+w,y+90+dy),12,fill=(52,98,190))
        if bad and k==3:                                       # D: 글자가 단추 밖으로 넘침
            d.text((x+120,y+26),"조작 키 바꾸기 (고급 설정)",font=f(28),fill=(20,20,20))
        elif bad and k==5: d.text((x+90,y+24),t,font=f(30),fill=(62,108,198))   # F: 글자가 바탕색과 거의 같음
        else:
            tw=d.textlength(t,font=f(30)); d.text((x+(w-tw)/2,y+24+dy),t,font=f(30),fill="white")
    return im
QU='설정 화면의 단추 A~F를 하나씩 검수하라. 결함 종류: "misaligned"(같은 줄의 다른 단추와 높이가 어긋남), "overflow"(글자가 단추 밖으로 나감), "low_contrast"(글자가 바탕과 거의 같은 색이라 안 읽힘). 결함이 없으면 빈 객체. {"defects":{"단추 글자":"결함 종류"}}'
add("v03","화면 결함 찾기",[sv(ui(True),"v03_ui_bad")],QU,dict(defects={"B":"misaligned","D":"overflow","F":"low_contrast"}))
add("v04","결함 없음 판정",[sv(ui(False),"v04_ui_ok")],QU,dict(defects={}))
# 5 두 그림 차이
def room(v):
    im=Image.new("RGB",(900,600),(222,210,190)); d=ImageDraw.Draw(im); d.rectangle((0,400,900,600),fill=(160,120,80))
    d.rectangle((80,80,260,260),fill=(130,190,230),outline=(90,60,30),width=8)
    d.rectangle((330,300,620,330),fill=(110,70,35)); d.rectangle((345,330,365,460),fill=(110,70,35)); d.rectangle((585,330,605,460),fill=(110,70,35))
    d.ellipse((420,262,460,300),fill=(200,50,50) if v==0 else (50,80,200))                    # 컵 색
    if v==0: d.rectangle((520,270,560,300),fill=(60,140,80))                                   # 책 사라짐
    d.rectangle((700,180,830,420),fill=(140,90,50)); d.ellipse((805,295,818,308),fill=(240,210,80))
    cx,cy=480,130; d.ellipse((cx-50,cy-50,cx+50,cy+50),fill="white",outline=(40,40,40),width=5)
    a=math.radians(0 if v==0 else 180); d.line((cx,cy,cx+30*math.sin(a),cy-30*math.cos(a)),fill="black",width=6); d.line((cx,cy,cx+42*math.sin(math.radians(90)),cy),fill="black",width=3)
    d.ellipse((120,440,210,500),fill=(230,170,60)); return im
add("v05","두 그림 견주기",[sv(room(0),"v05_a"),sv(room(1),"v05_b")],'첫째 그림(원본)과 둘째 그림(다시 그린 것)을 물체마다 견주어라. 값은 "same"(같음), "changed"(색·모양·방향이 달라짐), "missing"(둘째에서 사라짐). {"window":"","cup":"","book":"","table":"","door":"","clock":"","cushion":""} — cup은 탁자 위 둥근 것, book은 탁자 위 네모난 것, cushion은 바닥의 노란 것.',dict(window="same",cup="changed",book="missing",table="same",door="same",clock="changed",cushion="same"))
# 6 막대그래프
im=Image.new("RGB",(1000,620),"white"); d=ImageDraw.Draw(im); d.text((40,20),"장면별 그리기 호출 수",font=f(28),fill="black"); vals=[("마을",420),("숲",610),("동굴",280),("성",760),("항구",530)]
for g in range(0,801,200): y=540-g*.55; d.line((90,y,960,y),fill=(215,215,215)); d.text((34,y-12),str(g),font=f(18),fill=(90,90,90))
d.line((90,540-600*.55,960,540-600*.55),fill=(220,40,40),width=3); d.text((800,540-600*.55-28),"예산 600",font=f(18),fill=(220,40,40))
for k,(n,v) in enumerate(vals): x=130+k*165; d.rectangle((x,540-v*.55,x+90,540),fill=(80,130,200)); d.text((x+22,548),n,font=f(22),fill="black")
add("v06","그래프 읽기",[sv(im,"v06_chart")],'그래프를 읽어라. {"over_budget":["예산선을 넘은 장면"],"lowest":"가장 낮은 장면","castle_approx":성의 대략 값}',dict(over_budget=["숲","성"],lowest="동굴",castle_approx=["~",760,35]))
# 7 표 읽고 더하기
im=Image.new("RGB",(900,420),"white"); d=ImageDraw.Draw(im); R=[["자산","삼각형","질감(MB)","상태"],["우물","8,420","12","통과"],["등대","31,750","48","반려"],["나룻배","12,960","24","통과"],["객잔","54,300","96","보류"],["돌다리","19,880","32","통과"]]
for r,row in enumerate(R):
    for c,t in enumerate(row): x=30+c*215;y=20+r*62; d.rectangle((x,y,x+215,y+62),outline=(150,150,150),fill=(235,238,245) if r==0 else "white"); d.text((x+16,y+16),t,font=f(24),fill="black")
add("v07","표 읽고 셈하기",[sv(im,"v07_table")],'표를 읽어라. {"pass_triangles":상태가 통과인 자산들의 삼각형 합,"max_texture":"질감이 가장 큰 자산 이름","rejected":["반려된 자산"]}',dict(pass_triangles=41260,max_texture="객잔",rejected=["등대"]))
# 8 스프라이트 시트
im=Image.new("RGB",(800,800),(40,42,54)); d=ImageDraw.Draw(im)
for n in range(16):
    x=(n%4)*200;y=(n//4)*200; d.rectangle((x,y,x+199,y+199),outline=(90,95,110)); d.text((x+8,y+4),str(n+1),font=f(20),fill=(170,170,180))
    if n+1==11: continue
    s=-1 if n+1==6 else 1; cx=x+100; ph=math.sin(n*math.pi/4)*16
    d.ellipse((cx-22,y+36,cx+22,y+80),fill=(240,200,160)); d.polygon([(cx+20*s,y+52),(cx+40*s,y+60),(cx+20*s,y+68)],fill=(240,200,160)); d.rectangle((cx-20,y+80,cx+20,y+135),fill=(190,60,60) if n+1!=14 else (60,160,80))
    d.line((cx-8,y+135,cx-8+ph,y+185),fill=(70,90,170),width=12); d.line((cx+8,y+135,cx+8-ph,y+185),fill=(70,90,170),width=12)
add("v08","스프라이트 검수",[sv(im,"v08_sheet")],'걷기 동작 스프라이트 16칸(번호는 칸 왼쪽 위)이다. {"empty":[빈 칸],"facing_wrong":[코가 다른 칸들과 반대쪽을 보는 칸],"wrong_color":[윗옷 색이 다른 칸]}',dict(empty=[11],facing_wrong=[6],wrong_color=[14]))
# 9,10 길 이어짐
def maze(open_):
    G=["##########","#S..#....#","###.#.##.#","#...#.#..#","#.###.#.##","#.....#..#","#.#######.","#.#.....##","#...###.E#","##########"]; G=[list(r[:10]) for r in G]
    G[6][9]="#"
    if not open_: G[8][2]="#"
    im=Image.new("RGB",(700,700),"white"); d=ImageDraw.Draw(im)
    for r in range(10):
        for c in range(10):
            ch=G[r][c]; x,y=c*70,r*70
            d.rectangle((x,y,x+69,y+69),fill=(60,62,70) if ch=="#" else (240,236,220))
            if ch=="S": d.ellipse((x+15,y+15,x+55,y+55),fill=(220,50,50))
            if ch=="E": d.ellipse((x+15,y+15,x+55,y+55),fill=(50,90,220))
    from collections import deque
    q=deque([(1,1)]);seen={(1,1)}
    while q:
        r,c=q.popleft()
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            if G[r+a][c+b]!="#" and (r+a,c+b) not in seen: seen.add((r+a,c+b)); q.append((r+a,c+b))
    assert ((8,8) in seen)==open_, "maze"
    return im
for i,o in(("v09",True),("v10",False)):
    add(i,"길 이어짐",[sv(maze(o),i+"_map")],'위에서 본 지도다. 어두운 칸은 벽, 밝은 칸은 길이고 위·아래·왼쪽·오른쪽으로만 움직인다. 빨간 점에서 파란 점까지 갈 수 있는가? {"reachable":true 또는 false}',dict(reachable=o))
C={"p1_kitchen":[("빨간 주전자가 가스레인지 위에 있다",1),("여자는 긴팔 옷을 입었다",0),("여자는 손목시계를 차고 있다",1),("탁자 위에 머그잔이 두 개 있다",0),("창밖은 밝은 한낮이다",0),("여자는 머리를 뒤로 묶었다",1),("주전자의 왼쪽에 은색 냄비가 있다",1),("여자는 카메라를 똑바로 바라본다",0)],
"p2_knight":[("나무통 두 개가 다리 왼쪽에 있다",1),("기사는 카메라를 마주 보고 서 있다",0),("탑 위에 붉은 깃발이 있다",1),("기사는 방패를 들고 있다",0),("해가 지평선 가까이에 있다",1),("기사는 말을 타고 있다",0),("기사는 칼을 차고 있다",1),("다리 위에 사람이 두 명 있다",0)],
"p3_village":[("나무배가 세 척 있다",1),("집의 지붕은 빨간색이다",0),("야자나무가 두 그루 있다",1),("섬 위에 사람이 한 명 서 있다",0),("우물은 돌로 되어 있다",1),("배는 모두 섬의 오른쪽에 모여 있다",0),("땅은 사방이 물로 둘러싸여 있다",1),("집은 2층 건물이다",0)],
"p4_workshop":[("남자는 안경을 썼다",1),("자전거는 바퀴가 위로 가게 뒤집혀 있다",0),("남자는 초록색 앞치마를 둘렀다",1),("자전거 몸체는 빨간색이다",0),("창문은 화면 왼쪽에 있다",1),("남자는 수염이 없다",0),("벽에 공구가 걸려 있다",1),("남자는 장갑을 끼고 있다",0)],
"p5_trail":[("등산객은 주황색 배낭을 멨다",1),("등산객은 카메라 쪽으로 걸어온다",0),("개는 등산객의 오른쪽에 있다",1),("표지판의 흰 화살표는 오른쪽을 가리킨다",0),("표지판은 화면 왼쪽에 있다",1),("개가 두 마리 있다",0),("개의 꼬리는 위로 말려 있다",1),("하늘은 구름 없이 파랗다",0)],
"p6_cafe":[("바리스타는 검은 앞치마를 둘렀다",1),("진열장 위 칸에 크루아상이 세 개 있다",0),("바리스타는 우유를 붓고 있다",1),("바리스타는 안경을 썼다",0),("벽에 칠판이 있다",1),("바리스타의 머리는 긴 금발이다",0),("바리스타는 흰 셔츠를 입었다",1),("바리스타가 든 잔은 투명한 유리잔이다",0)]}
for k,L in C.items():
    add(k[:2],"사진 대조",[f"images/photo/{k}.png"],"기획 글의 문장이 그림과 맞는지 하나씩 판정하라. 맞으면 true, 다르면 false.\n"+"\n".join(f"{n+1}. {t}" for n,(t,_) in enumerate(L))+'\n{"1":true/false, …, "8":true/false}',{str(n+1):bool(v) for n,(_,v) in enumerate(L)})
json.dump(items,open(os.path.join(ROOT,"data","vision.json"),"w"),ensure_ascii=False,indent=1); print("vision",len(items))
