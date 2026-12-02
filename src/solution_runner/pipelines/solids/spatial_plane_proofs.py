"""Keep the parent plane-perpendicularity and section projection methods."""

from ..probability.common import line
from ..quadrilaterals.parallelogram.rectangle_proofs import bracket, value
from .spatial_distance_proofs import parts
from .spatial_metric_proofs import picture


def prism_midpoint_skew(m, pictures):
    q = m.q
    first = (
        "<p>Обозначим середину ребра AB через H. В равностороннем треугольнике ABC медиана CH перпендикулярна AB. Она перпендикулярна также боковым рёбрам, поэтому H — проекция C на плоскость ABB₁. Проекция B₁C на эту плоскость — прямая B₁H.</p>"
        "<center>" + picture(pictures) + "</center>"
        "<p>Пусть a — ребро призмы, K — точка пересечения BM и HB₁. Тогда AM = BH = a/2 и AB = BB₁ = a. Прямоугольные треугольники ABM и BB₁H равны по двум катетам, поэтому ∠HBK = ∠HB₁B. Углы HB₁B и B₁HB в сумме дают 90°. Значит, в треугольнике BHK угол при K прямой и BM ⟂ HB₁. По теореме о трёх перпендикулярах BM ⟂ B₁C.</p>"
        "<center>" + pictures["image_2"] + "</center>"
    )
    second = (
        "<p>Прямая BM перпендикулярна двум пересекающимся прямым HB₁ и B₁C плоскости HB₁C. Опустим из K перпендикуляр KL на B₁C. Общий перпендикуляр KL даёт искомое расстояние.</p>"
        "<p>Пусть α — острый угол HBM. Из прямоугольных треугольников ABM и HBK получаем:</p>"
        + line(r"MB=B_1H=\frac{a\sqrt{5}}{2}=" + value(q["B1H"]))
        + line(
            r"\sin\alpha=\frac{AM}{MB}=\frac{1}{\sqrt{5}},\qquad HK=HB\sin\alpha="
            + value(q["HK"])
        )
        + line(r"B_1K=B_1H-HK=" + value(q["B1K"]))
        + "<p>Прямоугольные треугольники B₁LK и B₁HC подобны по общему углу при B₁.</p>"
        + "<center>"
        + pictures["image_3"]
        + "</center>"
        + line(r"\frac{KL}{HC}=\frac{B_1K}{B_1C}")
        + line(
            r"HC=\frac{a\sqrt{3}}{2}="
            + value(q["CH"])
            + r",\qquad B_1C=a\sqrt{2}="
            + value(q["B1C"])
        )
        + line(r"KL=\frac{B_1K\cdot HC}{B_1C}=" + value(m.answer))
    )
    coordinate = (
        "<p>Возьмём начало координат в середине AB. Ось x направим к B, ось y — к C, ось z — вдоль AA₁. Тогда:</p>"
        + line(
            r"B(a/2;0;0),\quad M(-a/2;0;a/2),\quad B_1(a/2;0;a),\quad C(0;a\sqrt{3}/2;0)"
        )
        + line(
            r"\overrightarrow{BM}=(-a;0;a/2),\qquad\overrightarrow{CB_1}=(a/2;-a\sqrt{3}/2;a)"
        )
        + line(r"\overrightarrow{BM}\cdot\overrightarrow{CB_1}=-a^2/2+a^2/2=0")
    )
    coordinate_distance = (
        "<p>Через MB проведём плоскость, параллельную B₁C. Её нормаль с координатами (3; 5√3; 6) перпендикулярна обоим направляющим векторам. Подставим координаты B.</p>"
        + line(r"3x+5\sqrt{3}y+6z=\frac{3a}{2}")
        + "<p>Искомое расстояние равно расстоянию от C до этой плоскости.</p>"
        + line(
            r"d=\frac{|15a/2-3a/2|}{\sqrt{9+75+36}}=\frac{6a}{\sqrt{120}}="
            + value(m.answer)
        )
    )
    return (
        parts(first, second)
        + "<p><b>Координатный способ</b></p><center>"
        + pictures["image_4"]
        + "</center>"
        + parts(coordinate, coordinate_distance)
    )


def tetrahedron_midpoint_skew(m, pictures):
    q = m.q
    first = "<p>В правильном тетраэдре вершина M проецируется в центр O равностороннего треугольника ABC. Проекция CM на плоскость ABC — прямая CO. На ней лежит высота треугольника из C, поэтому CO ⟂ AB. По теореме о трёх перпендикулярах CM ⟂ AB.</p>"
    second = (
        "<p>Обозначим середины AB и CO через N и P. В треугольнике CMO отрезок LP — средняя линия, поэтому LP ∥ MO. Проведём через AL плоскость APL, параллельную MO. Проекция MO на неё пересекает AL, поскольку AL и LP непараллельны. Значит, искомое расстояние равно расстоянию от O до плоскости APL.</p>"
        "<center>" + picture(pictures) + "</center>"
        "<p>Опустим из O перпендикуляр OH на прямую AP. В плоскости APL через H проходит прямая, параллельная LP. Она перпендикулярна основанию ABC, а значит, и OH. Поэтому OH перпендикулярен плоскости APL.</p>"
        "<center>" + pictures["image_2"] + "</center>"
        "<p>Центр O делит медиану CN в отношении 2 к 1, считая от C. Точка P делит CO пополам.</p>"
        + line(r"CP=PO=ON=\frac{CN}{3}=\frac{a}{2\sqrt{3}}=" + value(q["OP"]))
        + line(
            r"PN=PO+ON=" + value(q["PN"]) + r",\qquad AN=\frac{a}{2}=" + value(q["AN"])
        )
        + line(r"AP=\sqrt{AN^2+PN^2}=" + value(q["AP"]))
        + "<p>Угол OPH равен углу APN. Выразим синус этого угла из прямоугольных треугольников OPH и APN.</p>"
        + line(r"\frac{OH}{OP}=\frac{AN}{AP}")
        + line(r"OH=OP\cdot\frac{AN}{AP}=" + value(m.answer))
    )
    return "<p>Обозначим ребро тетраэдра через a.</p>" + parts(first, second)


