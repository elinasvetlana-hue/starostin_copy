import math #для математических функций
import matplotlib.pyplot as plt #для рисования графиков

def func(x):
    # Исходное уравнение: f(x) = ln(1+2x) + x - 2
    # Возвращает значение функции в точке x
    return math.log(1 + 2 * x) + x - 2

def deriv1(x):
    # Первая производная f'(x) = 2/(1+2x) + 1
    # Нужна для метода Ньютона и проверки сходимости
    return 2 / (1 + 2 * x) + 1

def deriv2(x):
    # Вторая производная f''(x) = -4/(1+2x)^2
    # Нужна для проверки условия сходимости
    return -4 / (1 + 2 * x) ** 2

def phi_func(x):
    # Функция итерационного процесса: преобразует f(x)=0 к виду x = phi(x)
    # Получаю: x = 2 - ln(1+2x)
    return 2 - math.log(1 + 2 * x)

nach_otr = 0.5      # Левая граница интервала [a, b]
kon_otr = 1.4       # Правая граница интервала
eps = 0.00001       # Требуемая точность вычислений (e)
max_shagov = 50     # Максимальное число итераций (защита от зацикливания)

# ПРОВЕРКА УСЛОВИЯ СХОДИМОСТИ (max|f''| <= 2*min|f'|)

print("Проверка условия сходимости: maxi <= 2*mini")

# Нахожу минимальный модуль первой производной на концах отрезка
min_df = min(abs(deriv1(nach_otr)), abs(deriv1(kon_otr)))
# Нахожу максимальный модуль второй производной на концах отрезка
max_d2f = max(abs(deriv2(nach_otr)), abs(deriv2(kon_otr)))

# Вывожу промежуточные значения для отчёта
print(f"   mini = min|f'(x)| = {min_df:.5f}")
print(f"   maxi = max|f''(x)| = {max_d2f:.5f}")
print(f"   2*mini = {2 * min_df:.5f}")

# Если условие не выполняется, сузить интервал пополам методом половинного деления
if max_d2f <= 2 * min_df:
    print(" Условие выполняется. Интервал оставляю без изменений.")
else:
    print(" Условие НЕ выполняется. Делю интервал пополам.")
    seredina = (nach_otr + kon_otr) / 2
    # Проверка, на какой половине меняется знак функции (там лежит корень)
    if func(nach_otr) * func(seredina) < 0:
        kon_otr = seredina
    else:
        nach_otr = seredina
    print(f"   Новый суженный интервал: [{nach_otr:.4f}; {kon_otr:.4f}]")

# КОМБИНИРОВАННЫЙ МЕТОД (НЬЮТОН + ХОРДЫ)
print("\nЗапуск комбинированного метода (Ньютон + Хорды)")

# Выбор стартовых точек по правилу знаков: f(x) * f''(x) > 0
# Если производная и функция одного знака, начинаем Ньютон с этой точки
if func(nach_otr) * deriv2(nach_otr) > 0:
    x_njut = nach_otr
    x_hord = kon_otr
else:
    x_njut = kon_otr
    x_hord = nach_otr

# Создать списки для сохранения истории шагов (координата x, значение f(x))
history_njut = [(x_njut, func(x_njut))]
history_hord = [(x_hord, func(x_hord))]

# Цикл итераций комбинированного метода
for _ in range(max_shagov):
    # 1. Делать шаг методом хорд (секущих)
    # Формула: x_new = x_old - f(x_old)*(x_other - x_old)/(f(x_other) - f(x_old))
    x_hord_new = x_hord - func(x_hord) * (x_njut - x_hord) / (func(x_njut) - func(x_hord))
    
    # 2. Делать шаг методом Ньютона (касательных)
    # Формула: x_new = x_old - f(x_old)/f'(x_old)
    x_njut_new = x_njut - func(x_njut) / deriv1(x_njut)
    
    # Сохранить новые точки в историю
    history_hord.append((x_hord_new, func(x_hord_new)))
    history_njut.append((x_njut_new, func(x_njut_new)))
    
    # Проверить условие остановки: расстояние между приближениями меньше eps
    if abs(x_njut_new - x_hord_new) < eps:
        break
        
    # Обновить текущие точки для следующего шага
    x_hord, x_njut = x_hord_new, x_njut_new

