import math
from collections import deque


def parse_input(filename):
    with open(filename, 'r') as f:
        lines = [line.strip() for line in f if line.strip()]

    # Первая строка — целевая функция
    objective = list(map(float, lines[0].split()))

    # Остальные строки — ограничения
    constraints = []
    for line in lines[1:]:
        parts = line.split()
        coeffs = list(map(float, parts[:-2]))
        sign = parts[-2]
        rhs = float(parts[-1])
        constraints.append((coeffs, sign, rhs))

    return objective, constraints


def build_canonical_form(objective, constraints):
    num_vars = len(objective)
    A = []
    b = []
    var_info = [(1, i + 1) for i in range(num_vars)]  # начальные переменные x
    artificial_indices = []

    u_count = 1
    w_count = 1

    for coeffs, sign, rhs in constraints:
        row = coeffs[:]
        # дополним строку нулями под все уже существующие дополнительные переменные
        row += [0.0] * (len(var_info) - num_vars)

        if sign == "<=":
            row.append(1.0)
            var_info.append((2, u_count))
            u_count += 1
        elif sign in (">=", "="):
            row.append(-1.0 if sign == ">=" else 0.0)
            var_info.append((2, u_count))
            u_count += 1

            row.append(1.0)
            var_info.append((3, w_count))
            artificial_indices.append(len(row) - 1)  # индекс новой w
            w_count += 1

        A.append(row)
        b.append(rhs)

    # Выравниваем все строки A до длины var_info
    for row in A:
        while len(row) < len(var_info):
            row.append(0.0)

    return A, b, var_info, artificial_indices


def format_objective(obj):
    terms = []
    for i, coef in enumerate(obj):
        if coef == 0:
            continue
        var = f"x{i + 1}"
        sign = "+" if coef > 0 and i != 0 else ""
        terms.append(f"{sign}{coef:g}{var}")
    return " ".join(terms) + " -> max"


def format_constraints(constraints):
    formatted = []
    for coeffs, sign, rhs in constraints:
        terms = []
        for i, coef in enumerate(coeffs):
            if coef == 0:
                continue
            var = f"x{i + 1}"
            sign_term = "+" if coef > 0 and i != 0 else ""
            terms.append(f"{sign_term}{coef:g}{var}")
        formatted.append(" ".join(terms) + f" {sign} {rhs:g}")
    return formatted


def format_canonical_form(A, b, var_info):
    formatted = []
    for row, rhs in zip(A, b):
        terms = []
        for i, coef in enumerate(row):
            if coef == 0:
                continue
            var_type, number = var_info[i]
            if var_type == 1:
                var = f"x{number}"
            elif var_type == 2:
                var = f"u{number}"
            elif var_type == 3:
                var = f"w{number}"
            else:
                var = f"?{i + 1}"
            sign_term = "+" if coef > 0 and len(terms) > 0 else ""
            terms.append(f"{sign_term}{coef:g}{var}")
        formatted.append(" ".join(terms) + f" = {rhs:g}")
    return formatted


def find_basis(A, var_info, b):
    basis = []
    for i in range(len(A)):  # по строкам
        col_index = -1
        for j in range(len(A[i])):
            col = [A[row][j] for row in range(len(A))]
            if col.count(0) == len(col) - 1 and A[i][j] == 1:
                col_index = j
                break
        if col_index != -1:
            var_type, number = var_info[col_index]
            if var_type == 1:
                name = f"x{number}"
            elif var_type == 2:
                name = f"u{number}"
            elif var_type == 3:
                name = f"w{number}"
            else:
                name = f"?{col_index + 1}"
            basis.append((name, col_index))
        else:
            basis.append(("-", -1))  # если не нашли базисную переменную
    return basis


def build_auxiliary_k_row(var_info):
    return [-1.0 if var_type == 3 else 0.0 for var_type, _ in var_info]


def calculate_estimations(basis, A, k_row):
    estimations = []
    num_cols = len(A[0])

    for j in range(num_cols):
        delta = 0
        for i, (_, basis_idx) in enumerate(basis):
            if basis_idx != -1:
                for row_idx, (basis_name, _) in enumerate(basis):
                    if row_idx == i:
                        delta += k_row[basis_idx] * A[row_idx][j]
        estimations.append(delta)

    return estimations