def _two_methods(pictures, geometry, coordinates):
    return (
        "<center>"
        + picture(pictures)
        + "</center>"
        + geometry
        + "<p><b>Координатный способ</b></p>"
        + "<center>"
        + pictures["image_2"]
        + "</center>"
        + coordinates
    )


def square_parallel_face(m, pictures):
    q = m.q
    first = "<p>Обозначим точки пересечения плоскости α с AB и SB через M и L. Поскольку α параллельна BC, линии её пересечения с гранями ABCD и SBC параллельны BC. Поэтому MN ∥ AD и KL ∥ BC.</p>"
    if m.names[0] == "AB":
        first += "<p>Четырёхугольник DNMA — прямоугольник. Поэтому AM = DN и MB = NC, откуда AM : MB = DN : NC.</p>"
    else:
        first += "<p>По подобию треугольников SKL и SCB получаем SL : LB = SK : KC.</p>"
    second = (
        "<p>По условию DN : NC = SK : KC, поэтому KN ∥ SD. Прямые KN и NM соответственно параллельны SD и DA. Значит, плоскость α параллельна SDA. Проекция SA на α пересекает KN, поскольку SA и KN имеют разные направления. Искомое расстояние равно расстоянию между плоскостями.</p>"
        "<p>Пусть P и H — середины AD и BC. В сечении SPH опустим из H перпендикуляр HT на SP. Прямая AD перпендикулярна SPH, поэтому HT перпендикулярна и AD, и SP. Значит, HT перпендикулярна плоскости SDA.</p>"
        "<p>Обозначим середины MN и KL через Q и R. Тогда PQ : QH = SR : RH = DN : NC, поэтому QR ∥ SP. Перпендикуляр из T до QR составляет от HT ту же долю, что PQ от PH.</p>"
        + line(r"PH=AB=" + value(q["a"]))
        + line(r"SP=SH=\sqrt{SA^2-\left(\frac{AB}{2}\right)^2}=" + value(q["l"]))
        + "<p>Выразим HT из прямоугольных треугольников SHT и PHT.</p>"
        + line(r"PH^2-PT^2=HT^2=SH^2-(SP-PT)^2")
        + line(r"PT=\frac{PH^2}{2SP}=" + value(q["PT"]))
        + line(r"HT=\sqrt{PH^2-PT^2}=" + value(q["HT"]))
        + line(
            r"d=HT\cdot\frac{PQ}{PH}="
            + value(q["HT"])
            + r"\cdot"
            + value(q["fraction"])
            + "="
            + value(m.answer)
        )
        + "<p>Можно найти HT через площадь треугольника SPH. Высота к PH равна высоте пирамиды h.</p>"
        + line(r"h=\sqrt{SA^2-\frac{AB^2}{2}}=" + value(q["H"]))
        + line(r"HT=\frac{PH\cdot h}{SP}=" + value(q["HT"]))
    )
    return "<center>" + picture(pictures) + "</center>" + parts(first, second)


