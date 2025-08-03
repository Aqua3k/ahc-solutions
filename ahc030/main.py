from typing import List, Tuple
import math
from copy import deepcopy
from collections import deque

class Judge:
    def __init__(self, N):
        self.sum_of_costs = 0
        self.query_limit = 2 * N**2
        self.query_count = 0

    comment_cache = []
    def add_comment_to_query(func):
        def wrapper(self, sets: List[Tuple[int, int]]):
            for set in self.comment_cache:
                x,y = set
                print(f"#c {x} {y} #FFFFFF")
            for set in sets:
                x,y = set
                print(f"#c {x} {y} #FF0000")
            self.comment_cache = deepcopy(sets)
            return func(self, sets)
        return wrapper

    @add_comment_to_query
    def query(self, sets: List[Tuple[int, int]]) -> int:
        length = len(sets)
        out = f"q {length}"
        for set in sets:
            x,y = set
            out += f" {x} {y}"
        print(out, flush=True)
        self.sum_of_costs += 1 / math.sqrt(length)
        self.query_count += 1
        return int(input())

    def answer(self, sets: List[Tuple[int, int]]) -> bool:
        length = len(sets)
        out = f"a {length}"
        for set in sets:
            out += f" {set[0]} {set[1]}"
        print(out, flush=True)
        result = int(input())
        if not result:
            self.sum_of_costs += 1
        return bool(result)
    
    def get_cost(self):
        return self.sum_of_costs

class Polyomino:
    def __init__(self, array: List[int]):
        self.size = array[0]
        self.positions = []
        self.max_x = 0
        self.max_y = 0
        for i in range(self.size):
            x, y = array[2*i+1], array[2*i+2]
            self.max_x = max(self.max_x, x)
            self.max_y = max(self.max_y, y)
            self.positions.append((x, y))

class SolverTemplate:
    def __init__(self, N, M, eps, polyominos):
        self.N = N
        self.M = M
        self.eps = eps
        self.polyominos: List[Polyomino] = polyominos
        self.polyominos.sort(key= lambda x : x.size, reverse=True)
        self.judge = Judge(self.N)
        
    def query(self, sets: List[Tuple[int, int]]) -> int:
        return self.judge.query(sets)

    def answer(self, sets: List[Tuple[int, int]]) -> bool:
        return self.judge.answer(sets)
    
    @property
    def cost(self):
        return self.judge.get_cost()
    
    def solve(self):
        has_oil = []
        for i in range(self.N):
            for j in range(self.N):
                if self.query([[i,j]]) != 0:
                    has_oil.append([i, j])
        result = self.answer(has_oil)
        assert result

class OnePositionSolver(SolverTemplate):
    def __init__(self, N, M, eps, polyominos):
        super().__init__(N, M, eps, polyominos)
    
    def solve(self):
        sum_of_size = 0
        for poly in self.polyominos:
            sum_of_size += poly.size

        priority = []
        for i in range(self.N):
            for j in range(self.N):
                # 真ん中から探す
                dist = abs(self.N//2 - i) + abs(self.N//2 - j)
                priority.append([dist, i, j])
        priority.sort(key= lambda val : val[0])
        queue = deque([[x,y] for _,x,y in priority])

        searched = [[0 for i in range(self.N)] for j in range(self.N)]
        found_size = 0
        rinsetsu = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        answer = []
        while queue:
            x,y = queue.popleft()
            if searched[x][y]:
                continue
            if sum_of_size <= found_size:
                break
            searched[x][y] = 1
            result = self.query([[x,y]])
            if result == 0:
                continue
            found_size += result
            answer.append([x,y])
            for dx, dy in rinsetsu:
                if 0 <= x+dx < self.N and 0 <= y+dy < self.N:
                    if not searched[x+dx][y+dy]:
                        queue.appendleft([x+dx, y+dy])

        result = self.answer(answer)
        assert result

class Solver(SolverTemplate):
    def __init__(self, N, M, eps, polyominos):
        super().__init__(N, M, eps, polyominos)
        self.probability = [[0 for i in range(self.N)] for j in range(self.N)]
    
    def solve(self):
        for poly in self.polyominos:
            for i in range(self.N - poly.max_x):
                for j in range(self.N - poly.max_y):
                    sets = [[x+i, y+j] for x,y in deepcopy(poly.positions)]
                    count = self.query(sets)
                    if poly.size * 0.9 <= count:
                        for x, y in sets:
                            self.probability[x][y] += 1
                        print(f"# count {i} {j} {count}")
        
        for prob in self.probability:
            out = ""
            for x in prob:
                out += f"{x}".rjust(3)
            print(f"# {out}")

line = input().split()
N = int(line[0])
M = int(line[1])
eps = float(line[2])
polyominos: List[Polyomino] = []
judge = Judge(N)
for _ in range(M):
    line = list(map(int,input().split()))
    polyominos.append(Polyomino(line))

solver = OnePositionSolver(N,M,eps,polyominos)
solver.solve()