def calculate_deltas(basis, A, obj_func):
    deltas = []
    num_cols = len(A[0])

    for j in range(num_cols):
        c_j = obj_func[j] if j < len(obj_func) else 0
        sum_term = 0

        for i, (_, basis_idx) in enumerate(basis):
            if basis_idx != -1:
                c_Bi = obj_func[basis_idx] if basis_idx < len(obj_func) else 0
                sum_term += c_Bi * A[i][j]

        delta = sum_term - c_j
        deltas.append(delta)

    return deltas


def is_column_zero(A, col_index, tolerance=1e-10):
    for row in A:
        if abs(row[col_index]) > tolerance:
            return False
    return True


def format_auxiliary_table(A, b, var_info, basis=None):
    if basis is None:
        basis = find_basis(A, var_info, b)
    k_row = build_auxiliary_k_row(var_info)

    basis_indices = [idx for _, idx in basis if idx != -1]

    header = ["Бп", "k"]
    var_names = []
    included_cols = []

    for j, (var_type, number) in enumerate(var_info):
        if j not in basis_indices and not is_column_zero(A, j):
            if var_type == 1:
                var_names.append(f"x{number}")
            elif var_type == 2:
                var_names.append(f"u{number}")
            elif var_type == 3:
                var_names.append(f"w{number}")
            else:
                var_names.append("?")
            included_cols.append(j)

    header += var_names + ["b"]
    table = [header]

    for i, row in enumerate(A):
        row_cells = [basis[i][0]]
        k_value = "0"
        basis_col = basis[i][1]
        if basis_col != -1:
            k_value = f"{k_row[basis_col]:g}"
        row_cells.append(k_value)

        for j in included_cols:
            row_cells.append(f"{row[j]:g}")

        row_cells.append(f"{b[i]:g}")
        row_cells.append("")
        table.append(row_cells)

    k_cells = ["", "F"]

    estimations = calculate_estimations(basis, A, k_row)
    for j in included_cols:
        k_cells.append(f"{estimations[j]:g}")

    z_value = 0.0
    for (name, idx), bi in zip(basis, b):
        if name.startswith("w"):
            z_value -= bi
    k_cells += [f"{z_value:g}", ""]

    table.append(k_cells)

    return table, basis, included_cols


def format_main_table(A, b, var_info, obj_func, basis=None):
    if basis is None:
        basis = find_basis(A, var_info, b)

    basis_indices = [idx for _, idx in basis if idx != -1]

    header = ["Бп", "c"]
    var_names = []
    included_cols = []

    for j, (var_type, number) in enumerate(var_info):
        if j not in basis_indices and var_type != 3 and not is_column_zero(A, j):
            if var_type == 1:
                var_names.append(f"x{number}")
            elif var_type == 2:
                var_names.append(f"u{number}")
            included_cols.append(j)

    header += var_names + ["b"]
    table = [header]

    for i, row in enumerate(A):
        row_cells = [basis[i][0]]

        c_value = "0"
        basis_col = basis[i][1]
        if basis_col != -1 and basis_col < len(obj_func):
            c_value = f"{obj_func[basis_col]:g}"
        row_cells.append(c_value)

        for j in included_cols:
            if j < len(row):
                row_cells.append(f"{row[j]:g}")

        row_cells.append(f"{b[i]:g}")
        row_cells.append("")
        table.append(row_cells)

    delta_cells = ["", "F"]

    deltas = calculate_deltas(basis, A, obj_func)
    for j in included_cols:
        if j < len(deltas):
            delta_cells.append(f"{deltas[j]:g}")

    f_value = 0.0
    for (name, idx), bi in zip(basis, b):
        if idx != -1 and idx < len(obj_func):
            f_value += obj_func[idx] * bi
    delta_cells += [f"{f_value:g}", ""]

    table.append(delta_cells)

    return table, basis, included_cols


def print_table(table):
    for row in table:
        print(" | ".join(f"{cell:>8}" for cell in row))


def find_pivot_column(table):
    estimations = table[-1][2:-2]

    min_value = 0
    min_index = -1

    for i, val_str in enumerate(estimations):
        try:
            val = float(val_str)
            if val < min_value:
                min_value = val
                min_index = i
        except ValueError:
            continue

    if min_index == -1:
        return None

    return min_index + 2


