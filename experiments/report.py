"""Offline check and SVG regeneration. Run with Python 3.9+."""
import csv
import math
from pathlib import Path
from statistics import median
from html import escape

base = Path(__file__).resolve().parent
def read(name):
    with (base / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))

rows, early = read("samples.csv"), read("early.csv")
a,b,d = map(math.radians, (39.90,34.05,116.40+118.24))
km = 6371*math.sqrt(2-2*(math.sin(a)*math.sin(b)+math.cos(a)*math.cos(b)*math.cos(d)))
floor = 2*km/299.792458
assert len(rows)==32 and len(early)==4
assert all(r["first_status"]==r["reuse_status"]=="204" for r in rows)
assert len({(r["node"],r["core"],r["scheme"],r["pair"]) for r in rows})==32
groups = {}
for r in rows:
    phase = "main" if r["node"]=="BGP-09" and int(r["pair"])<=3 else "extra"
    groups.setdefault((phase,r["node"],r["core"],r["scheme"]),[]).append(float(r["reuse_ms"]))
print(f"{km:.1f} km, {floor:.2f} ms")
main = []
for (phase,node,core,scheme),values in groups.items():
    assert len(values)==(3 if phase=="main" else 10)
    print(phase,node,core,scheme,len(values),min(values),median(values),max(values))
    if phase=="main":
        main.append((core+"  /  "+scheme,values))
assert len(main)==4
six = read("six.csv")
assert len(six) == 18 and len(read("regions.csv")) == 8
for i in range(8,14):
    group = [r for r in six if r["node"] == f"BGP-{i:02}"]
    assert len(group) == 3 and len({r["gw_display_ms"] for r in group}) == 1
    warm = [float(r["reuse_ms"]) for r in group if r["reuse_status"]=="204"]
    assert len(warm) == (0 if i == 13 else 3)
    print("GW",i,group[0]["gw_display_ms"],median(warm) if warm else "TLS failure")
for row in read("downloads.csv"):
    mbps = 8*int(row["received_bytes"])/float(row["seconds"])/1e6
    assert abs(mbps-float(row["mbps"]))<0.01
assert [int(r["healthy_count"]) for r in read("failover.csv")] == [4,3,2,1,0]
ink,muted,teal,red = "#122d42","#466073","#007b73","#bf471d"
def start():
    return ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="520" viewBox="0 0 1100 520"><rect width="1100" height="520" rx="20" fill="#f5f8fa"/>']
def label(x,y,t,size=20,color=ink,weight=400,align="start"):
    out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" font-family="Arial,Microsoft YaHei,Noto Sans CJK SC,sans-serif" font-size="{size}" font-weight="{weight}">{escape(str(t))}</text>')
def line(x,y,u,v,color,width=2):
    out.append(f'<path d="M{x} {y} L{u} {v}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')
def save(name):
    (base.parent/"images"/(name+suffix+".svg")).write_bytes("\n".join(out+["</svg>"]).encode("utf8"))
for zh in (True,False):
    suffix = "-zh" if zh else "-en"
    out=start()
    label(44,49,"01   /   BASIC · US 09",18,teal,700)
    label(44,98,"23 ms 够光跑多远？" if zh else "How far can light get in 23 ms?",36,ink,700)
    label(44,142,"假设真空直线往返，设备处理耗时为零" if zh else "Round trip in vacuum, straight through Earth, zero processing time.",22,muted)
    for y,t,v,col in [(226,"23 ms 能到的最远折返点" if zh else "Furthest turnaround in 23 ms",23*299.792458/2,red),(353,"北京到洛杉矶的假想直线" if zh else "Beijing to Los Angeles, straight line",km,teal)]:
        label(48,y-18,t,23,ink,600)
        line(52,y+14,1025,y+14,"#d9e4ea",14)
        line(52,y+14,52+973*v/km,y+14,col,14)
        label(1030,y-18,f"{v:,.0f} km",26,col,700,"end")
    label(44,451,f"2 × {km:,.0f} km ÷ 299.792 km/ms ≈ {floor:.1f} ms",28,ink,700)
    label(44,491,"这是两座城市之间的理论下限。实际测速终点未知。" if zh else "A lower bound for these two cities. The original probe endpoint is unknown.",20,muted)
    save("light")
    out=start()
    label(44,48,"02   /   BASIC · US 09",18,teal,700)
    label(44,95,"同一条线路，两套内核，各测三次" if zh else "One route, two cores, three pairs per setting",34,ink,700)
    label(44,137,"每个圆点是复用连接的第二次请求。短竖线标出中位数，全部返回 204。" if zh else "Dots show second requests on reused connections. Ticks mark medians. All returned 204.",21,muted)
    def X(v):return round(238+v*1.88,2)
    for v in range(0,351,50):
        line(X(v),192,X(v),421,"#d8e3e8",1)
        label(X(v),181,v,17,muted,400,"middle")
    label(1046,181,"中位数 / ms" if zh else "Median / ms",18,muted,600,"end")
    for i,(name,vs) in enumerate(main):
        y=223+i*57
        label(45,y+7,name,21,ink,600)
        line(X(min(vs)),y,X(max(vs)),y,teal,3)
        for j,v in enumerate(vs):
            out.append(f'<circle cx="{X(v)}" cy="{y+(j-1)*8}" r="6" fill="{teal}"/>')
        m=median(vs)
        line(X(m),y-15,X(m),y+15,ink,3)
        label(1046,y+7,f"{m:.1f}",24,ink,700,"end")
    out.append(f'<path d="M{X(23)} 192 V427" stroke="{red}" stroke-width="3" stroke-dasharray="6 6"/>')
    label(44,478,"虚线为 GW 界面读数 23 ms。采样时间未知，未计入统计。" if zh else "Dashed line: GW display, 23 ms. Sample time unknown. Excluded from medians.",21,red,600)
    save("comparison")