def cube_face_centres(m, pictures):
    first = (
        "<p>Обозначим центр верхней грани через O₃. Прямая A₁O₁ лежит в диагональной плоскости AA₁C₁C. Точка O₂ — середина диагонали CD₁, поэтому прямая B₁O₂ лежит в плоскости CB₁D₁. Эти плоскости пересекаются по CO₃.</p>"
        "<center>" + picture(pictures) + "</center>"
        "<p>Отрезки A₁O₃ и O₁C равны и параллельны, поэтому A₁O₃CO₁ — параллелограмм и A₁O₁ ∥ CO₃. Точка B₁ лежит вне плоскости AA₁C₁C. Значит, B₁O₂ пересекает эту плоскость только на CO₃ и не параллельна A₁O₁. Следовательно, прямые скрещиваются.</p>"
    )
    second = (
        "<p>Обозначим ребро куба через a. Начало координат поместим в A₁, оси направим вдоль A₁D₁, A₁B₁ и A₁A.</p>"
        "<center>"
        + pictures["image_2"]
        + "</center>"
        + line(
            r"A_1=(0;0;0),\quad O_1=(a/2;a/2;a),\quad B_1=(0;a;0),\quad O_2=(a;a/2;a/2)"
        )
        + "<p>Возьмём M на A₁O₁ и N на B₁O₂. Пусть A₁M и B₁N заданы векторами, полученными умножением направляющих векторов на k и m соответственно.</p>"
        + line(
            r"\overrightarrow{MN}=\overrightarrow{A_1B_1}+k\overrightarrow{O_1A_1}+m\overrightarrow{B_1O_2}"
        )
        + line(
            r"\overrightarrow{MN}=a\left(-\frac{k}{2}+m;1-\frac{k}{2}-\frac{m}{2};-k+\frac{m}{2}\right)"
        )
        + "<p>Приравняем к нулю скалярные произведения с направлениями (−1; −1; −2) и (2; −1; 1).</p>"
        + line(r"\begin{cases}6k-3m=2\\-3k+6m=2\end{cases}\iff k=m=\frac{2}{3}")
        + line(
            r"\overrightarrow{MN}=\frac{a}{3}(1;1;-1),\qquad MN=\frac{a\sqrt{3}}{3}="
            + value(m.answer)
        )
    )
    geometry = (
        "<p><b>Геометрический способ пункта б)</b></p>"
        "<p>Плоскость CB₁D₁ содержит B₁O₂ и параллельна A₁O₁. Проекция A₁O₁ на эту плоскость пересекает B₁O₂, поскольку прямые имеют разные направления. Поэтому искомое расстояние равно расстоянию от O₁ до CB₁D₁.</p>"
        "<p>Опустим высоту O₁H на гипотенузу CO₃ прямоугольного треугольника CO₁O₃. Диагональ B₁D₁ перпендикулярна и A₁C₁, и вертикали O₁O₃, поэтому она перпендикулярна всей диагональной плоскости, в том числе O₁H. Следовательно, O₁H перпендикулярна CB₁D₁.</p>"
        + line(
            r"O_1O_3=a,\qquad O_1C=\frac{a}{\sqrt{2}},\qquad CO_3=\sqrt{a^2+\frac{a^2}{2}}=\frac{a\sqrt{6}}{2}"
        )
        + line(
            r"O_1H=\frac{O_1O_3\cdot O_1C}{CO_3}=\frac{a}{\sqrt{3}}=" + value(m.answer)
        )
    )
    return parts(first, second) + geometry


def cube_parallel_planes(m, pictures):
    a = value(m.q["a"])
    first = (
        "<p>Докажем, что диагональ куба AC₁ перпендикулярна обеим плоскостям. Её проекция на ABCD — диагональ AC, перпендикулярная BD. Её проекция на ADD₁A₁ — диагональ AD₁, перпендикулярная DA₁. По теореме о трёх перпендикулярах AC₁ перпендикулярна BD и DA₁, а значит, плоскости A₁BD.</p>"
        "<p>Симметрия относительно центра куба переводит A₁BD в B₁D₁C и сохраняет прямую AC₁. Поэтому плоскость B₁D₁C тоже перпендикулярна AC₁. Плоскости различны, поскольку C лежит вне плоскости A₁BD: та пересекает основание по BD.</p>"
        "<center>" + picture(pictures) + "</center>"
    )
    second = (
        "<p>Пусть O и O₁ — центры нижней и верхней граней. В диагональном сечении AA₁C₁C плоскости пересекают AC₁ в точках E и F, лежащих на A₁O и CO₁ соответственно. Искомое расстояние равно EF.</p>"
        "<p>Обозначим ребро куба через a. Выразим высоту AE прямоугольного треугольника AA₁O через его площадь. По симметрии C₁F = AE.</p>"
        + line(
            r"AO=\frac{a\sqrt{2}}{2},\qquad A_1O=\sqrt{a^2+AO^2}=\frac{a\sqrt{6}}{2}"
        )
        + line(r"AE=\frac{AA_1\cdot AO}{A_1O}=\frac{a}{\sqrt{3}}")
        + line(r"EF=AC_1-2AE=a\sqrt{3}-\frac{2a}{\sqrt{3}}=\frac{a}{\sqrt{3}}")
        + line(r"EF=\frac{" + a + r"}{\sqrt{3}}=" + value(m.answer))
    )
    volume = (
        "<p><b>Способ через объём</b></p>"
        "<p>Прямые BD и B₁D₁ параллельны, как и BA₁ и CD₁. Это две пары пересекающихся прямых в данных плоскостях, поэтому плоскости параллельны.</p>"
        "<p>Выразим объём тетраэдра CA₁BD двумя способами. Высота к грани CBD равна a. Высота к грани A₁BD равна искомому расстоянию d, так как C лежит в плоскости B₁D₁C. Треугольник A₁BD равносторонний со стороной a√2.</p>"
        + line(
            r"S_{CBD}=\frac{a^2}{2},\qquad S_{A_1BD}=\frac{(a\sqrt{2})^2\sqrt{3}}{4}=\frac{a^2\sqrt{3}}{2}"
        )
        + line(r"\frac{1}{3}S_{CBD}\cdot a=\frac{1}{3}S_{A_1BD}\cdot d")
        + line(r"d=\frac{a}{\sqrt{3}}=\frac{" + a + r"}{\sqrt{3}}=" + value(m.answer))
    )
    return parts(first, second) + volume


