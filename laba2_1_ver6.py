import numpy as np
from itertools import combinations

# ============================================================
# ИСХОДНЫЕ ДАННЫЕ
# ============================================================
c = np.array([-2, -3, -4, -1, -2, -5], dtype=float)
A = np.array([
    [1, 1, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1],
    [1, 0, 0, 1, 0, 0],
    [0, 1, 0, 0, 1, 0],
    [0, 0, 1, 0, 0, 1]
], dtype=float)
b = np.array([20, 40, 10, 20, 30], dtype=float)

m, n = A.shape
tol = 1e-8
names = [f"x{i+1}" for i in range(n)]

# ============================================================
# 1. УДАЛЕНИЕ ЛИНЕЙНО ЗАВИСИМЫХ СТРОК
# ============================================================
indep_rows = []
for i in range(m):
    test = np.vstack([A[indep_rows, :], A[i:i+1, :]]) if indep_rows else A[i:i+1, :]
    if np.linalg.matrix_rank(test, tol=tol) > len(indep_rows):
        indep_rows.append(i)

A = A[indep_rows]
b = b[indep_rows]
m = len(indep_rows)
print(f"✓ Ранг системы: {m} (удалено {5-m} зависимых строк)")

# ============================================================
# 2. ПОИСК НАЧАЛЬНОГО ДОПУСТИМОГО БАЗИСА
# ============================================================
basis = None
for cols in combinations(range(n), m):
    B = A[:, cols]
    if abs(np.linalg.det(B)) > tol:
        try:
            xB = np.linalg.solve(B, b)
            if np.all(xB >= -tol):
                basis = list(cols)
                xB = np.maximum(xB, 0.0)
                break
        except np.linalg.LinAlgError:
            continue

if basis is None:
    raise ValueError("Не найден допустимый начальный базис.")

print(f"✓ Начальный базис: {[names[j] for j in basis]}")

# ============================================================
# 3. ПОСТРОЕНИЕ КАНОНИЧЕСКОЙ СИМПЛЕКС-ТАБЛИЦЫ
# ============================================================
B = A[:, basis]
B_inv = np.linalg.inv(B)
c_B = c[basis]
y = c_B @ B_inv  # двойственные оценки

table = np.zeros((m + 1, n + 1))
table[:m, :n] = B_inv @ A
table[:m, -1] = B_inv @ b

for j in range(n):
    table[m, j] = c[j] - y @ A[:, j]
table[m, -1] = c_B @ (B_inv @ b)

def print_table(it, entering="", leaving=""):
    print(f"\n{'='*75}")
    title = f"Итерация {it}" if it > 0 else "НАЧАЛЬНАЯ КАНОНИЧЕСКАЯ ТАБЛИЦА"
    print(title)
    if entering: print(f"Входит: {entering} | Выходит: {leaving}")
    print(f"{'Базис':>7}", *[f"{nm:>9}" for nm in names], f"{'b':>9}")
    for i in range(m):
        print(f"{names[basis[i]]:>7}", *[f"{table[i,j]:>9.3f}" for j in range(n+1)])
    print(f"{'Δ':>7}", *[f"{table[m,j]:>9.3f}" for j in range(n+1)])
    print(f"{'Z':>7} {table[m,-1]:>9.3f}")
    print(f"{'='*75}")

print_table(0)

# ============================================================
# 4. ЦИКЛ СИМПЛЕКСНЫХ ПРЕОБРАЗОВАНИЙ
# ============================================================
it = 0
while True:
    it += 1
    
    # Оптимальность для МАКСИМИЗАЦИИ: все Δⱼ <= 0
    if np.all(table[m, :n] <= tol):
        print("\n✅ Оптимальное решение найдено.")
        break
    
    pivot_col = np.argmax(table[m, :n])
    if table[m, pivot_col] <= tol:
        break
        
    col = table[:m, pivot_col]
    rhs = table[:m, -1]
    
    # 🛠 ИСПРАВЛЕНИЕ: безопасный расчёт отношений без предупреждений
    ratios = np.full(m, np.inf)
    mask = col > tol
    if not np.any(mask):
        raise ValueError("Целевая функция не ограничена сверху.")
    ratios[mask] = rhs[mask] / col[mask]
    
    pivot_row = np.argmin(ratios)
    
    entering = names[pivot_col]
    leaving = names[basis[pivot_row]]
    
    # Жорданово исключение
    pivot = table[pivot_row, pivot_col]
    table[pivot_row, :] /= pivot
    for i in range(m + 1):
        if i != pivot_row:
            table[i, :] -= table[i, pivot_col] * table[pivot_row, :]
    
    basis[pivot_row] = pivot_col
    print_table(it, entering, leaving)

# ============================================================
# 5. РЕЗУЛЬТАТ
# ============================================================
x_opt = np.zeros(n)
for i, bv in enumerate(basis):
    x_opt[bv] = table[i, -1]

Z_opt = c @ x_opt

print("\n" + "="*75)
print("ОТВЕТ")
print("="*75)
for i in range(n):
    if x_opt[i] > 1e-6:
        print(f"{names[i]} = {x_opt[i]:.4f}")
print(f"\nМаксимальное значение Z = {Z_opt:.4f}")
print("="*75)