import numpy as np

# дано

# функция1:
# Z = -2x1 -3x2 -4x3 -x4 -2x5 -5x6

# c = np.array([-2, -3, -4, -1, -2, -5], dtype=float)

# A = np.array([
#     [1, 1, 1, 0, 0, 0],
#     [0, 0, 0, 1, 1, 1],
#     [1, 0, 0, 1, 0, 0],
#     [0, 1, 0, 0, 1, 0],
#     [0, 0, 1, 0, 0, 1]
# ], dtype=float)

# # Правая часть

# b = np.array([
#     20,
#     40,
#     10,
#     20,
#     30
# ], dtype=float)

#функция2
# c = np.array([5, 6, 3], dtype=float)

# A = np.array([
#     [1, 2, 0],
#     [0, 1, 1]
# ], dtype=float)

# b = np.array([
#     10,
#     8
# ], dtype=float)

# # Функция3
# c = np.array([8, 3, 5, 6, 2, 4, 7], dtype=float) 

# A = np.array([
#     [1, 1, 1, 0, 0, 0, 0],
#     [0, 0, 0, 1, 1, 1, 1],
#     [1, 0, 0, 1, 0, 0, 0],
#     [0, 1, 0, 0, 1, 1, 0]
# ], dtype=float)

# b = np.array([
#     50,
#     70, 
#     40,
#     45
# ], dtype=float)

# Функция4
# c = np.array([3, 4, 2], dtype=float) 

# A = np.array([
#     [1, 1, 0],  
#     [1, 1, 2]
# ], dtype=float)

# b = np.array([
#     10,
#     5
# ], dtype=float)

# функция5 бесконечность
c = np.array([2, 3, 1, 4, 2, 5], dtype=float)

A = np.array([
   [1, -1,  1,  0,  0,  0],
   [0,  0,  0,  1, -1,  1],
   [1,  0,  0, -1,  0,  0],
   [0,  1,  0,  0, -1,  0],
   [0,  0,  1,  0,  0, -1]
], dtype=float)

# Правая часть

b = np.array([
    20,
    40,
    10,
    20,
    30
], dtype=float)

# РАЗМЕРНОСТИ
m, n = A.shape

# ==========================================================
# СОЗДАНИЕ ИМЕН ПЕРЕМЕННЫХ
# ==========================================================

var_names = [f"x{i+1}" for i in range(n)]

# ==========================================================
# ПОИСК НАЧАЛЬНОГО БАЗИСА
# ==========================================================

def find_basis_columns(matrix):
    """
    Поиск единичных столбцов.
    """

    rows, cols = matrix.shape

    basis = [-1] * rows
    used = set()

    for i in range(rows):

        unit = np.zeros(rows)
        unit[i] = 1

        for j in range(cols):

            column = matrix[:, j]

            if np.array_equal(column, unit):

                if j not in used:

                    basis[i] = j
                    used.add(j)
                    break

    return basis

basis = find_basis_columns(A)

# ==========================================================
# ДОБАВЛЕНИЕ ИСКУССТВЕННЫХ ПЕРЕМЕННЫХ
# ==========================================================

# Если для какой-то строки базис не найден,
# добавляем искусственную переменную.

artificial_indices = []

for i in range(m):

    if basis[i] == -1:

        # Новый столбец
        artificial_col = np.zeros((m, 1))
        artificial_col[i, 0] = 1

        # Добавляем столбец в матрицу
        A = np.hstack((A, artificial_col))

        # Добавляем коэффициент в целевую функцию
        # Большой штраф
        c = np.append(c, -1_000_000)

        # Имя переменной
        var_names.append(f"a{i+1}")

        # Индекс новой переменной
        new_index = A.shape[1] - 1

        basis[i] = new_index

        artificial_indices.append(new_index)

# ==========================================================
# ОБНОВЛЕННЫЕ РАЗМЕРНОСТИ
# ==========================================================

m, n = A.shape

# ==========================================================
# СОЗДАНИЕ СИМПЛЕКС-ТАБЛИЦЫ
# ==========================================================

table = np.zeros((m + 1, n + 1))

# Ограничения

table[:m, :n] = A
table[:m, -1] = b

# Z-строка

table[-1, :n] = -c

# ==========================================================
# КОРРЕКТИРОВКА Z-СТРОКИ ДЛЯ ИСКУССТВЕННОГО БАЗИСА
# ==========================================================

