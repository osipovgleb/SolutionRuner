"""Shared task-12 charts handle arbitrary critical points and domain boundaries."""

from xml.etree import ElementTree as ET

import sympy as sp
import math

from solution_runner.pipelines.calculus.function_sign_chart import render


def test_arrow_shafts_end_inside_their_heads():
    root = ET.fromstring(render((4,), (-1, 1), domain=sp.Interval(0, sp.oo)))
    ns = '{http://www.w3.org/2000/svg}'
    children = list(root)
    for i, element in enumerate(children):
        if element.get('data-direction'):
            tip = children[i + 1].get('points').split()[0].split(',')
            distance = math.hypot(float(tip[0]) - float(element.get('x2')), float(tip[1]) - float(element.get('y2')))
            assert 1.9 < distance < 2.1
        if element.get('data-domain-direction'):
            tip_x = float(children[i + 1].get('points').split()[0].split(',')[0])
            shaft_x = float(element.get('d').split('H')[1])
            assert abs(tip_x - shaft_x) == 2


def test_mathematical_point_labels_use_composed_svg_not_plain_slash_or_python_notation():
    points=(sp.Rational(-1,3),sp.log(3),sp.sqrt(2),sp.exp(2))
    root=ET.fromstring(render(points,(1,-1,1,-1,1)))
    labels=root.findall(".//*[@data-root]")
    assert [n.get('data-root') for n in labels]==list(map(str,points))
    ns='{http://www.w3.org/2000/svg}'
    assert labels[0].find('.//'+ns+'line') is not None
    minus=labels[0].find('.//'+ns+"text[@data-fraction-minus='true']")
    assert minus is not None and minus.text=='−'
    assert all(not (n.text or '').startswith('−') for n in labels[0].findall('.//'+ns+'text') if n is not minus)
    assert 'ln' in ''.join(labels[1].itertext())
    assert labels[2].find('.//'+ns+'path') is not None
    assert labels[3].find('.//*[@data-exponent]') is not None
    assert all('/' not in ''.join(n.itertext()) and '**' not in ''.join(n.itertext()) for n in labels)


def test_pi_fraction_labels_put_minus_before_fraction():
    root=ET.fromstring(render((-sp.pi/3,sp.pi/2),(1,-1,1)))
    labels=root.findall('.//*[@data-root]')
    assert 'π' in ''.join(labels[0].itertext())
    assert labels[0].find(".//*[@data-fraction-minus='true']") is not None


def test_more_than_two_points_and_non_extremal_stationary_points():
    root=ET.fromstring(render((-3,-1,0,1,3),(1,-1,-1,1,1,-1)))
    assert len(root.findall(".//*[@data-root]"))==5
    assert len(root.findall(".//*[@data-sign]"))==6
    assert len(root.findall(".//*[@data-direction]"))==6
    extrema=root.findall(".//*[@data-extremum]")
    assert [(n.get('data-point'),n.get('data-extremum')) for n in extrema]==[('-3','max'),('0','min'),('3','max')]


def test_log_domain_draws_open_zero_and_an_angular_arrow_to_the_right_above_the_axis():
    x=sp.Symbol('x',real=True)
    domain=sp.calculus.util.continuous_domain(sp.log(5*x),x,sp.S.Reals)
    root=ET.fromstring(render((),(1,),domain=domain))
    marker=root.find(".//*[@data-boundary-point='0']")
    assert marker is not None and marker.get('data-closed')=='false' and marker.get('fill')=='white'
    arrow=root.find(".//*[@data-domain-direction='right']")
    assert arrow is not None and 'V' in arrow.get('d') and 'H' in arrow.get('d')
    assert len(root.findall(".//*[@data-sign]"))==1
    assert len(root.findall(".//*[@data-direction]"))==1


def test_left_and_bounded_domains_keep_endpoint_inclusion():
    root=ET.fromstring(render((),(-1,),domain=sp.Interval(-sp.oo,2)))
    assert root.find(".//*[@data-domain-direction='left']") is not None
    assert root.find(".//*[@data-boundary-point='2']").get('data-closed')=='true'
    root=ET.fromstring(render((0,),(1,-1),domain=sp.Interval.open(-2,3)))
    arc=root.find(".//*[@data-domain-span='interval']")
    assert arc is not None and ' A' in arc.get('d') and ' V' not in arc.get('d')
    assert not root.findall(".//*[@data-domain-direction]")
    assert len(root.findall(".//*[@data-boundary-point]"))==2