def box_perpendicular_lines(m, pictures):
    a, b = (value(m.q[key]) for key in ("a", "b"))
    first = "<p>Обозначим AB = AA₁ через a, а AD через b. Грань ABB₁A₁ — квадрат. Его диагонали A₁B и AB₁ перпендикулярны, а AD перпендикулярна всей грани. Поэтому A₁B перпендикулярна плоскости AB₁D, в частности прямой B₁D.</p>"
    second = (
        "<p>Пусть O — центр квадрата, а H — основание перпендикуляра из O на B₁D. Отрезок OH лежит в плоскости AB₁D и перпендикулярен также A₁B. Он соединяет данные прямые и даёт искомое расстояние.</p>"
        "<p>Прямоугольные треугольники B₁HO и B₁AD подобны по общему углу при B₁.</p>"
        + line(
            r"B_1O=\frac{a}{\sqrt{2}},\qquad B_1D=\sqrt{2a^2+b^2}="
            + value(m.q["diagonal"])
        )
        + line(r"\frac{OH}{AD}=\frac{B_1O}{B_1D},\qquad OH=\frac{ab}{\sqrt{4a^2+2b^2}}")
        + line(
            r"OH=\frac{"
            + a
            + r"\cdot "
            + b
            + r"}{\sqrt{4\cdot "
            + bracket(m.q["a"])
            + r"^2+2\cdot "
            + bracket(m.q["b"])
            + "^2}}="
            + value(m.answer)
        )
    )
    coordinate_first = (
        "<p>Возьмём начало координат в B. Ось x направим вдоль BA, ось y — вдоль BC, ось z — вдоль BB₁.</p>"
        + line(r"A_1(a;0;a),\qquad B_1(0;0;a),\qquad D(a;b;0)")
        + line(r"\overrightarrow{BA_1}=(a;0;a),\qquad\overrightarrow{B_1D}=(a;b;-a)")
        + line(r"\overrightarrow{BA_1}\cdot\overrightarrow{B_1D}=a^2-a^2=0")
    )
    coordinate_second = (
        "<p>Проведём через B₁D плоскость, параллельную A₁B. Вектор с координатами (−b; 2a; b) перпендикулярен обоим направляющим векторам. Подставим координаты B₁.</p>"
        + line(r"-bx+2ay+bz=ab")
        + "<p>Проекция A₁B на эту плоскость пересекает B₁D, поскольку их направления различны. Поэтому искомое расстояние равно расстоянию от B до плоскости.</p>"
        + line(r"d=\frac{ab}{\sqrt{2b^2+4a^2}}=" + value(m.answer))
    )
    return _two_methods(
        pictures, parts(first, second), parts(coordinate_first, coordinate_second)
    )


def perpendicular_prism(m, pictures):
    a, b = (value(m.q[key]) for key in ("a", "b"))
    first = "<p>Ребро B₁C₁ перпендикулярно C₁A₁ как катет прямоугольного треугольника и перпендикулярно C₁C, поскольку призма прямая. Значит, B₁C₁ перпендикулярно плоскости ACA₁. Диагонали CA₁ и AC₁ квадрата перпендикулярны. Поэтому CA₁ перпендикулярна двум пересекающимся прямым AC₁ и B₁C₁ плоскости AB₁C₁, а значит, всей плоскости. В частности, CA₁ перпендикулярна AB₁.</p>"
    second = (
        "<p>Пусть M — точка пересечения диагоналей квадрата. Искомое расстояние равно длине перпендикуляра из M к AB₁. Так как M — середина AC₁, по подобию прямоугольных треугольников этот перпендикуляр вдвое короче высоты из C₁ к гипотенузе AB₁.</p>"
        + line(r"AC_1=AC\sqrt{2},\qquad C_1B_1=BC")
        + line(r"AB_1=\sqrt{2AC^2+BC^2}=" + value(m.q["AB1"]))
        + "<p>Выразим высоту из C₁ через площадь прямоугольного треугольника AB₁C₁.</p>"
        + line(
            r"d=\frac{AC_1\cdot C_1B_1}{2AB_1}=\frac{"
            + a
            + r"\sqrt{2}\cdot"
            + b
            + r"}{2\cdot"
            + value(m.q["AB1"])
            + "}="
            + value(m.answer)
        )
    )
    if m.names == ("converse",):
        first = (
            "<p>Ребро B₁C₁ перпендикулярно C₁A₁ как катет прямоугольного треугольника, а также перпендикулярно C₁C, поскольку призма прямая. Значит, B₁C₁ перпендикулярно грани ACC₁A₁ и AC₁ — ортогональная проекция AB₁ на эту грань.</p>"
            "<p>По условию AB₁ ⟂ CA₁. По теореме о трёх перпендикулярах его проекция AC₁ тоже перпендикулярна CA₁. Прямоугольник с перпендикулярными диагоналями является квадратом, поэтому AA₁ = AC.</p>"
        )
        second = (
            "<p>Прямая CA₁ перпендикулярна двум пересекающимся прямым AC₁ и B₁C₁, поэтому перпендикулярна плоскости AB₁C₁. Перпендикуляр из M к AB₁ — общий перпендикуляр, где M — точка пересечения диагоналей квадрата.</p>"
            + second.replace(
                "Пусть M — точка пересечения диагоналей квадрата. Искомое расстояние равно длине перпендикуляра из M к AB₁. ",
                "",
            )
        )
        return "<center>" + picture(pictures) + "</center>" + parts(first, second)
    coordinate = (
        "<p>Поместим начало координат в точку C и направим оси вдоль CB, CA и CC₁. Обозначим AC через a, BC через b. Так как ACC₁A₁ — квадрат, CC₁ = a.</p>"
        + line(r"A(0;a;0),\quad A_1(0;a;a),\quad B_1(b;0;a)")
        + line(r"\overrightarrow{CA_1}=(0;a;a),\qquad\overrightarrow{AB_1}=(b;-a;a)")
        + line(r"\overrightarrow{CA_1}\cdot\overrightarrow{AB_1}=-a^2+a^2=0")
    )
    coordinate_distance = (
        "<p>Проведём через AB₁ плоскость, параллельную CA₁. Вектор с координатами (2a; b; −b) перпендикулярен направляющим векторам обеих прямых. Он задаёт нормаль к этой плоскости. Подставим координаты A.</p>"
        + line(r"2ax+by-bz=ab")
        + "<p>Искомое расстояние равно расстоянию от точки C до этой плоскости.</p>"
        + line(r"d=\frac{ab}{\sqrt{(2a)^2+b^2+b^2}}=" + value(m.answer))
    )
    return _two_methods(
        pictures, parts(first, second), parts(coordinate, coordinate_distance)
    )


