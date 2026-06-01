import numpy as np
from scipy.optimize import linprog
import networkx as nx
import matplotlib.pyplot as plt
import copy

# ============================================================
# ЗАДАЧА ЦЕЛОЧИСЛЕННОГО ЛИНЕЙНОГО ПРОГРАММИРОВАНИЯ
# ============================================================
# Максимизировать:  Z = 5*x1 + 8*x2
# При ограничениях:
#   x1 + x2 <= 6
#   5*x1 + 9*x2 <= 45
#   x1 >= 0, x2 >= 0
#   x1, x2 — целые числа
# ============================================================

# --- Коэффициенты целевой функции (linprog минимизирует, поэтому берём -Z) ---
c = np.array([-5.0, -8.0])

# --- Матрица ограничений (левая часть, неравенства вида <=) ---
A = np.array([
    [1.0, 1.0],
    [5.0, 9.0]
])

# --- Правая часть ограничений ---
b = np.array([6.0, 45.0])

# --- Количество переменных ---
n_vars = 2

# ============================================================
# НАСТРОЙКИ МЕТОДА ВЕТВЕЙ И ГРАНИЦ
# ============================================================
EPS = 1e-6          # точность для проверки "целое или нет"
best_z = -1e18      # лучшее найденное значение целевой функции (пока очень плохое)
best_x = None       # лучшие найденные значения переменных

# ============================================================
# СТРУКТУРЫ ДЛЯ ПОСТРОЕНИЯ ДЕРЕВА (визуализация)
# ============================================================
graph = nx.DiGraph()        # направленный граф для дерева решений
node_counter = 0            # счётчик узлов графа
node_labels = {}            # подписи к узлам
node_colors = {}            # цвета узлов


# ============================================================
# ФУНКЦИЯ: проверка, является ли число целым
# ============================================================
def is_integer(val):
    """Проверяем, что число близко к целому."""
    rounded = round(val)
    if abs(val - rounded) < EPS:
        return True
    return False


# ============================================================
# ФУНКЦИЯ: решение ЛП-задачи в узле с дополнительными границами
# ============================================================
def solve_lp(bounds):
    """
    Решаем задачу линейного программирования с помощью linprog.
    bounds — список кортежей (low, high) для каждой переменной.
    Возвращает (z_value, x_values) или (None, None) если нет решения.
    """
    # linprog минимизирует c^T * x при A_ub @ x <= b_ub
    result = linprog(c, A_ub=A, b_ub=b, bounds=bounds, method='highs')

    if result.success:
        # Целевая функция в linprog = c^T * x (это -Z), поэтому инвертируем
        z_value = -result.fun
        x_values = result.x
        return z_value, x_values
    else:
        # Задача не имеет допустимого решения
        return None, None


# ============================================================
# ОСНОВНОЙ АЛГОРИТМ: метод ветвей и границ (BFS — очередь)
# ============================================================

# Очередь узлов. Каждый узел — это словарь:
#   'bounds'    — границы переменных [(low, high), ...]
#   'parent_id' — id родительского узла в графе (-1 если корень)
#   'branch'    — подпись на ребре (например "x1<=2")
queue = []

# Начальный узел: стандартные границы (от 0 до бесконечности)
initial_bounds = []
for i in range(n_vars):
    initial_bounds.append((0.0, None))  # x_i >= 0, верхняя граница не задана

root_node = {
    'bounds': initial_bounds,
    'parent_id': -1,
    'branch': ''
}
queue.append(root_node)

print("=" * 60)
print("ЗАПУСК МЕТОДА ВЕТВЕЙ И ГРАНИЦ")
print("=" * 60)

# ============================================================
# ГЛАВНЫЙ ЦИКЛ: перебираем узлы из очереди
# ============================================================
iteration = 0

