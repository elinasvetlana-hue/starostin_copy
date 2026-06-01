# ==================== НАСТРОЙКИ ЗАДАЧИ ====================
ogr = [-2, -3, -4, -1, -2, -5]  # Коэффициенты ЦФ (максимизация)

Matriza = [
    [ 1.0,  1.0, 1.0, 0.0, 0.0, 0.0],
    [ 0.0,  0.0, 0.0, 1.0, 1.0, 1.0],
    [ 1.0,  0.0, 0.0, 1.0, 0.0, 0.0],
    [ 0.0,  1.0, 0.0, 0.0, 1.0, 0.0],
    [ 0.0,  0.0, 1.0, 0.0, 0.0, 1.0],
]
B = [20.0, 40.0, 10.0, 20.0, 30.0]

small = 1e-9
MAX_ITER = 1000

# ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================
def NumToStr(v):
    return " 0.0000" if abs(v) < small else f"{v:8.4f}"

def PrintTableau(T, basis, m, n_orig, phase, step):
    print(f"\n{'='*65}")
    print(f"{' ФАЗА ' + str(phase) + ' | ИТЕРАЦИЯ ' + str(step):^65}")
    print(f"{'='*65}")
    print("Базис |", end="")
    for j in range(n_orig): print(f"  x{j+1:2d}", end="")
    print(" |   RHS  ")
    print("-"*65)
    for i in range(m):
        name = f"x{basis[i]+1:2d}" if basis[i] is not None else "  -  "
        print(f"{name:5s} |", end="")
        for j in range(n_orig): print(NumToStr(T[i][j]), end="")
        print(f" | {NumToStr(T[i][-1])}")
    print("-"*65)
    print("   Z  |", end="")
    for j in range(n_orig): print(NumToStr(T[m][j]), end="")
    print(f" | {NumToStr(T[m][-1])}")
    print("="*65)

def FindPivot(T, m, n):
    # 1. Входящая переменная (наименьший отрицательный индекс)
    p_col = -1
    for j in range(n):
        if T[m][j] < -small and (p_col == -1 or T[m][j] < T[m][p_col]):
            p_col = j
    if p_col == -1: 
        return -1, -1  # ✅ Исправлено: возвращаем (-1, -1) вместо (None, None)

    # 2. Исходящая переменная (минимальное положительное отношение)
    p_row = -1
    min_ratio = float('inf')
    for i in range(m):
        if T[i][p_col] > small:
            ratio = T[i][-1] / T[i][p_col]
            if ratio < min_ratio - small:
                min_ratio = ratio
                p_row = i
    return p_row, p_col

def Pivot(T, m, n, r, c):
    div = T[r][c]
    for j in range(n + 1): T[r][j] /= div
    T[r][c] = 1.0
    for i in range(m + 1):
        if i == r: continue
        mult = T[i][c]
        if abs(mult) < small: continue
        for j in range(n + 1): T[i][j] -= mult * T[r][j]
        T[i][c] = 0.0

# ==================== ДВУХФАЗНЫЙ СИМПЛЕКС-МЕТОД ====================
def SolveTwoPhaseSimplex():
    m = len(Matriza)
    n = len(ogr)
    
    # 1. Поиск естественного базиса (единичные столбцы)
    basis = [None] * m
    used_rows = set()
    for j in range(n):
        ones, zeros = [], 0
        for i in range(m):
            if abs(Matriza[i][j] - 1.0) < small: ones.append(i)
            elif abs(Matriza[i][j]) > small: zeros += 1
        if len(ones) == 1 and zeros == 0:
            r = ones[0]
            if r not in used_rows:
                basis[r] = j
                used_rows.add(r)

    # 2. Определение строк, нуждающихся в искусственных переменных
    art_rows = [i for i in range(m) if basis[i] is None]
    num_art = len(art_rows)

    # 3. Формирование расширенной таблицы [A | I_art | b]
    T = []
    for i in range(m):
        row = Matriza[i][:]
        for k in range(num_art):
            row.append(1.0 if art_rows[k] == i else 0.0)
        row.append(B[i])
        T.append(row)
        
    # Назначаем искусственные переменные в базис
    for k, row_idx in enumerate(art_rows):
        basis[row_idx] = n + k
        
    n_total = n + num_art

    # 4. Функция цели Фазы 1: Max W = -Σ(art)
    obj_row = [0.0] * n_total + [0.0]
    rhs_sum = sum(B[i] for i in art_rows)
    obj_row[-1] = -rhs_sum
    for j in range(n):  # Коэффициенты только для исходных переменных
        obj_row[j] = sum(T[i][j] for i in art_rows)
    T.append(obj_row)

    print("🔷 ДВУХФАЗНЫЙ СИМПЛЕКС-МЕТОД")
    if num_art > 0: print(f"   Добавлено искусственных переменных: {num_art} (поиск ДБР)")

    # ================= ФАЗА 1 =================
    step = 1
    while step <= MAX_ITER:
        r, c = FindPivot(T, m, n_total)
        if c == -1: break  # ✅ Корректная проверка завершения
        basis[r] = c
        Pivot(T, m, n_total, r, c)
        step += 1

    if T[m][-1] < -small:
        print("\n❌ Система ограничений несовместна. Решений нет.")
        return
    print(f"\n✅ Фаза 1 завершена. Найдено допустимое базисное решение.")
    PrintTableau(T, basis, m, n, 1, step-1)

    # Убираем искусственные столбцы
    T = [row[:n] + [row[-1]] for row in T]
    basis = [b if b < n else None for b in basis]  # Искусственные выходим из базиса

    # ================= ФАЗА 2 =================
    # Восстанавливаем исходную ЦФ и обнуляем базисные коэффициенты
    c_row = ogr[:] + [0.0]
    for i in range(m):
        if basis[i] is not None:
            var_idx = basis[i]
            for j in range(n + 1):
                c_row[j] -= ogr[var_idx] * T[i][j]
            c_row[-1] += ogr[var_idx] * T[i][-1]
    T[m] = c_row

    step = 1
    while step <= MAX_ITER:
        r, c = FindPivot(T, m, n)
        if c == -1: break
        basis[r] = c
        Pivot(T, m, n, r, c)
        step += 1
        
    PrintTableau(T, basis, m, n, 2, step-1)

    # Извлечение решения
    sol = [0.0] * n
    for i in range(m):
        if basis[i] is not None: sol[basis[i]] = T[i][-1]
        
    Z = sum(ogr[j] * sol[j] for j in range(n))
    print("\n📊 ИТОГОВОЕ РЕШЕНИЕ:")
    print("-"*40)
    for j in range(n):
        status = "★ базисная" if j in basis else "свободная"
        print(f"  x{j+1:2d} = {sol[j]:8.4f}  ({status})")
    print("-"*40)
    print(f"  Z = {Z:8.4f}")
    return sol, Z

if __name__ == "__main__":
    SolveTwoPhaseSimplex()