def cube_face_diagonals(m, pictures):
    first = "<p>Прямые BC₁ и AD₁ параллельны. Треугольник ACD₁ равносторонний, поскольку его стороны — диагонали квадратных граней куба. Значит, угол между прямыми AC и BC₁ равен углу CAD₁, то есть 60°.</p>"
    second = (
        "<p>Прямые AC и BC₁ лежат в параллельных плоскостях ACD₁ и BC₁A₁. Их параллельность следует из равенства направлений AC и A₁C₁, AD₁ и BC₁. Проекция BC₁ на плоскость ACD₁ пересекает AC под углом 60°. Поэтому расстояние между прямыми равно расстоянию между плоскостями.</p>"
        "<p>Обозначим ребро куба через a, центры равносторонних треугольников ACD₁ и BC₁A₁ — через O и O₁. Точки D и B₁ равноудалены от вершин каждого из этих треугольников. Поэтому прямая DB₁ проходит через O и O₁ перпендикулярно плоскостям.</p>"
        + line(
            r"V_{DACD_1}=\frac{a^3}{6},\qquad S_{ACD_1}=\frac{(a\sqrt{2})^2\sqrt{3}}{4}"
        )
        + line(r"DO=\frac{3V_{DACD_1}}{S_{ACD_1}}=\frac{a}{\sqrt{3}}")
        + "<p>По симметрии B₁O₁ = DO. Эти два отрезка укладываются на диагонали DB₁ с противоположных концов.</p>"
        + line(r"OO_1=DB_1-DO-B_1O_1=a\sqrt{3}-\frac{2a}{\sqrt{3}}=\frac{a}{\sqrt{3}}")
        + line(r"OO_1=\frac{" + value(m.q["a"]) + r"}{\sqrt{3}}=" + value(m.answer))
    )
    coordinate = (
        "<p>Поместим начало координат в точку B, оси направим вдоль BA, BC и BB₁. При длине ребра a получаем:</p>"
        + line(r"A(a;0;0),\quad C(0;a;0),\quad C_1(0;a;a)")
        + line(r"\overrightarrow{AC}=(-a;a;0),\qquad\overrightarrow{BC_1}=(0;a;a)")
        + line(
            r"\cos\varphi=\frac{|\overrightarrow{AC}\cdot\overrightarrow{BC_1}|}{|\overrightarrow{AC}|\cdot|\overrightarrow{BC_1}|}=\frac{a^2}{2a^2}=\frac12"
        )
        + line(r"\varphi=60^{\circ}")
    )
    coordinate_distance = (
        "<p>Плоскость через AC, параллельная BC₁, имеет нормаль с координатами (1; 1; −1). Подстановка координат A даёт её уравнение:</p>"
        + line("x+y-z=a")
        + "<p>Расстояние между прямыми равно расстоянию от точки B до этой плоскости.</p>"
        + line(
            r"\rho=\frac{|0+0-0-a|}{\sqrt{1^2+1^2+(-1)^2}}=\frac{a}{\sqrt{3}}="
            + value(m.answer)
        )
    )
    return _two_methods(
        pictures, parts(first, second), parts(coordinate, coordinate_distance)
    )