for i in range(m):

    basic_var = basis[i]

    coefficient = table[-1, basic_var]

    if coefficient != 0:

        table[-1] -= coefficient * table[i]

# ==========================================================
# ВЫВОД ТАБЛИЦЫ
# ==========================================================

def print_table(table,
                basis,
                iteration,
                pivot_row=None,
                pivot_col=None,
                entering=None,
                leaving=None):

    print("\n" + "=" * 100)

    if iteration == 0:
        print("НАЧАЛЬНАЯ СИМПЛЕКС-ТАБЛИЦА")
    else:
        print(f"ИТЕРАЦИЯ #{iteration}")

        print(f"Разрешающий элемент:"
              f" строка={pivot_row},"
              f" столбец={pivot_col}")

        print(f"Входит в базис : {entering}")
        print(f"Выходит из базиса: {leaving}")

    print("=" * 100)

    headers = ["Базис"] + var_names + ["b"]

    for h in headers:
        print(f"{h:>10}", end="")

    print()

    # Ограничения

    for i in range(m):

        basic_var = var_names[basis[i]]

        print(f"{basic_var:>10}", end="")

        for value in table[i]:
            print(f"{value:>10.3f}", end="")

        print()

    # Z-строка

    print(f"{'Z':>10}", end="")

    for value in table[-1]:
        print(f"{value:>10.3f}", end="")

    print()

    print("=" * 100)

# ==========================================================
# НАЧАЛЬНАЯ ТАБЛИЦА
# ==========================================================

print_table(table, basis, iteration=0)

# ==========================================================
# ОСНОВНОЙ ЦИКЛ
# ==========================================================

iteration = 0

while True:

    # ======================================================
    # ПОИСК ВЕДУЩЕГО СТОЛБЦА
    # ======================================================

    z_row = table[-1, :-1]

    min_value = np.min(z_row)

    # Оптимум найден
    if min_value >= 0:
        print("\nАлгоритм завершен")
        break

    pivot_col = np.argmin(z_row)

    # ======================================================
    # ПОИСК ВЕДУЩЕЙ СТРОКИ
    # ======================================================

    theta = []

    for i in range(m):

        element = table[i, pivot_col]

        if element > 0:

            ratio = table[i, -1] / element
            theta.append(ratio)

        else:
            theta.append(np.inf)

    min_theta = np.min(theta)

    # Неограниченность

    if min_theta == np.inf:

        print("\nЦелевая функция не ограничена.")
        exit()

    pivot_row = np.argmin(theta)

    # ======================================================
    # РАЗРЕШАЮЩИЙ ЭЛЕМЕНТ
    # ======================================================

    pivot_element = table[pivot_row, pivot_col]

    entering_var = var_names[pivot_col]
    leaving_var = var_names[basis[pivot_row]]

    # Обновляем базис
    basis[pivot_row] = pivot_col

    # ======================================================
    # ГАУСС-ЖОРДАН
    # ======================================================

    # Нормировка строки

    table[pivot_row] /= pivot_element

    # Обнуление столбца

    for i in range(m + 1):

        if i != pivot_row:

            factor = table[i, pivot_col]

            table[i] -= factor * table[pivot_row]

    iteration += 1

    # ======================================================
    # ВЫВОД
    # ======================================================

    print_table(
        table=table,
        basis=basis,
        iteration=iteration,
        pivot_row=pivot_row,
        pivot_col=pivot_col,
        entering=entering_var,
        leaving=leaving_var
    )

# ==========================================================
# ПРОВЕРКА ИСКУССТВЕННЫХ ПЕРЕМЕННЫХ
# ==========================================================

for idx in artificial_indices:

    if idx in basis:

        row = basis.index(idx)

        if abs(table[row, -1]) > 1e-8:

            print("\nРешение не существует.")
            exit()

# ==========================================================
# ИЗВЛЕЧЕНИЕ РЕШЕНИЯ
# ==========================================================

solution = np.zeros(n)

for i in range(m):

    solution[basis[i]] = table[i, -1]

# ==========================================================
# ВЫВОД РЕШЕНИЯ
# ==========================================================

print("\n" + "=" * 100)
print("ОПТИМАЛЬНОЕ РЕШЕНИЕ")
print("=" * 100)

# Выводим только НЕ искусственные переменные

for i in range(len(var_names)):

    if not var_names[i].startswith("a"):

        print(f"{var_names[i]} = {solution[i]:.3f}")

print(f"\nМаксимальное значение Z = {table[-1, -1]:.3f}")

print("=" * 100)