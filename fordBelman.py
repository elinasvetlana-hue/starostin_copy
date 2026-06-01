from collections import defaultdict
import math

def ford_bellman_verbose(graph, start):
    d = {v: math.inf for v in graph}
    parent = {v: None for v in graph}
    d[start] = 0
    S = {start}

    n = len(graph)
    history = []

    vertices = sorted(graph.keys())

    for i in range(n + 1):  # n+1 шаг, включая итоговый
        d_snapshot = {v: d[v] for v in vertices}
        p_snapshot = {v: parent[v] for v in vertices}
        history.append((i, sorted(S), d_snapshot, p_snapshot))

        Q = set()
        for v in S:
            for w, cost in graph[v]:
                if d[w] > d[v] + cost:
                    d[w] = d[v] + cost
                    parent[w] = v
                    Q.add(w)
        if not Q:
            break
        S = Q

    # Проверка на отрицательный цикл
    has_negative_cycle = False
    for v in graph:
        for w, cost in graph[v]:
            if d[w] > d[v] + cost:
                has_negative_cycle = True
                break
        if has_negative_cycle:
            break

    # Печать заголовка таблицы
    header = f"{'k':<3} | {'S':<15} | " + ' '.join(f"{v:^6}" for v in vertices) + " | " + ' '.join(f"{v:^6}" for v in vertices)
    print(header)
    print("-" * len(header))

    for k, S_set, d_snap, p_snap in history:
        S_str = ','.join(S_set)
        d_str = ' '.join(f"{d_snap[v] if d_snap[v] != math.inf else '∞':^6}" for v in vertices)
        p_str = ' '.join(f"{p_snap[v] if p_snap[v] is not None else '-':^6}" for v in vertices)
        print(f"{k:<3} | {S_str:<15} | {d_str} | {p_str}")

    if has_negative_cycle:
        print("\nОбнаружен отрицательный цикл!")
    else:
        # Выводим кратчайшие пути в нужном формате
        print("\nКратчайшие пути:")
        for v in sorted(vertices):
            if v == start:
                continue
            path = []
            current = v
            while current is not None:
                path.append(current)
                current = parent[current]
            path.reverse()
            print(f"вершина {v} -> {' '.join(path)}")

graph = {
    # '1': [('2', 4), ('3', 7), ('4', 5)],
    # '2': [('4', 4)],
    # '3': [('6', 6)],
    # '4': [('3', 1), ('5', -3), ('7', 3)],
    # '5': [('2', 1), ('7', 4)],
    # '6': [('4', -1)],
    # '7': [('6', 1)],
    '1': [('2', 1), ('3', 2)],
    '2': [('6', 2), ('3', -1)],
    '3': [('5', 3), ('4', 2)],
    '4': [('5', -1)],
    '5': [('7', 4)],
    '6': [('5', -2)],
}

# Запуск
ford_bellman_verbose(graph, '1')