while len(queue) > 0:
    iteration += 1

    # Достаём первый узел из очереди (BFS — обход в ширину)
    current = queue.pop(0)
    bounds = current['bounds']
    parent_id = current['parent_id']
    branch_label = current['branch']

    print(f"\n--- Итерация {iteration} ---")
    print(f"  Границы: {bounds}")

    # Решаем ЛП в текущем узле
    z_value, x_values = solve_lp(bounds)

    # Если задача не имеет решения — отбрасываем узел
    if z_value is None:
        print("  Результат: нет допустимого решения (узел отсечён)")

        # Добавляем узел в граф как "мёртвый"
        current_id = node_counter
        node_counter += 1
        graph.add_node(current_id)
        node_labels[current_id] = "Нет решения"
        node_colors[current_id] = "lightgray"
        if parent_id >= 0:
            graph.add_edge(parent_id, current_id, label=branch_label)
        continue

    print(f"  ЛП-решение: Z = {z_value:.4f}, x = {x_values}")

    # --- ОТБОРА: если Z хуже лучшего найденного — отбрасываем ---
    if z_value <= best_z:
        print(f"  Отсечение: Z={z_value:.4f} <= best_Z={best_z:.4f}")

        current_id = node_counter
        node_counter += 1
        graph.add_node(current_id)
        node_labels[current_id] = f"Z={z_value:.2f}\n(отсечено)"
        node_colors[current_id] = "salmon"
        if parent_id >= 0:
            graph.add_edge(parent_id, current_id, label=branch_label)
        continue

    # --- Проверяем: все ли переменные целые? ---
    all_integer = True
    branch_var = -1         # индекс переменной для ветвления
    max_frac_part = 0.0     # максимальная дробная часть

    for i in range(n_vars):
        val = x_values[i]
        if not is_integer(val):
            all_integer = False
            frac_part = abs(val - round(val))
            # Выбираем переменную с наибольшей дробной частью
            if frac_part > max_frac_part:
                max_frac_part = frac_part
                branch_var = i

    # Если все переменные целые — обновляем лучший ответ
    if all_integer:
        print(f"  *** Целочисленное решение! Z = {z_value:.4f} ***")
        best_z = z_value
        best_x = copy.deepcopy(x_values)

        # Добавляем узел в граф как "найденное решение"
        current_id = node_counter
        node_counter += 1
        graph.add_node(current_id)

        label_text = ""
        for i in range(n_vars):
            label_text += f"x{i+1}={int(round(x_values[i]))} "
        label_text += f"\nZ={z_value:.2f}"

        node_labels[current_id] = label_text
        node_colors[current_id] = "lightgreen"
        if parent_id >= 0:
            graph.add_edge(parent_id, current_id, label=branch_label)
        continue

    # --- ВЕТВЛЕНИЕ: создаём два дочерних узла ---
    branch_val = x_values[branch_var]
    floor_val = int(np.floor(branch_val))
    ceil_val = int(np.ceil(branch_val))

    print(f"  Ветвление по x{branch_var + 1} = {branch_val:.4f}")
    print(f"    Левая ветвь:  x{branch_var + 1} <= {floor_val}")
    print(f"    Правая ветвь: x{branch_var + 1} >= {ceil_val}")

    # Добавляем текущий узел в граф
    current_id = node_counter
    node_counter += 1
    graph.add_node(current_id)

    label_text = ""
    for i in range(n_vars):
        label_text += f"x{i+1}={x_values[i]:.2f} "
    label_text += f"\nZ={z_value:.2f}"

    node_labels[current_id] = label_text
    node_colors[current_id] = "lightyellow"
    if parent_id >= 0:
        graph.add_edge(parent_id, current_id, label=branch_label)

    # --- Левый дочерний узел: x[branch_var] <= floor_val ---
    left_bounds = copy.deepcopy(bounds)
    old_low = left_bounds[branch_var][0]
    old_high = left_bounds[branch_var][1]

    # Обновляем верхнюю границу
    if old_high is None:
        new_high = float(floor_val)
    else:
        new_high = min(old_high, float(floor_val))
    left_bounds[branch_var] = (old_low, new_high)

    left_node = {
        'bounds': left_bounds,
        'parent_id': current_id,
        'branch': f"x{branch_var+1}<={floor_val}"
    }
    queue.append(left_node)

    # --- Правый дочерний узел: x[branch_var] >= ceil_val ---
    right_bounds = copy.deepcopy(bounds)
    old_low = right_bounds[branch_var][0]
    old_high = right_bounds[branch_var][1]

    # Обновляем нижнюю границу
    new_low = max(old_low, float(ceil_val))
    right_bounds[branch_var] = (new_low, old_high)

    right_node = {
        'bounds': right_bounds,
        'parent_id': current_id,
        'branch': f"x{branch_var+1}>={ceil_val}"
    }
    queue.append(right_node)


