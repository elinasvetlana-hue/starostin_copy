# Матрица коэффициентов и свободные члены

#Для единственного решения
# ogr = [ -2, -3, -4, -1, -2, -5] -180
Matriza = [
    [ 1.0,  1.0, 1.0, 0, 0, 0],
    [ 0, 0, 0, 1.0, 1.0, 1.0],
    [ 1.0, 0, 0, 1.0, 0, 0],
    [ 0, 1.0, 0, 0, 1.0, 0],
    [ 0, 0, 1.0, 0, 0, 1],
]
B = [20.0, 40.0, 10.0, 20.0, 30.0]

#Для единственного решения
# Matriza = [
#     [ 2.0,  1.0, -1.0],
#     [-3.0, -1.0,  2.0],
#     [-2.0,  1.0,  2.0]
# ]
# B = [8.0, -11.0, -3.0]

#Для бесконечного количества решений
# Matriza = [[1.0, 1.0, 1.0], [2.0, 3.0, 1.0], [3.0, 4.0, 2.0]]
# B = [2.0, 4.0, 6.0]

#Нет решений
# Matriza = [[1.0, 1.0, 1.0], [2.0, 2.0, 2.0], [1.0, 2.0, 3.0]]
# B = [2.0, 5.0, 6.0]

small = 1e-9

def NumberToStr(val):
    # если число почти ноль, пишем 0, иначе выводим 4 знака
    if abs(val) < small:
        return " 0.0000"
    return f"{val:7.4f}"#форматирование:f — формат числа float, .4f — 4 знака после запятой, 7 — общая ширина строки = 7 символов

def PrintTable(tab, numberX, step, info=None):
    n = len(tab)
    print("\n")#перенос строки
    print("x"*30+f"  ШАГ {step}  "+"x"*30)#разделитель
    print("\n")#перенос строки
    if info is not None:
        r, c, v = info
        print(f"  Разрешающий элемент: строка {r+1}, столбец {c+1} = {v:.4f}")
        print(f"  В строку {r+1} ставлю x{c+1}")
    print("\n")#перенос строки    
    
    print(" "*8+"|", end="")
    for j in range(n):
        print(f"     x{j+1}", end="")
    print(" |   b    ")
    print("_"*60)
    
    for i in range(n):
        if numberX[i] is not None:
            name = f"    x{numberX[i]+1} "
        else:
            name = "    -  "
        print(name + " |", end="")
        for j in range(n):
            print(NumberToStr(tab[i][j]), end="")
        print(" | " + NumberToStr(tab[i][n]))
    print("_"*60)

def RunStep(tab, r, c):
    rasElement = tab[r][c]
    h = len(tab)
    w = len(tab[0])

    print(f"\n1. Делю строку {r+1} на {rasElement:.4f}")
    for j in range(w):
        tab[r][j] = tab[r][j] / rasElement
    tab[r][c] = 1.0  # ставлю 1 вручную, чтобы float не испортил

    print(f"2. Обнуляю столбец {c+1} в других строках")
    for i in range(h):
        if i == r:
            continue
        mult = tab[i][c]  # запоминаю множитель до изменения строки
        if abs(mult) < small:
            print(f"3.   строка {i+1}: уже ноль, пропускаю")
            continue
        print(f"   R{i+1} = R{i+1} - {mult:.4f} * R{r+1}")
        for j in range(w):
            tab[i][j] = tab[i][j] - mult * tab[r][j]
        tab[i][c] = 0.0
    # print("\n")    

def RunMain():
    n = len(Matriza)
    if len(B) != n:
        print("Ошибка: количество уравнений и свободных членов не совпадает")
        return

    # собираю расширенную таблицу [A | b]
    table = []
    for i in range(n):
        line = Matriza[i][:]
        line.append(B[i])
        table.append(line)

    x_list = [None] * n
    step = 1
    cur = 0

    print("Решение системы линейных уравнений методом симплексных преобразований. Елин Петр")
    # Вывод начальной таблицы
    print("\nНачальная таблица:")
    print("_"*60)
    print(" "*8+"|", end="")
    for j in range(n):
        print(f"     x{j+1}", end="")
    print(" |   b    ")
    print("_"*60)
    
    for i in range(n):
        b_name = "   -   " 
        print(b_name + " |", end="")
        for j in range(n):
            print(NumberToStr(table[i][j]), end="")
        print(" | " + NumberToStr(table[i][n]))
    print("_"*60)

    # иду по столбцам
    for c in range(n):
        if cur >= n:
            break

        numberRow = -1
        for r in range(cur, n):
            if abs(table[r][c]) > small:
                numberRow = r
                break

        if numberRow == -1:
            print(f"\nВ столбце x{c+1} нет ненулевых элементов. x{c+1} - свободная переменная.")
            continue

        # если ведущий элемент не в текущей строке, меняю строки местами
        if numberRow != cur:
            table[numberRow], table[cur] = table[cur], table[numberRow]
            x_list[numberRow], x_list[cur] = x_list[cur], x_list[numberRow]

        RasElement = table[cur][c]
        RunStep(table, cur, c)
        x_list[cur] = c
        PrintTable(table, x_list, step, (cur, c, RasElement))
        
        step += 1
        cur += 1

    # проверка на строку вида [0 0 ... 0 | b], где b != 0
    bad = False
    for i in range(n):
        all_zero = True
        for j in range(n):
            if abs(table[i][j]) > small:
                all_zero = False
                break
        if all_zero and abs(table[i][n]) > small:
            bad = True
            break

    if bad:
        print("\nСИСТЕМА НЕ ИМЕЕТ РЕШЕНИЙ.")
        return

    # вытаскиваю ответы
    ans = [None] * n
    for i in range(n):
        if x_list[i] is not None:
            ans[x_list[i]] = table[i][n]

    free_list = []
    for j in range(n):
        if ans[j] is None:
            free_list.append(j)

    if free_list:
        print("\nБЕСКОНЕЧНО МНОГО РЕШЕНИЙ")
        print("Свободные переменные:", [f"x{j+1}" for j in free_list])
        print("Частное решение (свободные = 0):")
        for j in range(n):
            v = 0.0 if ans[j] is None else ans[j]
            print(f"  x{j+1} = {v:.4f}")
    else:
        print("\nЕДИНСТВЕННОЕ РЕШЕНИЕ:")
        for j in range(n):
            print(f"  x{j+1} = {ans[j]:.4f}")

if __name__ == "__main__":
    RunMain()