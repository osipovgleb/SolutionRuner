"""Compose exact SymPy constants using self-contained SVG math primitives."""

from xml.etree import ElementTree as ET

import sympy as sp

NS="http://www.w3.org/2000/svg"


def _text(value):
    return str(value).replace('-', '−')


def _parts(value):
    if value.is_Rational:
        if value.q==1:
            return ('text',_text(value))
        fraction=('frac',('text',str(abs(value.p))),('text',str(value.q)))
        return ('seq',('minus',),fraction) if value.p<0 else fraction
    if value==sp.E:
        return ('text','e')
    if value==sp.pi:
        return ('text','π')
    if not value.is_Add and value.could_extract_minus_sign():
        return ('seq',('minus',),_parts(-value))
    if value.func==sp.exp:
        return ('pow',('text','e'),_parts(value.args[0]))
    if value.func==sp.log:
        return ('seq',('text','ln('),_parts(value.args[0]),('text',')'))
    if value.is_Pow:
        base,power=value.args
        if power==sp.Rational(1,2):
            return ('sqrt',_parts(base))
        if base==sp.E:
            return ('pow',('text','e'),_parts(power))
        return ('pow',('seq',('text','('),_parts(base),('text',')')),_parts(power))
    if value.is_Add:
        pieces=[]
        for i,term in enumerate(value.as_ordered_terms()):
            negative=term.could_extract_minus_sign()
            if i or negative:pieces.append(('text',' − ' if negative else ' + '))
            pieces.append(_parts(-term if negative else term))
        return ('seq',*pieces)
    if value.is_Mul:
        numerator,denominator=sp.fraction(value)
        if denominator!=1:
            return ('frac',_parts(numerator),_parts(denominator))
        factors=value.as_ordered_factors();pieces=[]
        for i,factor in enumerate(factors):
            if i:pieces.append(('text','·'))
            pieces.append(_parts(factor))
        return ('seq',*pieces)
    raise ValueError(f"unsupported mathematical chart label: {value}")


def _width(part,size):
    kind,*args=part
    if kind=='text':return max(size*.3,len(args[0])*size*.56)
    if kind=='minus':return size*.56
    if kind=='seq':return sum(_width(x,size) for x in args)
    if kind=='frac':return max(_width(args[0],size*.75),_width(args[1],size*.75))+4
    if kind=='sqrt':return size*.65+_width(args[0],size)
    if kind=='pow':return _width(args[0],size)+_width(args[1],size*.68)
    raise ValueError('unknown math label')


def _draw(parent,part,x,baseline,size):
    kind,*args=part
    def node(tag,**attrs):return ET.SubElement(parent,f'{{{NS}}}{tag}',{k.replace('_','-'):str(v) for k,v in attrs.items()})
    if kind=='text':
        node('text',x=x,y=baseline,font_family='Times New Roman,serif',font_size=size).text=args[0]
    elif kind=='minus':
        node('text',x=x,y=baseline,font_family='Times New Roman,serif',font_size=size,data_fraction_minus='true').text='−'
    elif kind=='seq':
        for child in args:
            _draw(parent,child,x,baseline,size);x+=_width(child,size)
    elif kind=='frac':
        w=_width(part,size);s=size*.75
        _draw(parent,args[0],x+(w-_width(args[0],s))/2,baseline-size*.44,s)
        node('line',x1=x+1,y1=baseline-size*.29,x2=x+w-1,y2=baseline-size*.29,stroke='#000000',stroke_width=.8)
        _draw(parent,args[1],x+(w-_width(args[1],s))/2,baseline+size*.43,s)
    elif kind=='sqrt':
        w=_width(part,size);node('path',d=f'M{x},{baseline-size*.35} l{size*.13},{size*.18} l{size*.16},-{size*.6} H{x+w}',fill='none',stroke='#000000',stroke_width=.8)
        _draw(parent,args[0],x+size*.62,baseline,size)
    elif kind=='pow':
        _draw(parent,args[0],x,baseline,size)
        g=node('g',data_exponent='true');_draw(g,args[1],x+_width(args[0],size),baseline-size*.45,size*.68)


def label(parent,value,x,baseline,*,attribute):
    parts=_parts(sp.sympify(value));w=_width(parts,14)
    group=ET.SubElement(parent,f'{{{NS}}}g',{attribute:str(value)})
    _draw(group,parts,x-w/2,baseline,14)
    return w
