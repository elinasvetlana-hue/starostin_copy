from math import floor
import itertools
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


# =====================================
# ДАННЫЕ
# =====================================

# # функция:
# # f = x1 + x2 + x3 + x4 + x5

# c = [1, 1, 1, 1, 1]


# # ограничения

# a = [

#     # x1 + x2 + x3 + x4 + x5 <= 5
#     [1, 1, 1, 1, 1],

#     # x1 <= 2
#     [1, 0, 0, 0, 0],

#     # x2 <= 2
#     [0, 1, 0, 0, 0],

#     # x3 <= 1
#     [0, 0, 1, 0, 0],

#     # x4 <= 1
#     [0, 0, 0, 1, 0],

#     # x5 <= 1
#     [0, 0, 0, 0, 1]
# ]

# b = [5, 2, 2, 1, 1, 1]


# # границы

# xmin = [0, 0, 0, 0, 0]

# xmax = [5, 5, 5, 5, 5]


# # шаг

# shag = 1



# =====================================
# НАБОР ДАННЫХ
# 4 переменные
# решений нет
# =====================================

# # функция:
# # f = 3*x1 + 2*x2 + x3 + 4*x4

# c = [3, 2, 1, 4]


# # ограничения

# a = [

#     # x1 + x2 + x3 + x4 <= 2
#     [1, 1, 1, 1],

#     # x1 + x2 + x3 + x4 >= 6
#     # переносим:
#     # -x1 - x2 - x3 - x4 <= -6

#     [-1, -1, -1, -1],

#     # x1 <= 3
#     [1, 0, 0, 0],

#     # x2 <= 3
#     [0, 1, 0, 0]
# ]

# b = [
#     2,
#     -6,
#     3,
#     3
# ]


# # границы

# xmin = [0, 0, 0, 0]

# xmax = [10, 10, 10, 10]


# # шаг

# shag = 1

# =====================================
# НАБОР ДАННЫХ
# 3 переменные
# одно решение
# около 6 ветвлений
# =====================================

# функция:
# f = 8*x1 + 7*x2 + 6*x3

c = [8, 7, 6]


# ограничения

a = [

    # 2*x1 + x2 + x3 <= 8.5
    [2, 1, 1],

    # x1 + 2*x2 + x3 <= 8.5
    [1, 2, 1],

    # x1 + x2 + 2*x3 <= 8.5
    [1, 1, 2],

    # x1 <= 4
    [1, 0, 0],

    # x2 <= 4
    [0, 1, 0],

    # x3 <= 4
    [0, 0, 1]
]

b = [
    8.5,
    8.5,
    8.5,
    4,
    4,
    4
]


# границы

xmin = [0, 0, 0]

xmax = [6, 6, 6]


# шаг

shag = 0.5




# =====================================
# ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ
# =====================================

bestx = None

bestf = -999999

# все оптимальные решения

vse = []

# номер вершины

nomer = 0


# =====================================
# ФУНКЦИЯ
# =====================================

def f(x):

    s = 0

    for i in range(len(x)):

        s += c[i] * x[i]

    return s


# =====================================
# ПРОВЕРКА ОГРАНИЧЕНИЙ
# =====================================

def proverka(x):

    for i in range(len(a)):

        s = 0

        for j in range(len(x)):

            s += a[i][j] * x[j]

        if s > b[i]:

            return False

    return True


# =====================================
# ПРОВЕРКА НА ЦЕЛОЕ
# =====================================

def celoe(x):

    for i in x:

        if abs(i - round(i)) > 0.0001:

            return False

    return True


# =====================================
# ПОИСК РЕШЕНИЙ
# =====================================

def poisk(gran):

    diap = []

    # диапазоны

    for i in range(len(gran)):

        arr = []

        x = gran[i][0]

        while x <= gran[i][1]:

            arr.append(round(x, 2))

            x += shag

        diap.append(arr)

    # максимум

    maxzn = -999999

    # лучшие решения

    best = []

    # перебор всех точек

    for x in itertools.product(*diap):

        if proverka(x):

            zn = f(x)

            # нашли лучшее

            if zn > maxzn:

                maxzn = zn

                best = [x]

            # нашли такое же

            elif zn == maxzn:

                if x not in best:

                    best.append(x)

    # решений нет

    if len(best) == 0:

        return None, None

    return best, maxzn


# =====================================
# ВЕТВЛЕНИЕ
# =====================================

