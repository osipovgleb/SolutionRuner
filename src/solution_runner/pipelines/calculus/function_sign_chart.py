"""Shared task-12 sign charts with arbitrary points and interval-domain arrows."""

from bisect import bisect_right
from math import hypot
import re
from xml.etree import ElementTree as ET

import sympy as sp
from .chart_math_label import label

NS="http://www.w3.org/2000/svg"
ET.register_namespace("",NS)


def _intervals(domain):
    if domain==sp.S.Reals:
        return (sp.Interval(-sp.oo,sp.oo),)
    if isinstance(domain,sp.Interval):
        return (domain,)
    if isinstance(domain,sp.Union) and all(isinstance(s,sp.Interval) for s in domain.args):
        return domain.args
    raise ValueError("the chart domain must be an interval or union of intervals")


def _label(value):
    return re.sub(r"sqrt\(([^()]*)\)",r"√(\1)",str(value)).replace("-","−")


def render(points,signs,*,domain=sp.S.Reals,sign_at=None):
    points=tuple(map(sp.sympify,points));intervals=_intervals(domain)
    if len(signs)!=len(points)+1 or any(s not in (-1,0,1,None) for s in signs):
        raise ValueError("one derivative sign is required between each pair of points")
    if any(p.is_real is not True or p.free_symbols for p in points) or tuple(sorted(set(points)))!=points:
        raise ValueError("chart points must be distinct ordered real constants")
    boundaries={v for span in intervals for v in (span.start,span.end) if v not in (-sp.oo,sp.oo)}
    values=tuple(sorted(set(points)|boundaries))
    positions=tuple(77.467+i*50.426 for i in range(len(values)))
    extra=(max(1,len(values))-2)*50.426
    shift=20 if boundaries else 0
    axis_y=27.712+shift;axis_left=8.145;axis_right=185.667+extra
    width,height=188.5+extra,71.333+shift
    root=ET.Element(f"{{{NS}}}svg",{"width":str(width),"height":str(height),"viewBox":f"6.333 2.281 {width} {height}"})
    def node(tag,**attrs):
        return ET.SubElement(root,f"{{{NS}}}{tag}",{k.replace('_','-'):str(v) for k,v in attrs.items()})
    def text(x,y,value,**attrs):
        n=node("text",x=x,y=y,font_family="Times New Roman,serif",font_size=14,text_anchor="middle",**attrs)
        n.text=_label(value)
    def arrow(a,b,**attrs):
        x1,y1=a;x2,y2=b;dx,dy=x2-x1,y2-y1;length=hypot(dx,dy);ux,uy=dx/length,dy/length
        node("line",x1=x1,y1=y1,x2=x2-2*ux,y2=y2-2*uy,stroke="#143B8F",stroke_width=1,stroke_linecap="round",**attrs)
        shape=((x2,y2),(x2-5*ux-2*uy,y2-5*uy+2*ux),(x2-3.5*ux,y2-3.5*uy),(x2-5*ux+2*uy,y2-5*uy-2*ux))
        node("polygon",points=" ".join(f"{x:.4f},{y:.4f}" for x,y in shape),fill="#143B8F")
    node("title").text="Знаки производной, поведение функции и ограничения области определения"
    node("line",x1=axis_left,y1=axis_y,x2=axis_right,y2=axis_y,stroke="#000000",stroke_width=1.25)
    node("polygon",points=f"{183.281+extra},{axis_y} {177.277+extra},{axis_y-4.5} {192.289+extra},{axis_y} {177.277+extra},{axis_y+4.5}")
    for value,x in zip(values,positions,strict=True):
        included=bool(domain.contains(value))
        marker={"data_boundary_point":value} if value in boundaries else {}
        node("circle",cx=x,cy=axis_y,r=2.692,fill="#000000" if included else "white",stroke="#000000",stroke_width=1,
             data_closed=str(included).lower(),**marker)
        label(root,value,x,44.31+shift,attribute="data-root" if value in points else "data-boundary-label")
    text(11,20+shift,"y′",fill="#0A990A",font_style="italic")
    text(185+extra,42+shift,"x",font_style="italic")
    text(11,56.4+shift,"y",fill="#143B8F",font_style="italic")
    extended=(-sp.oo,*values,sp.oo);bands=[]
    for left,right in zip(extended,extended[1:]):
        sample=(right-1 if left==-sp.oo and right!=sp.oo else left+1 if right==sp.oo and left!=-sp.oo else 0 if left==-sp.oo else (left+right)/2)
        bands.append((sign_at(sample) if sign_at else signs[bisect_right(points,sample)]) if bool(domain.contains(sample)) else None)
    positions_extended=(axis_left,*positions,axis_right)
    for i,sign in enumerate(bands):
        if sign is None:
            continue
        a,b=positions_extended[i:i+2]
        text((a+b)/2,21.5+shift,"+" if sign>0 else "−" if sign<0 else "0",fill="#0A990A",data_sign=sign)
        arrow((a+15,54.927+shift if sign>0 else 40.788+shift),(b-14,40.788+shift if sign>0 else 54.927+shift if sign<0 else 40.788+shift),
              data_direction="increasing" if sign>0 else "decreasing" if sign<0 else "constant")
    for i,(value,x) in enumerate(zip(values,positions,strict=True)):
        if (bands[i],bands[i+1]) not in ((1,-1),(-1,1)) or not bool(domain.contains(value)):
            continue
        kind="max" if bands[i]>bands[i+1] else "min"
        text(x,69+shift,kind,fill="#143B8F",font_style="italic",data_extremum=kind,data_point=value)
    for span in intervals:
        if span.start!=-sp.oo and span.end!=sp.oo:
            left=positions[values.index(span.start)];right=positions[values.index(span.end)]
            baseline=axis_y-3.5
            node("path",d=f"M{left},{baseline} A{(right-left)/2},{baseline-6} 0 0 1 {right},{baseline}",fill="none",stroke="#000000",stroke_width=1,data_domain_span="closed" if not span.left_open and not span.right_open else "interval")
            continue
        endpoints=[]
        if span.start!=-sp.oo:
            endpoints.append((positions[values.index(span.start)],1))
        if span.end!=sp.oo:
            endpoints.append((positions[values.index(span.end)],-1))
        for x,direction in endpoints:
            if len(endpoints)==2:
                end=sum(p[0] for p in endpoints)/2-4*direction
            else:
                end=axis_right-6 if direction>0 else axis_left+14
            node("path",d=f"M{x},{axis_y-3.5} V8 H{end-2*direction}",fill="none",stroke="#000000",stroke_width=1,
                 data_domain_direction="right" if direction>0 else "left")
            node("polygon",points=f"{end},8 {end-5*direction},5.5 {end-5*direction},10.5",fill="#000000")
    return ET.tostring(root,encoding="unicode",xml_declaration=True)