def find_pivot_row(table, pivot_col):
    min_ratio = float('inf')
    min_index = -1

    for i in range(1, len(table) - 1):
        try:
            a_val = float(table[i][pivot_col])
            b_val = float(table[i][-2])

            if a_val > 0:
                ratio = b_val / a_val
                table[i][-1] = f"{ratio:g}"

                if ratio < min_ratio:
                    min_ratio = ratio
                    min_index = i
        except (ValueError, ZeroDivisionError):
            continue

    if min_index == -1:
        return None

    return min_index


def perform_pivot(A, b, pivot_row, pivot_col):
    pivot_element = A[pivot_row][pivot_col]

    for j in range(len(A[pivot_row])):
        A[pivot_row][j] /= pivot_element
    b[pivot_row] /= pivot_element

    for i in range(len(A)):
        if i != pivot_row:
            factor = A[i][pivot_col]
            for j in range(len(A[i])):
                A[i][j] -= factor * A[pivot_row][j]
            b[i] -= factor * b[pivot_row]

    return A, b


def update_basis(basis, pivot_row, pivot_col, var_info, included_cols=None):
    actual_col = pivot_col
    if included_cols is not None:
        actual_col = included_cols[pivot_col]

    var_type, number = var_info[actual_col]
    if var_type == 1:
        name = f"x{number}"
    elif var_type == 2:
        name = f"u{number}"
    elif var_type == 3:
        name = f"w{number}"
    else:
        name = f"?{actual_col + 1}"

    basis[pivot_row] = (name, actual_col)
    return basis


def solve_phase1(A, b, var_info, artificial_indices, verbose=False):
    """Решает вспомогательную задачу (фаза 1)"""
    A = [row[:] for row in A]  # Создаем копию
    b = b[:]

    basis = find_basis(A, var_info, b)
    iteration = 0
    max_iterations = 50

    if verbose:
        print("\nРешение вспомогательной задачи (фаза 1):")

    while iteration < max_iterations:
        table, basis, included_cols = format_auxiliary_table(A, b, var_info, basis)
        if verbose:
            print(f"\nИтерация {iteration}:")
            print_table(table)

        pivot_col = find_pivot_column(table)
        if pivot_col is None:
            if verbose:
                print("Оптимальное решение вспомогательной задачи найдено.")
            break

        pivot_row = find_pivot_row(table, pivot_col)
        if pivot_row is None:
            if verbose:
                print("Задача неограничена.")
            return None, None, None, None

        if verbose:
            print(f"Главный элемент: строка {pivot_row}, столбец {pivot_col}")

        actual_pivot_col = included_cols[pivot_col - 2]
        A, b = perform_pivot(A, b, pivot_row - 1, actual_pivot_col)
        basis = update_basis(basis, pivot_row - 1, actual_pivot_col, var_info)

        iteration += 1

    # Проверяем наличие искусственных переменных в базисе
    for name, _ in basis:
        if name.startswith("w") and name != "-":
            if verbose:
                print("Система ограничений несовместна.")
            return None, None, None, None

    # Удаляем искусственные переменные
    filtered_A = []
    for row in A:
        filtered_row = []
        for j, coef in enumerate(row):
            if j not in artificial_indices:
                filtered_row.append(coef)
        filtered_A.append(filtered_row)

    filtered_var_info = [var_info[i] for i in range(len(var_info)) if i not in artificial_indices]

    # Обновляем базис
    updated_basis = []
    for name, idx in basis:
        if name.startswith("w"):
            updated_basis.append(("-", -1))
        else:
            new_idx = idx
            for art_idx in sorted(artificial_indices):
                if idx > art_idx:
                    new_idx -= 1
            updated_basis.append((name, new_idx))

    return filtered_A, b, filtered_var_info, updated_basis


