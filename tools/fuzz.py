import random,sys
seed,w,h,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
r=random.Random(seed);L=["wait 1200"]
def p():
    return r.choice([(r.randint(0,55),r.randint(0,h)),(r.randint(56,540),r.randint(0,h)),(r.randint(0,w),r.randint(0,h)),(r.randint(56,540),r.randint(h-60,h)),(r.randint(0,w),r.randint(0,60))])
for i in range(260):
    k=r.random();x,y=p()
    if k<.35:L.append(f"click {x} {y}")
    elif k<.45:L.append(f"rclick {x} {y}")
    elif k<.65:
        for _ in range(4):L.append(f"wheel {x} {y} {r.choice([-900,-120,-15,15,120,900])}")
    elif k<.75:L.append(f"move {x} {y}")
    elif k<.82:
        L+= [f"move {x} {y}",f"down {x} {y}"]
        for _ in range(4):a,b=p();L.append(f"move {a} {b}")
        L.append(f"up {a} {b}")
    elif k<.88:L.append("key "+r.choice(["escape","k ctrl","down alt","up alt","down","enter","tab","n ctrl","left alt","s alt","pageup","pagedown","1 ctrl","3 ctrl"]))
    elif k<.92:L.append("text "+r.choice(["paula","ção é","@a","> si"]))
    elif k<.95:L.append(f"resize {r.choice([w,w//2,500,320,1200])} {r.choice([h,300,700,1300])}")
    if r.random()<.25:L.append(f"wait {r.choice([30,120,300])}")
L.append("quit");open(out,"w").write("\n".join(L)+"\n")
