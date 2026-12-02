"""Use the source's coordinate, added-cubes, and common-perpendicular proofs."""

from ..probability.common import line
from ..quadrilaterals.parallelogram.rectangle_proofs import value
from .spatial_distance_proofs import parts


def render(m, pictures):
    a = value(m.q["a"])
    length = value(m.q["length"])
    distance = value(m.answer)
    image = {
        key: "<center>" + picture + "</center>" for key, picture in pictures.items()
    }

    coordinates = (
        "<p>Обозначим ребро куба через a. Поместим начало координат в D и направим оси вдоль DA, DC и DD₁. Условия продолжения отрезков дают координаты M и N.</p>"
        + line(r"M(-a;2a;a),\quad N(-a;a;-a),\quad B_1(a;a;a),\quad C_1(0;a;a)")
        + line(r"\overrightarrow{MN}=(0;-a;-2a),\qquad\overrightarrow{MB_1}=(2a;-a;0)")
        + line(r"MN=MB_1=a\sqrt{5}=" + length)
    )
    projection = (
        "<p>Спроецируем прямые на грань DCC₁D₁, перпендикулярную B₁C₁. Проекция B₁C₁ — точка C₁, а проекция MN — прямая M₁N₁. Перпендикуляр из C₁ к M₁N₁ задаёт длину общего перпендикуляра исходных прямых.</p>"
        + line(r"C_1M_1=a,\qquad C_1N_1=2a,\qquad M_1N_1=a\sqrt{5}")
        + line(r"d=\frac{C_1M_1\cdot C_1N_1}{M_1N_1}=\frac{2a}{\sqrt{5}}=" + distance)
        + "<p>То же расстояние можно найти в координатах. Плоскость через B₁C₁, параллельная MN, имеет нормаль (0; 2; −1). Подстановка координат C₁ даёт уравнение плоскости.</p>"
        + line("2y-z=a")
        + line(r"d=\frac{|4a-a-a|}{\sqrt{2^2+(-1)^2}}=\frac{2a}{\sqrt{5}}=" + distance)
    )
    cubes = (
        "<p>Достроим три куба с тем же ребром, как показано на чертеже. Отрезки MN и MB₁ — гипотенузы прямоугольных треугольников MNP₁ и MB₁B₂ с катетами a и 2a.</p>"
        + line(r"MN^2=MB_1^2=a^2+(2a)^2")
        + line(r"MN=MB_1=a\sqrt{5}=" + length)
    )
    cubes_distance = (
        "<p>Точка M₁ лежит на продолжении B₁C₁. Плоскость прямоугольного треугольника MM₁N перпендикулярна B₁C₁, поэтому высота из M₁ к MN и есть общий перпендикуляр. Найдём её длину через площадь треугольника.</p>"
        + line(r"M_1M=a,\qquad M_1N=2a")
        + line(r"M_1H=\frac{M_1M\cdot M_1N}{MN}=\frac{2a}{\sqrt{5}}=" + distance)
    )
    perpendicular = (
        "<p>Обозначим основания перпендикуляров из M и N на прямую B₁C₁ через F₁ и F₂. Прямоугольные треугольники A₁B₁C₁ и MF₁C₁ равны по гипотенузе и острому углу при C₁. Поэтому C₁F₁ = MF₁ = a.</p>"
        + image["image_3"]
        + "<p>Прямоугольные треугольники B₁C₁C и B₁F₂N подобны. Так как C — середина B₁N, получаем B₁F₂ = 2a и F₂N = 2a. Точки F₁ и F₂ лежат на продолжении B₁C₁ за C₁ на расстоянии a от C₁, поэтому они совпадают.</p>"
        + image["image_4"]
        + "<p>Отрезок MF₁ перпендикулярен плоскости B₁CC₁, поскольку он перпендикулярен B₁C₁ и направлению CC₁. Значит, треугольник MF₁N прямоугольный при F₁. Треугольник MF₁B₁ тоже прямоугольный при F₁. У обоих катеты равны a и 2a.</p>"
        + line(r"MN=MB_1=a\sqrt{5}=" + length)
    )
    perpendicular_distance = (
        "<p>Прямая B₁C₁ перпендикулярна MF₁ и NF₁, поэтому она перпендикулярна плоскости MF₁N. Высота из F₁ к MN — общий перпендикуляр исходных прямых.</p>"
        + line(r"F_1H=\frac{MF_1\cdot F_1N}{MN}=\frac{2a}{\sqrt{5}}=" + distance)
    )
    return (
        "<p>Длина ребра куба равна "
        + a
        + ".</p>"
        + image["image_1"]
        + parts(coordinates, projection)
        + "<p><b>Достроение кубов</b></p>"
        + image["image_2"]
        + parts(cubes, cubes_distance)
        + "<p><b>Построение общего перпендикуляра</b></p>"
        + parts(perpendicular, perpendicular_distance)
    )