def solve_phase2(A, b, var_info, objective, basis, verbose=False):
    """Решает основную задачу (фаза 2)"""
    A = [row[:] for row in A]  # Создаем копию
    b = b[:]

    iteration = 0
    max_iterations = 100

    if verbose:
        print("\nРешение основной задачи (фаза 2):")

    extended_obj = objective.copy()
    for i in range(len(objective), len(var_info)):
        extended_obj.append(0.0)

    while iteration < max_iterations:
        table, basis, included_cols = format_main_table(A, b, var_info, extended_obj, basis)
        if verbose:
            print(f"\nИтерация {iteration}:")
            print_table(table)

        pivot_col = find_pivot_column(table)
        if pivot_col is None:
            if verbose:
                print("Оптимальное решение найдено.")
            break

        pivot_row = find_pivot_row(table, pivot_col)
        if pivot_row is None:
            if verbose:
                print("Задача неограничена.")
            return None, None

        if verbose:
            print(f"Главный элемент: строка {pivot_row}, столбец {pivot_col}")

        actual_pivot_col = included_cols[pivot_col - 2]
        A, b = perform_pivot(A, b, pivot_row - 1, actual_pivot_col)
        basis = update_basis(basis, pivot_row - 1, actual_pivot_col, var_info)

        iteration += 1

    # Возвращаем оптимальное решение
    solution = [0.0] * len(objective)
    for (name, idx), bi in zip(basis, b):
        if name.startswith("x"):
            var_num = int(name[1:]) - 1
            if var_num < len(solution):
                solution[var_num] = bi

    obj_value = sum(solution[i] * objective[i] for i in range(len(objective)))
    return solution, obj_value


def solve_lp_relaxation(objective, constraints, additional_constraints=None, verbose=False):
    """Решает LP-релаксацию задачи"""
    # Добавляем дополнительные ограничения, если есть
    all_constraints = constraints[:]
    if additional_constraints:
        all_constraints.extend(additional_constraints)

    A, b, var_info, artificial_indices = build_canonical_form(objective, all_constraints)

    if not artificial_indices:
        # Нет искусственных переменных, решаем сразу вторую фазу
        basis = find_basis(A, var_info, b)
        return solve_phase2(A, b, var_info, objective, basis, verbose)

    # Есть искусственные переменные, нужна первая фаза
    A_filtered, b_filtered, var_info_filtered, basis_filtered = solve_phase1(
        A, b, var_info, artificial_indices, verbose)

    if A_filtered is None:
        return None, None

    return solve_phase2(A_filtered, b_filtered, var_info_filtered, objective, basis_filtered, verbose)


def is_integer_solution(solution, tolerance=1e-9):
    """Проверяет, является ли решение целочисленным"""
    for val in solution:
        if abs(val - round(val)) > tolerance:
            return False
    return True


def find_branching_variable(solution, tolerance=1e-9):
    """Находит переменную для ветвления (наиболее далекую от целого)"""
    max_frac = 0
    branch_var = -1

    for i, val in enumerate(solution):
        frac_part = abs(val - round(val))
        if frac_part > tolerance and frac_part > max_frac:
            max_frac = frac_part
            branch_var = i

    return branch_var


class BBNode:
    """Узел дерева ветвей и границ"""

    def __init__(self, constraints, depth=0, bound=float('inf'), parent_info=""):
        self.constraints = constraints
        self.depth = depth
        self.bound = bound
        self.solution = None
        self.obj_value = None
        self.is_integer = False
        self.is_feasible = True
        self.parent_info = parent_info