def dihedral_face(m, pictures):
    q = m.q
    ab, ac, bc = (value(q[key]) for key in ("AB", "AC", "BC"))
    base = (
        "<p>В прямой призме боковые рёбра перпендикулярны основанию. Поэтому расстояния между ними равны длинам соответствующих сторон основания, а линейный угол двугранного угла при ребре AA₁ — угол BAC.</p>"
        + line(r"AB=" + ab + r",\quad AC=" + ac + r",\quad\angle BAC=60^{\circ}")
        + "<p>По теореме косинусов найдём третью сторону основания.</p>"
        + line(r"BC^2=AB^2+AC^2-2AB\cdot AC\cos60^{\circ}=AB^2+AC^2-AB\cdot AC")
        + line(
            r"BC=\sqrt{"
            + bracket(q["AB"])
            + "^2+"
            + bracket(q["AC"])
            + r"^2-"
            + bracket(q["AB"])
            + r"\cdot"
            + bracket(q["AC"])
            + "}="
            + bc
        )
    )
    first = base
    if m.names == ("angle",):
        first += (
            "<p>Пусть h — высота призмы. Тогда A₁C₁ = AC, а по теореме Пифагора BA₁² = AB² + h² и BC₁² = BC² + h².</p>"
            + line(
                r"\cos\angle BA_1C_1=\frac{BA_1^2+A_1C_1^2-BC_1^2}{2BA_1\cdot A_1C_1}"
            )
            + line(
                r"\cos\angle BA_1C_1=\frac{AB^2+AC^2-BC^2}{2\sqrt{AB^2+h^2}\cdot AC}=\frac{AB}{2\sqrt{AB^2+h^2}}<\frac12"
            )
            + "<p>Косинус убывает на промежутке от 0° до 180°, поэтому угол BA₁C₁ больше 60°.</p>"
        )
    second = (
        "<p>Опустим высоту AH на BC. Отрезок AH перпендикулярен BC и направлению бокового ребра BB₁. Значит, AH перпендикулярен плоскости BC₁C. Прямая AA₁ параллельна BB₁, поэтому расстояние от неё до плоскости BC₁C равно AH.</p>"
        + "<p>Выразим удвоенную площадь треугольника ABC через две стороны и угол между ними, а затем через сторону BC и высоту AH.</p>"
        + line(r"2S_{ABC}=AB\cdot AC\sin60^{\circ}=" + value(q["double_area"]))
        + line(
            r"AH=\frac{2S_{ABC}}{BC}=\frac{"
            + value(q["double_area"])
            + "}{"
            + bc
            + "}="
            + value(m.answer)
        )
    )
    return "<center>" + picture(pictures) + "</center>" + parts(first, second)


def vertical_face(m, pictures):
    first = (
        "<p>Пусть K — середина BC. В равностороннем треугольнике ABC медиана AK является высотой, поэтому AK ⟂ BC. Боковое ребро BB₁ перпендикулярно основанию. Следовательно, AK перпендикулярна и направлению BB₁, а значит, плоскости BCC₁. Прямая AA₁ параллельна этой плоскости, поэтому расстояние между ними равно AK.</p>"
        "<p>Пусть P — середина диагонали BC₁ прямоугольника BCC₁B₁. Отрезок KP параллелен BB₁. Перенесём AK на вектор KP. Получим отрезок от прямой AA₁ до точки P на BC₁, перпендикулярный обеим прямым. Его длина равна AK, поэтому оба расстояния совпадают.</p>"
    )
    second = (
        "<p>В прямоугольном треугольнике ABK катет BK равен половине AB. Применим теорему Пифагора:</p>"
        + line(r"AK=\sqrt{AB^2-\left(\frac{AB}{2}\right)^2}=\frac{AB\sqrt{3}}{2}")
        + line(r"AK=\frac{" + bracket(m.q["a"]) + r"\sqrt{3}}{2}=" + value(m.answer))
    )
    return "<center>" + picture(pictures) + "</center>" + parts(first, second)


def tangent_height(m, pictures):
    q = m.q
    first = "<p>Пусть O — точка пересечения AC и BD. Диагонали квадрата перпендикулярны: AC ⟂ BD. Кроме того, MO перпендикулярна основанию, поэтому AC ⟂ MO. Следовательно, AC ⟂ (MDB). Плоскость ACL содержит прямую AC, перпендикулярную плоскости MDB, поэтому эти плоскости перпендикулярны.</p>"
    second = (
        "<p>Обозначим угол между DM и AL через α. OL — средняя линия треугольника BDM, поэтому OL ∥ DM и угол ALO равен α. Из AC ⟂ (MDB) следует OA ⟂ OL, то есть треугольник AOL прямоугольный:</p>"
        + line(
            r"OA=OD=\frac{AB}{\sqrt{2}}=\frac{"
            + value(q["a"])
            + r"}{\sqrt{2}}="
            + value(q["R"])
        )
        + line(r"\tan\alpha=" + value(q["tangent"]))
        + line(r"OL=\frac{OA}{\tan\alpha}")
        + line(
            r"OL=\frac{"
            + value(q["R"])
            + "}{"
            + value(q["tangent"])
            + "}="
            + value(q["OL"])
        )
        + "<p>По свойству средней линии найдём боковое ребро, а затем высоту MO из прямоугольного треугольника MOD:</p>"
        + line(r"MD=2OL=2\cdot " + bracket(q["OL"]) + "=" + value(q["e"]))
        + line(r"MO=\sqrt{MD^2-OD^2}")
        + line(
            r"MO=\sqrt{"
            + bracket(q["e"])
            + "^2-"
            + bracket(q["R"])
            + "^2}="
            + value(q["H"])
        )
    )
    return picture(pictures) + parts(first, second)


def _hex_perpendicular(m):
    y, z, w, plane = m.names
    opposite = "ABCDEF"[("ABCDEF".index(y) + 3) % 6]
    lower, vertical = plane[0], plane[1]
    top = z + "_1" + w + "_1"
    base = opposite + y
    return (
        "<p>В правильном шестиугольнике "
        + base
        + " ∥ "
        + z
        + w
        + " и "
        + base
        + " ⟂ "
        + lower
        + vertical
        + ". Поэтому "
        + top.replace("_1", "₁")
        + " ⟂ "
        + lower
        + vertical
        + ". Эта горизонтальная прямая также перпендикулярна вертикальному ребру "
        + vertical
        + "₁"
        + vertical
        + ". Следовательно, "
        + top.replace("_1", "₁")
        + " перпендикулярна плоскости "
        + plane.replace("_1", "₁")
        + ". Она лежит в плоскости "
        + y
        + top.replace("_1", "₁")
        + ", поэтому требуемые плоскости перпендикулярны.</p>"
    )