# ============================================================
# ВЫВОД ОКОНЧАТЕЛЬНОГО ОТВЕТА
# ============================================================
print("\n")
print("=" * 60)
print("ОТВЕТ")
print("=" * 60)

if best_x is not None:
    print("Оптимальное целочисленное решение найдено!")
    for i in range(n_vars):
        print(f"  x{i+1} = {int(round(best_x[i]))}")
    print(f"  Z (целевая функция) = {best_z:.2f}")
else:
    print("Целочисленное решение не найдено.")


# ============================================================
# ВИЗУАЛИЗАЦИЯ: рисуем дерево ветвлений
# ============================================================
print("\nПостроение графа...")

plt.figure(figsize=(16, 10))

# Используем иерархическую раскладку (сверху вниз)
# Для этого вычислим позиции вручную через BFS
pos = {}
levels = {}  # уровень каждого узла

# Простой BFS для определения уровней
if node_counter > 0:
    visited = [False] * node_counter
    bfs_queue = [0]
    visited[0] = True
    levels[0] = 0

    while len(bfs_queue) > 0:
        node = bfs_queue.pop(0)
        children = list(graph.successors(node))
        for child in children:
            if not visited[child]:
                visited[child] = True
                levels[child] = levels[node] + 1
                bfs_queue.append(child)

    # Группируем узлы по уровням
    max_level = 0
    for nd in levels:
        if levels[nd] > max_level:
            max_level = levels[nd]

    level_nodes = []
    for lv in range(max_level + 1):
        nodes_at_level = []
        for nd in levels:
            if levels[nd] == lv:
                nodes_at_level.append(nd)
        nodes_at_level.sort()
        level_nodes.append(nodes_at_level)

    # Назначаем позиции
    for lv in range(max_level + 1):
        count = len(level_nodes[lv])
        for idx in range(count):
            nd = level_nodes[lv][idx]
            x_pos = (idx + 1) / (count + 1)
            y_pos = 1.0 - lv * (1.0 / (max_level + 2))
            pos[nd] = (x_pos, y_pos)

# Рисуем граф
color_list = []
for nd in graph.nodes():
    if nd in node_colors:
        color_list.append(node_colors[nd])
    else:
        color_list.append("lightblue")

nx.draw(graph, pos,
        with_labels=True,
        labels=node_labels,
        node_color=color_list,
        node_size=2800,
        font_size=8,
        font_weight='bold',
        arrows=True,
        arrowsize=20,
        edge_color='gray')

# Подписи на рёбрах
edge_labels = nx.get_edge_attributes(graph, 'label')
nx.draw_networkx_edge_labels(graph, pos,
                             edge_labels=edge_labels,
                             font_size=7,
                             font_color='red')

plt.title("Дерево решений метода ветвей и границ", fontsize=16, fontweight='bold')
plt.axis('off')
plt.tight_layout()
plt.savefig("branch_and_bound_tree.png", dpi=150, bbox_inches='tight')
plt.show()

print("Граф сохранён в файл: branch_and_bound_tree.png")