def vetka(gran):

    global bestx
    global bestf
    global vse
    global nomer

    name = "ЗЛП-" + str(nomer)

    nomer += 1

    x, zn = poisk(gran)

    blok = {}

    blok["name"] = name

    blok["x"] = x

    blok["f"] = zn

    blok["type"] = ""

    blok["left"] = None

    blok["right"] = None

    blok["lefttxt"] = ""

    blok["righttxt"] = ""

    # если решений нет

    if x is None:

        blok["type"] = "нет решений"

        return blok

    # берем первое решение

    xmain = x[0]

    # отсечение

    if zn < bestf:

        blok["type"] = "отсечено"

        return blok

    # если решение целое

    if celoe(xmain):

        blok["type"] = "Ц"

        # сохраняем все решения

        for i in x:

            if zn > bestf:

                bestf = zn

                bestx = i

                vse = [i]

            elif zn == bestf:

                if i not in vse:

                    vse.append(i)

        return blok

    # если решение дробное

    blok["type"] = "НЦ"

    # ищем дробную координату

    for i in range(len(xmain)):

        if abs(xmain[i] - round(xmain[i])) > 0.0001:

            num = i

            value = xmain[i]

            break

    down = floor(value)

    # левая ветка

    left = []

    for i in gran:

        left.append([i[0], i[1]])

    left[num][1] = down

    # правая ветка

    right = []

    for i in gran:

        right.append([i[0], i[1]])

    right[num][0] = down + 1

    blok["lefttxt"] = "x" + str(num + 1) + " <= " + str(down)

    blok["righttxt"] = "x" + str(num + 1) + " >= " + str(down + 1)

    # рекурсия

    blok["left"] = vetka(left)

    blok["right"] = vetka(right)

    return blok


# =====================================
# РИСОВАНИЕ БЛОКА
# =====================================

def risblok(ax, x, y, blok):

    w = 3
    h = 1.8

    rect = Rectangle(
        (x, y),
        w,
        h,
        fill=False
    )

    ax.add_patch(rect)

    # линии

    ax.plot(
        [x, x + w],
        [y + 1.3, y + 1.3],
        color="black"
    )

    ax.plot(
        [x, x + w],
        [y + 0.4, y + 0.4],
        color="black"
    )

    # название

    ax.text(
        x + w / 2,
        y + 1.5,
        blok["name"],
        ha="center"
    )

    # если решений нет

    if blok["type"] == "нет решений":

        ax.text(
            x + w / 2,
            y + 0.8,
            "нет\nрешений",
            ha="center"
        )

    else:

        # показываем первое решение

        ax.text(
            x + w / 2,
            y + 0.8,
            str(blok["x"][0]) + "\n" + blok["type"],
            ha="center"
        )

        ax.text(
            x + w / 2,
            y + 0.1,
            "f = " + str(blok["f"]),
            ha="center"
        )


# =====================================
# РИСОВАНИЕ ДЕРЕВА
# =====================================

def risderevo(ax, blok, x, y, dx):

    if blok is None:

        return

    risblok(ax, x, y, blok)

    w = 3

    # левая ветка

    if blok["left"] is not None:

        nx = x - dx

        ny = y - 3

        ax.plot(
            [x + w / 2, nx + w / 2],
            [y, ny + 1.8],
            color="black"
        )

        ax.text(
            (x + nx) / 2 + 0.7,
            (y + ny) / 2,
            blok["lefttxt"]
        )

        risderevo(
            ax,
            blok["left"],
            nx,
            ny,
            dx / 2
        )

    # правая ветка

    if blok["right"] is not None:

        nx = x + dx

        ny = y - 3

        ax.plot(
            [x + w / 2, nx + w / 2],
            [y, ny + 1.8],
            color="black"
        )

        ax.text(
            (x + nx) / 2 + 0.7,
            (y + ny) / 2,
            blok["righttxt"]
        )

        risderevo(
            ax,
            blok["right"],
            nx,
            ny,
            dx / 2
        )


# =====================================
# НАЧАЛЬНЫЕ ГРАНИЦЫ
# =====================================

gran = []

for i in range(len(c)):

    gran.append([xmin[i], xmax[i]])


# =====================================
# ЗАПУСК
# =====================================

root = vetka(gran)


# =====================================
# ГРАФ
# =====================================

fig, ax = plt.subplots(figsize=(14, 8))

ax.set_xlim(-20, 20)

ax.set_ylim(-15, 2)

ax.axis("off")

risderevo(
    ax,
    root,
    0,
    0,
    8
)

plt.show()


# =====================================
# ОТВЕТ
# =====================================

print()

print("Результат")

print()

# решений нет

if bestx is None:

    print("Решений нет")

else:

    uniq = []

    # убираем повторы

    for i in vse:

        if i not in uniq:

            uniq.append(i)

    # слишком много решений

    if len(uniq) > 20:

        print("Очень много решений")

    # выводим все решения

    else:

        print("Все оптимальные решения:")

        print()

        for i in uniq:

            print(i, "f =", bestf)