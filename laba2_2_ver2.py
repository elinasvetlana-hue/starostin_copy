import numpy as np
from scipy.optimize import linprog
import matplotlib.pyplot as plt
import networkx as nx

# ---------------------------------------------------
# ЗАДАЧА ЛИНЕЙНОГО ПРОГРАММИРОВАНИЯ
# ---------------------------------------------------
# max F = 5x1 + 4x2
#
# Ограничения:
# 6x1 + 4x2 <= 24
# x1 + 2x2 <= 6
# -x1 + x2 <= 1
#
# x1 >= 0
# x2 >= 0
# x1, x2 - целые
# ---------------------------------------------------

# linprog решает задачу минимизации
# поэтому коэффициенты берем с минусом

c = np.array([-5, -4])

A = np.array([
    [6, 4],
    [1, 2],
    [-1, 1]
])

b = np.array([24, 6, 1])

bounds = [
    (0, None),
    (0, None)
]

# ---------------------------------------------------
# Глобальные переменные
# ---------------------------------------------------

best_solution = None
best_value = -999999

# граф дерева
tree = nx.DiGraph()

# счетчик узлов
node_counter = 0

# позиции узлов
positions = {}

# ---------------------------------------------------
# ПРОВЕРКА НА ЦЕЛОЧИСЛЕННОСТЬ
# ---------------------------------------------------

def is_integer(x):

    i = 0

    while i < len(x):

        if abs(x[i] - round(x[i])) > 0.0001:
            return False

        i = i + 1

    return True


# ---------------------------------------------------
# ФУНКЦИЯ ДОБАВЛЕНИЯ УЗЛА
# ---------------------------------------------------

def add_node(node_name, text, x, y):

    tree.add_node(node_name, label=text)

    positions[node_name] = (x, y)


# ---------------------------------------------------
# МЕТОД ВЕТВЕЙ И ГРАНИЦ
# ---------------------------------------------------

def branch_and_bound(A_now,
                     b_now,
                     bounds_now,
                     parent=None,
                     level=0,
                     pos_x=0):

    global best_solution
    global best_value
    global node_counter

    # -----------------------------------------
    # Решаем LP
    # -----------------------------------------

    result = linprog(
        c,
        A_ub=A_now,
        b_ub=b_now,
        bounds=bounds_now,
        method='highs'
    )

    # имя узла
    node_name = "ЗЛП-" + str(node_counter)

    current_id = node_counter

    node_counter = node_counter + 1

    # -----------------------------------------
    # Если решения нет
    # -----------------------------------------

    if result.success == False:

        text = node_name + "\n\nнет\nрешений"

        add_node(node_name, text, pos_x, -level)

        if parent is not None:
            tree.add_edge(parent, node_name)

        return

    # -----------------------------------------
    # Получаем решение
    # -----------------------------------------

    x = result.x

    value = -result.fun

    # -----------------------------------------
    # Проверка на целочисленность
    # -----------------------------------------

    integer_flag = is_integer(x)

    if integer_flag:
        status = "Ц"
    else:
        status = "НЦ"

    # -----------------------------------------
    # Текст внутри узла
    # -----------------------------------------

    text = ""

    text = text + node_name
    text = text + "\n\n"

    text = text + "x=("
    text = text + str(round(x[0], 2))
    text = text + "; "
    text = text + str(round(x[1], 2))
    text = text + ")"
    text = text + "\n\n"

    text = text + status
    text = text + "\n\n"

    text = text + "F="
    text = text + str(round(value, 2))

    add_node(node_name, text, pos_x, -level)

    # соединение с родителем
    if parent is not None:
        tree.add_edge(parent, node_name)

    # -----------------------------------------
    # Проверка лучшего решения
    # -----------------------------------------

    if integer_flag:

        if value > best_value:

            best_value = value
            best_solution = x

        return

    # -----------------------------------------
    # Поиск нецелой переменной
    # -----------------------------------------

    index = -1

    i = 0

    while i < len(x):

        if abs(x[i] - round(x[i])) > 0.0001:

            index = i
            break

        i = i + 1

    if index == -1:
        return

    value_x = x[index]

    # -----------------------------------------
    # ЛЕВАЯ ВЕТКА
    # x <= floor(x*)
    # -----------------------------------------

    left_A = np.copy(A_now)
    left_b = np.copy(b_now)

    row_left = np.zeros(len(x))

    row_left[index] = 1

    left_A = np.vstack([left_A, row_left])

    left_b = np.append(left_b, np.floor(value_x))

    # -----------------------------------------
    # ПРАВАЯ ВЕТКА
    # x >= ceil(x*)
    # -----------------------------------------

    right_A = np.copy(A_now)
    right_b = np.copy(b_now)

    row_right = np.zeros(len(x))

    row_right[index] = -1

    right_A = np.vstack([right_A, row_right])

    right_b = np.append(right_b, -np.ceil(value_x))

    # -----------------------------------------
    # Рекурсивный вызов
    # -----------------------------------------

    shift = 4 / (level + 1)

    branch_and_bound(
        left_A,
        left_b,
        bounds_now,
        node_name,
        level + 1,
        pos_x - shift
    )

    branch_and_bound(
        right_A,
        right_b,
        bounds_now,
        node_name,
        level + 1,
        pos_x + shift
    )


# ---------------------------------------------------
# ЗАПУСК
# ---------------------------------------------------

branch_and_bound(
    A,
    b,
    bounds
)

# ---------------------------------------------------
# ПОДПИСИ РЕБЕР
# ---------------------------------------------------

edge_labels = {}

edges = list(tree.edges())

i = 0

while i < len(edges):

    edge = edges[i]

    # просто чередуем подписи
    if i % 2 == 0:
        edge_labels[edge] = "x <= [x*]"
    else:
        edge_labels[edge] = "x >= [x*] + 1"

    i = i + 1

# ---------------------------------------------------
# РИСОВАНИЕ ГРАФА
# ---------------------------------------------------

plt.figure(figsize=(14, 8))

# узлы
nx.draw_networkx_nodes(
    tree,
    positions,
    node_color="white",
    edgecolors="black",
    node_size=7000,
    node_shape="s"
)

# линии
nx.draw_networkx_edges(
    tree,
    positions,
    arrows=False
)

# текст внутри узлов
labels = nx.get_node_attributes(tree, 'label')

nx.draw_networkx_labels(
    tree,
    positions,
    labels,
    font_size=12
)

# подписи ребер
nx.draw_networkx_edge_labels(
    tree,
    positions,
    edge_labels=edge_labels,
    font_size=11
)

plt.title("Метод ветвей и границ")

plt.axis("off")

plt.show()

# ---------------------------------------------------
# ВЫВОД ОТВЕТА
# ---------------------------------------------------

print()
print("====================================")
print("ОПТИМАЛЬНОЕ ЦЕЛОЧИСЛЕННОЕ РЕШЕНИЕ")
print("====================================")

if best_solution is not None:

    i = 0

    while i < len(best_solution):

        print(
            "x" + str(i + 1),
            "=",
            int(round(best_solution[i]))
        )

        i = i + 1

    print()
    print("Максимальное значение F =", round(best_value, 2))

else:

    print("Решение не найдено")