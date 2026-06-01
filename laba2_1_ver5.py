import numpy as np

# дано

# функция1:
# Z = -2x1 -3x2 -4x3 -x4 -2x5 -5x6

c = np.array([-2, -3, -4, -1, -2, -5], dtype=float)

A = np.array([
    [1, 1, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1],
    [1, 0, 0, 1, 0, 0],
    [0, 1, 0, 0, 1, 0],
    [0, 0, 1, 0, 0, 1]
], dtype=float)

# Правая часть

b = np.array([
    20,
    40,
    10,
    20,
    30
], dtype=float)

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
# c = np.array([2, 3, 1, 4, 2, 5], dtype=float)

# A = np.array([
#    [1, -1,  1,  0,  0,  0],
#    [0,  0,  0,  1, -1,  1],
#    [1,  0,  0, -1,  0,  0],
#    [0,  1,  0,  0, -1,  0],
#    [0,  0,  1,  0,  0, -1]
# ], dtype=float)

# b = np.array([
#     20,
#     40,
#     10,
#     20,
#     30
# ], dtype=float)


# получить размеры
m , n = A . shape


# создать имена переменных
nm = []
for i in range (n):
    nm.append("x"+str(i+1))


# найти начальный базис
bs = [-1] * m
used = []
for i in range (m) :

    unit = [0.0]*m
    unit[i] = 1.0

    for j in range (A.shape[1]) :
        col = A[:, j]
        is_eq = True
        for k in range (m) :
            if col[k] != unit[k] :
                is_eq = False
                break
        if is_eq :
            if j not in used :
                bs[i] = j
                used.append(j)
                break


# добавить искусственные переменные
ai = []
for i in range (m) :

    if bs[i] == -1 :

        new_col = np.zeros((m, 1))
        new_col[i, 0] = 1.0

        A = np.hstack((A, new_col))

        c = np.append(c, -1000000)

        nm.append("a"+str(i+1))

        new_i = A.shape[1] - 1
        bs[i] = new_i
        ai.append(new_i)


# обновить размеры
m , n = A . shape


# создать таблицу
t = np.zeros((m+1, n+1))
for i in range (m) :
    for j in range (n) :
        t[i, j] = A[i, j]
    t[i, -1] = b[i]

for j in range (n) :
    t[m, j] = -c[j]


# исправить Z строку
for i in range (m) :
    col_idx = bs[i]
    coef = t[m, col_idx]
    if coef != 0 :
        for k in range (len(t[m])) :
            t[m, k] = t[m, k] - coef * t[i, k]


# вывести начальную таблицу
it = 0
print("\n" + "=" * 100)
print("НАЧАЛЬНАЯ СИМПЛЕКС-ТАБЛИЦА")
print("=" * 100)
headers = ["Базис"] + nm + ["b"]
for h in headers :
    print(f"{h:>10}", end="")
print()
for i in range (m) :
    bv = nm[bs[i]]
    print(f"{bv:>10}", end="")
    for v in t[i] :
        print(f"{v:>10.3f}", end="")
    print()
print(f"{'Z':>10}", end="")
for v in t[m] :
    print(f"{v:>10.3f}", end="")
print()
print("=" * 100)


# запустить основной цикл
while True :

    # найти ведущий столбец
    z = []
    for j in range (n) :
        z.append(t[m, j])
    min_val = z[0]
    for val in z :
        if val < min_val :
            min_val = val

    if min_val >= 0 :
        print("\nАлгоритм завершен")
        break

    pc = 0
    for j in range (len(z)) :
        if z[j] == min_val :
            pc = j
            break


    # найти ведущую строку
    th = []
    for i in range (m) :
        elem = t[i, pc]
        if elem > 0 :
            ratio = t[i, -1] / elem
            th.append(ratio)
        else:
            th.append(float('inf'))

    min_th = th[0]
    for val in th :
        if val < min_th :
            min_th = val

    if min_th == float('inf') :
        print("\nЦелевая функция не ограничена.")
        exit()

    pr = 0
    for i in range (len(th)) :
        if th[i] == min_th :
            pr = i
            break

    pe = t[pr, pc]
    ent = nm[pc]
    lev = nm[bs[pr]]
    bs[pr] = pc


    # выполнить гаусс-жордан
    for j in range (n+1) :
        t[pr, j] = t[pr, j] / pe
    for i in range (m+1) :
        if i != pr :
            factor = t[i, pc]
            for j in range (n+1) :
                t[i, j] = t[i, j] - factor * t[pr, j]

    it = it + 1


    # вывести таблицу итерации
    print("\n" + "=" * 100)
    print(f"ИТЕРАЦИЯ #{it}")
    print(f"Разрешающий элемент:"
          f" строка={pr},"
          f" столбец={pc}")
    print(f"Входит в базис : {ent}")
    print(f"Выходит из базиса: {lev}")
    print("=" * 100)
    headers = ["Базис"] + nm + ["b"]
    for h in headers :
        print(f"{h:>10}", end="")
    print()
    for i in range (m) :
        bv = nm[bs[i]]
        print(f"{bv:>10}", end="")
        for v in t[i] :
            print(f"{v:>10.3f}", end="")
        print()
    print(f"{'Z':>10}", end="")
    for v in t[m] :
        print(f"{v:>10.3f}", end="")
    print()
    print("=" * 100)


# проверить искусственные переменные
for idx in ai :
    is_in = False
    row = -1
    for r in range (m) :
        if bs[r] == idx :
            is_in = True
            row = r
            break
    if is_in :
        if abs(t[row, -1]) > 1e-8 :
            print("\nРешение не существует.")
            exit()


# извлечь решение
s = np.zeros(n)
for i in range (m) :
    s[bs[i]] = t[i, -1]


# вывести результат
print("\n" + "=" * 100)
print("ОПТИМАЛЬНОЕ РЕШЕНИЕ")
print("=" * 100)
for i in range (len(nm)) :
    if not nm[i].startswith("a") :
        print(f"{nm[i]} = {s[i]:.3f}")
print(f"\nМаксимальное значение Z = {t[m, -1]:.3f}")
print("=" * 100)