def hex_prism(m, pictures):
    q = m.q
    y, z, w, _ = m.names
    opposite = "ABCDEF"[("ABCDEF".index(y) + 3) % 6]
    top = z + "_1" + w + "_1"
    base = opposite + y
    leg = y + z + "_1"
    foot = m.symbols.get("foot", "lower")
    height = y + "H" if foot == "upper" else z + "_1H"
    proof = _hex_perpendicular(m)
    small = z + "_1H" if foot == "upper" else y + "H"
    second = (
        pictures.get("image_2", "")
        + "<p>Прямая "
        + base
        + " параллельна "
        + top.replace("_1", "₁")
        + " и содержит точку "
        + y
        + ". Обозначим сторону основания через a, высоту призмы через h. Искомое расстояние равно высоте равнобедренной трапеции "
        + opposite
        + w
        + "₁"
        + z
        + "₁"
        + y
        + ". Проведём "
        + height.replace("_1", "₁")
        + " перпендикулярно её основаниям. Разность оснований делится поровну между двумя прямоугольными треугольниками:</p>"
        + line(base + r"=2a=2\cdot " + value(q["a"]) + "=" + value(2 * q["a"]))
        + line(top + "=a=" + value(q["a"]))
        + line(
            leg
            + r"=\sqrt{a^2+h^2}=\sqrt{"
            + bracket(q["a"])
            + "^2+"
            + bracket(q["H"])
            + "^2}="
            + value(q["leg"])
        )
        + line(small + r"=\frac{" + base + "-" + top + "}{2}")
        + line(
            small
            + r"=\frac{"
            + value(2 * q["a"])
            + "-"
            + value(q["a"])
            + "}{2}="
            + value(q["offset"])
        )
        + "<p>По теореме Пифагора найдём высоту:</p>"
        + line(height + r"=\sqrt{" + leg + "^2-" + small + "^2}")
        + line(
            height
            + r"=\sqrt{"
            + bracket(q["leg"])
            + "^2-"
            + bracket(q["offset"])
            + "^2}="
            + value(m.answer)
        )
    )
    return pictures.get("image_1", "") + parts(proof, second)


def ratio_proof(m):
    q = m.q
    n = m.symbols.get("on_sb", "N")
    l = m.symbols.get("on_ac", "L")
    if m.mode == "ratio_plane_angle":
        return (
            "<p>Пусть α пересекает SB в точке "
            + n
            + ". Поскольку BC ∥ α, прямая "
            + n
            + "M параллельна BC. По подобию треугольников S"
            + n
            + "M и SBC отношения S"
            + n
            + " : "
            + n
            + "B и SM : MC равны, а по условию они равны AK : KB. Следовательно, K"
            + n
            + " ∥ SA. Плоскость α содержит эту прямую и потому параллельна SA.</p>"
        )
    if m.names[0] == "SB":
        return (
            "<p>Пусть α пересекает SB в точке "
            + n
            + ". Так как α ∥ SA, прямая K"
            + n
            + " параллельна SA. Из подобия треугольников "
            + n
            + "BK и SBA получаем S"
            + n
            + " : "
            + n
            + "B = AK : KB = "
            + value(q["p"])
            + " : "
            + value(q["q"])
            + ". Что и требовалось доказать.</p>"
        )
    return (
        "<p>Пусть α пересекает AC в точке "
        + l
        + ". Так как α ∥ SA, прямая "
        + l
        + "M параллельна SA. По подобию треугольников "
        + l
        + "MC и ASC имеем A"
        + l
        + " : "
        + l
        + "C = SM : MC = "
        + value(q["p"])
        + " : "
        + value(q["q"])
        + ". Что и требовалось доказать.</p>"
    )


def _ratio_lengths(m):
    q = m.q
    return (
        line(
            r"AH=\frac{AB\sqrt{3}}{2}=\frac{"
            + bracket(q["a"])
            + r"\cdot\sqrt{3}}{2}="
            + value(q["AH"])
        )
        + line(
            r"AO=\frac{AB}{\sqrt{3}}=\frac{"
            + value(q["a"])
            + r"}{\sqrt{3}}="
            + value(q["R"])
        )
        + line(
            r"SO=\sqrt{SA^2-AO^2}=\sqrt{"
            + bracket(q["e"])
            + "^2-"
            + bracket(q["R"])
            + "^2}="
            + value(q["H"])
        )
    )