# Итоговый корень берется как среднее арифметическое двух последних приближений
root_komb = (x_hord + x_njut) / 2
print(f"  Комбинированный метод: корень найден x* = {root_komb:.8f}")

#  МЕТОД ПРОСТЫХ ИТЕРАЦИЙ

print("\n Запуск метода простых итераций")

# Начинаю с середины текущего интервала
x_tek_iter = (nach_otr + kon_otr) / 2
history_iter = [(x_tek_iter, func(x_tek_iter))]

for _ in range(max_shagov):
    # Вычисляю следующее приближение через функцию phi(x)
    x_next_iter = phi_func(x_tek_iter)
    history_iter.append((x_next_iter, func(x_next_iter)))
    
    # Проверяю точность сходимости
    if abs(x_next_iter - x_tek_iter) < eps:
        break
        
    # Перехожу к следующей итерации
    x_tek_iter = x_next_iter

root_iter = x_next_iter
print(f"  Метод итераций     : корень найден x* = {root_iter:.8f}")

# ПОДГОТОВКА ДАННЫХ ДЛЯ ГРАФИКА
print("\nПостроение графика функции и методов")

# Генерация массива точек для отрисовки основной кривой
graph_x = []
graph_y = []
tek_x = -0.3
while tek_x <= 2.0:
    graph_x.append(tek_x)
    graph_y.append(func(tek_x))
    tek_x = tek_x + 0.01  # Шаг сетки 0.01

# ОТРИСОВКА ГРАФИКА В MATPLOTLIB

plt.figure(figsize=(12, 9))

# 1. Рисую саму функцию f(x)
plt.plot(graph_x, graph_y, color='#2563EB', linewidth=2, label='f(x) = ln(1+2x) + x - 2')

# 2. Рисую оси координат
plt.axhline(0, color='black', linewidth=0.8, alpha=0.6)
plt.axvline(0, color='black', linewidth=0.8, alpha=0.6)

# 3. Подсвечиваю рабочий интервал [a, b]
plt.axvspan(nach_otr, kon_otr, color='#FBBF24', alpha=0.15, label=f'Интервал [{nach_otr}; {kon_otr}]')


# 4. Отрисовка шагов метода Ньютона (касательные до оси X)
for i in range(len(history_njut) - 1):
    x_curr, y_curr = history_njut[i]
    x_next, y_next = history_njut[i+1]
    
    # Рисую линию касательной только для первых 3 шагов, чтобы не перегружать график
    if i < 3:
        label_txt = 'Метод Ньютона' if i == 0 else ""
        plt.plot([x_curr, x_next], [y_curr, 0], 'g--', linewidth=1.5, alpha=0.9, label=label_txt)
    
    # Настраиваю размер и прозрачность маркеров (первые 4 шага ярче)
    razmer = 10 if i < 4 else 5
    prozrach = 1.0 if i < 4 else 0.4
    plt.plot(x_curr, y_curr, '^', color='green', markersize=razmer,
             markeredgecolor='white', markeredgewidth=1.5, alpha=prozrach, zorder=4)


# 5. Отрисовка шагов метода хорд (секущие между точками на кривой)
for i in range(len(history_hord) - 1):
    x_curr, y_curr = history_hord[i]
    x_next, y_next = history_hord[i+1]
    
    if i < 3:
        label_txt = 'Метод хорд' if i == 0 else ""
        plt.plot([x_curr, x_next], [y_curr, y_next], '-.', color='#EA580C', linewidth=2, alpha=0.95, label=label_txt)
    
    razmer = 9 if i < 4 else 5
    prozrach = 1.0 if i < 4 else 0.4
    plt.plot(x_curr, y_curr, 'o', color='#EA580C', markersize=razmer,
             markeredgecolor='white', markeredgewidth=1.5, alpha=prozrach, zorder=4)