def branch_and_bound(objective, constraints, integer_vars=None, verbose=True):
    """
    Решает задачу целочисленного программирования методом ветвей и границ

    integer_vars: список индексов переменных, которые должны быть целыми
                 (по умолчанию все переменные должны быть целыми)
    """
    if integer_vars is None:
        integer_vars = list(range(len(objective)))

    # Очередь узлов для обработки (используем deque для эффективности)
    queue = deque()

    # Создаем корневой узел
    root = BBNode([], 0, float('inf'), "Корень")
    queue.append(root)

    best_solutions = []  # Теперь храним список всех решений с лучшим значением
    best_value = -float('inf')  # Для задач максимизации
    nodes_processed = 0

    while queue:
        current_node = queue.popleft()
        nodes_processed += 1

        if verbose:
            print(f"\nУзел {nodes_processed} (глубина {current_node.depth}): {current_node.parent_info}")
            if current_node.constraints:
                print("Дополнительные ограничения:")
                for constraint in current_node.constraints:
                    coeffs, sign, rhs = constraint
                    terms = []
                    for i, coef in enumerate(coeffs):
                        if coef != 0:
                            var = f"x{i + 1}"
                            sign_term = "+" if coef > 0 and len(terms) > 0 else ""
                            terms.append(f"{sign_term}{coef:g}{var}")
                    print(f"  {' '.join(terms)} {sign} {rhs}")

        # Решаем LP-релаксацию для текущего узла
        result = solve_lp_relaxation(objective, constraints, current_node.constraints, verbose=False)

        if result[0] is None:
            # Узел недопустим
            current_node.is_feasible = False
            if verbose:
                print("  Недопустимый узел")
            continue

        solution, obj_value = result
        current_node.solution = solution
        current_node.obj_value = obj_value
        current_node.bound = obj_value

        if verbose:
            for i, val in enumerate(solution):
                print(f"    x{i + 1} = {val:.6f}")
            print(f"  Значение ЦФ: {obj_value:.6f}")

        # Проверяем, можно ли отсечь узел по границе
        if obj_value < best_value:
            if verbose:
                print(f"  Отчечен по границе (граница {obj_value:.6f} < лучшее {best_value:.6f})")
            continue

        # Проверяем целочисленность решения для нужных переменных
        integer_solution = [solution[i] for i in integer_vars]
        current_node.is_integer = is_integer_solution(integer_solution)

        if current_node.is_integer:
            # Найдено допустимое целочисленное решение
            if abs(obj_value - best_value) < 1e-9:  # Если значения равны с учетом погрешности
                best_solutions.append(solution)
                if verbose:
                    print(f"  Добавлено альтернативное решение с тем же значением ЦФ")
            elif obj_value > best_value:
                best_value = obj_value
                best_solutions = [solution]
                if verbose:
                    print(f"  Новое лучшее значение: {obj_value:.6f}")
            else:
                if verbose:
                    print(f"  Целочисленное, но не лучше текущего")
            continue

        # Нужно ветвление
        branch_var = find_branching_variable([solution[i] for i in integer_vars])
        if branch_var == -1:
            if verbose:
                print("  Не найдена переменная для ветвления")
            continue

        # Преобразуем локальный индекс в глобальный
        global_branch_var = integer_vars[branch_var]
        branch_value = solution[global_branch_var]

        if verbose:
            print(f"  Ветвление по x{global_branch_var + 1} = {branch_value:.6f}")

        # Создаем левый узел: x_i <= floor(value)
        left_constraint = ([0.0] * len(objective), "<=", math.floor(branch_value))
        left_constraint[0][global_branch_var] = 1.0
        left_constraints = current_node.constraints + [left_constraint]
        left_node = BBNode(
            left_constraints,
            current_node.depth + 1,
            obj_value,
            f"x{global_branch_var + 1} ≤ {math.floor(branch_value)}"
        )
        queue.append(left_node)

        # Создаем правый узел: x_i >= ceil(value)
        right_constraint = ([0.0] * len(objective), ">=", math.ceil(branch_value))
        right_constraint[0][global_branch_var] = 1.0
        right_constraints = current_node.constraints + [right_constraint]
        right_node = BBNode(
            right_constraints,
            current_node.depth + 1,
            obj_value,
            f"x{global_branch_var + 1} ≥ {math.ceil(branch_value)}"
        )
        queue.append(right_node)

    print(f"Обработано узлов: {nodes_processed}")

    if best_solutions:
        for idx, solution in enumerate(best_solutions, 1):
            print(f"\nРешение #{idx}:")
            for i, val in enumerate(solution):
                print(f"x{i + 1} = {val:g}")
        print(f"\nЗначение целевой функции: {best_value:g}")
        return best_solutions, best_value
    else:
        print("\nЦелочисленного решения не существует.")
        return None, None
def solve_integer_programming(filename, integer_vars=None):
    """
    Решает задачу целочисленного программирования методом ветвей и границ
    """
    objective, constraints = parse_input(filename)

    print("Задача целочисленного программирования")
    print("=" * 40)
    print("Целевая функция:")
    print(format_objective(objective))

    print("\nОграничения:")
    for line in format_constraints(constraints):
        print(line)

    if integer_vars is None:
        print(f"\nВсе переменные должны быть целыми: x1, x2, ..., x{len(objective)}")
    else:
        var_names = [f"x{i + 1}" for i in integer_vars]
        print(f"\nЦелочисленные переменные: {', '.join(var_names)}")

    return branch_and_bound(objective, constraints, integer_vars)


# Запуск
if __name__ == "__main__":
    # Пример использования:
    # solve_integer_programming("input.txt")  # Все переменные целые
    # solve_integer_programming("input.txt", [0, 1])  # Только x1 и x2 целые
    solve_integer_programming("input.txt")