def ratio_distance(m, pictures):
    q = m.q
    proof = ratio_proof(m)
    cross = m.symbols.get("method") == "cross_section"
    l = m.symbols.get("on_ac", "L")
    intro = (
        "<p>Пусть H — середина BC, O — центр основания. По подобию треугольников с параллельными сторонами A"
        + l
        + " : "
        + l
        + "C = AK : KB, поэтому K"
        + l
        + " ∥ BC. Плоскость SAH пересекает α по прямой, параллельной SA. Плоскость SAH перпендикулярна BC.</p>"
    )
    if cross:
        construction = "<p>Обозначим сечение α плоскостью SAH через EF, где E лежит на AH, F — на SH. Тогда EF ∥ SA и AE : EH = AK : KB. Опустим из A перпендикуляр на прямую EF и обозначим его длину d. Он перпендикулярен всей плоскости α, поскольку также перпендикулярен направлению BC. Длина d равна расстоянию между SA и α, а значит, и между SA и KM.</p>"
        segment = "AE"
        height = "d"
    else:
        construction = (
            "<p>Пусть R — точка пересечения K"
            + l
            + " и AH. Проведём RP ⟂ SA в плоскости SAH. Прямая RP перпендикулярна и направлению BC, поэтому перпендикулярна плоскости α. Она пересекает α в R, а SA — в P. Таким образом, её длина равна расстоянию между SA и α, а также расстоянию между SA и KM.</p>"
        )
        segment = "AR"
        height = "RP"
    second = (
        intro
        + construction
        + "<p>Прямая KM не параллельна SA и пересекает её ортогональную проекцию на α. Поэтому расстояния SA–α и SA–KM совпадают.</p>"
        + _ratio_lengths(m)
        + line(
            segment
            + r"=\frac{"
            + value(q["p"])
            + "}{"
            + value(q["p"] + q["q"])
            + r"}AH=\frac{"
            + value(q["p"])
            + "}{"
            + value(q["p"] + q["q"])
            + r"}\cdot "
            + bracket(q["AH"])
            + "="
            + value(q["AR"])
        )
        + pictures.get("image_2", "")
        + "<p>Искомый перпендикуляр образует с основанием угол, дополнительный к углу SAO. Поэтому его длина равна "
        + segment
        + " sin ∠SAO:</p>"
        + line(r"\sin\angle SAO=\frac{SO}{SA}")
        + line(height + "=" + segment + r"\cdot\frac{SO}{SA}")
        + line(
            height
            + "="
            + bracket(q["AR"])
            + r"\cdot\frac{"
            + value(q["H"])
            + "}{"
            + value(q["e"])
            + "}="
            + value(m.answer)
        )
    )
    return pictures.get("image_1", pictures.get("box_distance_solution", "")) + parts(
        proof, second
    )


def ratio_angle(m, pictures):
    if m.symbols.get("presentation") == "parallel_section":
        from .pyramid_parallel_plane_proof import render

        return render(m, pictures)
    q = m.q
    second = (
        "<p>Пусть H — середина BC. Медианы AH и SH треугольников ABC и SBC являются высотами, поэтому плоскость ASH перпендикулярна BC. Она перпендикулярна и плоскостям α и SBC. Их сечения этой плоскостью параллельны соответственно SA и SH. Значит, искомый меньший угол равен меньшему углу между SA и SH.</p>"
        + line("SA=" + value(q["e"]))
        + line(r"AH=\frac{AB\sqrt{3}}{2}=" + value(q["AH"]))
        + line(
            r"SH=\sqrt{SB^2-BH^2}=\sqrt{"
            + bracket(q["e"])
            + r"^2-\left(\frac{"
            + value(q["a"])
            + r"}{2}\right)^2}="
            + value(q["l"])
        )
        + "<p>По теореме косинусов в треугольнике ASH:</p>"
        + line(r"\cos\angle ASH=\frac{SA^2+SH^2-AH^2}{2SA\cdot SH}")
        + line(
            r"\cos\angle ASH=\frac{"
            + bracket(q["e"])
            + "^2+"
            + bracket(q["l"])
            + "^2-"
            + bracket(q["AH"])
            + r"^2}{2\cdot "
            + bracket(q["e"])
            + r"\cdot "
            + bracket(q["l"])
            + "}="
            + value((q["e"] ** 2 - q["a"] ** 2 / 2) / (q["e"] * q["l"]))
        )
        + "<p>Для меньшего угла между прямыми возьмём модуль найденного косинуса:</p>"
        + line(r"\cos\varphi=" + value(q["cosine"]))
        + line(r"\varphi=" + value(m.answer))
    )
    return picture(pictures) + parts(ratio_proof(m), second)


def render(m, pictures):
    from .spatial_projection_proof import render as projection

    return {
        "square_pyramid_parallel_face_distance": square_parallel_face,
        "cube_face_centres_distance": cube_face_centres,
        "cube_parallel_plane_distance": cube_parallel_planes,
        "box_perpendicular_line_distance": box_perpendicular_lines,
        "regular_prism_midpoint_skew_distance": prism_midpoint_skew,
        "regular_tetrahedron_midpoint_skew_distance": tetrahedron_midpoint_skew,
        "right_prism_perpendicular_skew_distance": perpendicular_prism,
        "cube_face_diagonals_distance": cube_face_diagonals,
        "prism_dihedral_face_distance": dihedral_face,
        "prism_vertical_face_distance": vertical_face,
        "prism_projection_height": projection,
        "pyramid_skew_height": tangent_height,
        "hex_prism_distance": hex_prism,
        "ratio_plane_distance": ratio_distance,
        "ratio_plane_angle": ratio_angle,
    }[m.mode](m, pictures)