# 6. Отрисовка шагов метода простых итераций (стрелки и вертикали) 
for i in range(len(history_iter) - 1):
    x_old, y_old = history_iter[i]
    x_new, y_new = history_iter[i+1]
    
    # Смещаю каждую следующую стрелку по Y, чтобы они не накладывались
    y_sdvig = -0.06 - i * 0.04
    label_txt = 'Метод итераций' if i == 0 else ""
    
    if i < 4:  # Рисую только первые 4 шага для наглядности
        # Стрелка перехода x_k -> x_{k+1} на уровне y_sdvig
        plt.arrow(x_old, y_sdvig, x_new - x_old, 0,
                  head_width=0.02, head_length=0.008,
                  fc='#D946EF', ec='#D946EF', alpha=0.85,
                  length_includes_head=True, linewidth=0.5, label=label_txt)
        
        # Пунктир от оси X до уровня стрелки
        plt.plot([x_old, x_old], [0, y_sdvig], '--', color='#D946EF', linewidth=1, alpha=0.6)
        
        # Вертикаль от оси X до кривой f(x) (только для первого шага)
        if i == 0:
            plt.plot([x_old, x_old], [0, y_old], ':', color='#D946EF', linewidth=2, alpha=0.8)
            
    # Маркеры точек на оси X
    razmer = 9 if i < 4 else 5
    prozrach = 1.0 if i < 4 else 0.4
    plt.plot(x_old, 0, 's', color='#D946EF', markersize=razmer,
             markeredgecolor='white', markeredgewidth=1.5, alpha=prozrach, zorder=5)

# Отмечаю самую последнюю точку итераций отдельно
plt.plot(history_iter[-1][0], 0, 's', color='#D946EF', markersize=9,
         markeredgecolor='white', markeredgewidth=1.5, zorder=5)


# 7. Отмечаю найденный корень и добавляю подпись
plt.plot(root_komb, 0, 'o', markersize=14, markerfacecolor='red',
         markeredgecolor='darkred', markeredgewidth=2,
         label=f'Корень x* ≈ {root_komb:.5f}', zorder=7)

# Выноска с точным значением корня и проверкой f(x*)
plt.annotate(f'x* = {root_komb:.5f}\nf(x*) = {func(root_komb):.1e}',
             xy=(root_komb, 0), xytext=(root_komb, 0.7),
             fontsize=10, fontweight='bold', color='red',
             bbox=dict(boxstyle='round,pad=0.4', facecolor='#FECACA', edgecolor='red'),
             arrowprops=dict(arrowstyle='->', color='red', lw=1.5),
             ha='center', va='bottom')


# 8. Финальное оформление графика 
plt.title('Численные методы решения уравнения. Выполнил Елин Петр', fontsize=15, fontweight='bold', pad=15)
plt.xlabel('x', fontsize=12)
plt.ylabel('f(x)', fontsize=12)
plt.grid(True, linestyle=':', alpha=0.5)
plt.legend(loc='upper left', fontsize=10, framealpha=0.95)
plt.xlim(0.3, 1.6)   # Ограничиваю окно просмотра по X
plt.ylim(-1.3, 1.0)  # Ограничиваю окно просмотра по Y
plt.tight_layout()   # Убираю лишние отступы

# Сохраняю картинку в файл и показываю на экране
plt.savefig('graph_result.png', dpi=300, bbox_inches='tight')
print("График успешно сохранён в 'graph_result.png'")
plt.show()

# ОТЧЁТ О РЕЗУЛЬТАТАХ

print("РЕЗУЛЬТАТЫ")
print(f"Комбинированный метод : x* = {root_komb:.8f}")
print(f"Метод итераций       : x* = {root_iter:.8f}")
print(f"Проверка: f(x*)      = {func(root_komb):.2e}  (должно быть ≈ 0)")
print(f"Разница между методами: {abs(root_komb - root_iter):.2e}")

