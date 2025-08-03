"""方針とか

* よさげな木を作る
    深いところが多いと、無駄が多くなる気がする

    試しにスコアが高いseedと低いseedで木を可視化してみたら
    そんな傾向があった気がする

    木の可視化方法
    
"""

from collections import deque, defaultdict
import sys
import time
import random
import math
import copy

import sys
sys.setrecursionlimit(10**7)
try:
    import pypyjit
    pypyjit.set_param('max_unroll_recursion=-1')
except:
    pass

TIME_LIMIT = 1.5
LOCAL = 0
if LOCAL:
    TIME_LIMIT *= 5
MAX_MONTH = 100
INF = 10**18

class Solver:
    def __init__(self):
        self.start_time = time.time()
        self.T, self.H, self.W, self.I0 = map(int,input().split())
        self.h_grid = [list(input()) for i in range(self.H-1)]
        self.w_grid = [list(input()) for i in range(self.H)]
        self.K = int(input())
        self.kinds = [list(map(int,input().split())) for i in range(self.K)]

    def determine_graph(self):
        V = self.make_initial_graph()
        G = self.simulated_annealing(V)
        result = self.make_edge_lists(G)
        return result
    
    RATE = 0.95
    def evaluate(self, G, debug=False):
        use = set()
        d = [[0 for i in range(self.W)] for j in range(self.H)]
        def dfs(s):
            ret = 1
            use.add(s)
            for x in G[s]:
                if x not in use:
                    ret *= dfs(x)
            d[s[0]][s[1]] = ret
            return ret * self.RATE
        dfs((self.I0, 0))

        value = 0
        for i in range(self.H):
            for j in range(self.W):
                value += d[i][j]
        if not debug:
            return value

        # デバッグ用の情報を出力する
        for i in range(self.H):
            s = ""
            for j in range(self.W):
                t = str(int(100 * d[i][j] + 0.5))
                s += t.rjust(4)
            print(s, file=sys.stderr)
        return value
    
    def is_timelimit(self):
        return TIME_LIMIT <  time.time() - self.start_time
    
    def simulated_annealing(self, V, T=100000, rate=0.999):
        best_score = 0
        best_V = None
        def save_best_ans(V, score):
            nonlocal best_score, best_V
            if best_score <= score:
                best_score = score
                best_V = copy.deepcopy(V)

        xs = list(range(self.H))
        ys = list(range(self.W))
        diff2 = [
            [1, 0],
            [-1, 0],
            [0, 1],
            [0, -1],
        ]
        def operate():
            ret = []
            while 1:
                w = random.randint(0, self.W-1)
                h = random.randint(0, self.H-1)

                fr = (w, h)
                if len(V[fr]) == 0:
                    continue
                break
            r = random.randint(0, len(V[fr])-1)
            to = V[fr][r]

            # 辺を消す
            V[fr].remove(to)
            V[to].remove(fr)
            ret.append(fr)
            ret.append(to)

            # 原点にたどり着けない方から適当にくっつける
            use = [[0 for i in range(self.W)] for j in range(self.H)]
            q = deque([])
            q.append(fr)
            use[fr[0]][fr[1]] = 1
            while q:
                pos = q.popleft()
                for to in V[pos]:
                    if use[to[0]][to[1]] == 0:
                        use[to[0]][to[1]] = 1
                        q.append(to)
            
            if use[self.I0][0] == 0:
                target = 1
            else:
                target = 0
            
            random.shuffle(xs)
            random.shuffle(ys)
            random.shuffle(diff2)

            for x in xs:
                for y in ys:
                    if use[x][y] != target:
                        continue
                    for dx, dy in diff2:
                        if self.can_move(x,y,dx,dy):
                            if use[x][y] ^ use[x+dx][y+dy] == 1:
                                fr2 = (x,y)
                                to2 = (x+dx, y+dy)
                                ret.append(fr2)
                                ret.append(to2)
                                V[fr2].append(to2)
                                V[to2].append(fr2)
                                return ret

            assert 0

        def undo_operate(ret):
            fr, to, fr2, to2 = ret
            V[fr].append(to)
            V[to].append(fr)

            V[fr2].remove(to2)
            V[to2].remove(fr2)

        score = self.evaluate(V)
        save_best_ans(V, score)
        iteration = 0
        swapped = 0
        while not self.is_timelimit():
            ret = operate()
            new_score = self.evaluate(V)
            t = (new_score - score) / T
            if t >= 1:
                p = 1
            else:
                p = pow(math.e, t)
            
            if random.random() < p:
                score = new_score
                save_best_ans(V, score)
                swapped += 1
            else:
                undo_operate(ret)
            
            T *= rate
            iteration += 1
        print(f"temperture is {T}", file=sys.stderr)
        print(f"loop count is {iteration}", file=sys.stderr)
        print(f"swapped count is {swapped}", file=sys.stderr)
        print(f"best score is {best_score}", file=sys.stderr)

        return best_V
    
    def simulate_seeding(self, V):
        def make_use_list(V):
            use = list()
            for x in range(self.H):
                for y in range(self.W):
                    if grid[x][y] != -1:
                        continue
                    f = 1
                    m = INF
                    # すべての子Nodeがすでに使っている状態なら使える
                    for to in V[(x,y)]:
                        s,t = to
                        if grid[s][t] != -1:
                            idx = grid[s][t]
                            end = self.kinds[idx][1]
                            m = min(m, end)
                        else:
                            f = 0

                    if f:
                        use.append([x,y,m])
            return use
        
        grid = [[-1 for i in range(self.W)] for j in range(self.H)]

        seeding = [[] for i in range(MAX_MONTH+1)]
        harvest = [[] for i in range(MAX_MONTH+1)]

        for i,[l,r] in enumerate(self.kinds):
            seeding[l].append([i, l, r])
        
        for i in range(len(seeding)):
            seeding[i].sort(key= lambda val : val[2], reverse=True)
        
        ans = []
        score = 0
        for i in range(MAX_MONTH+1):
            for idx,l,r in seeding[i]:
                start, end = self.kinds[idx]
                
                # 置く場所を決める
                use = make_use_list(V)
                if len(use) == 0:
                    continue
                
                values = []
                for x, y, b in use:
                    if end <= b:
                        if b == INF:
                            v = 0.5
                        else:
                            v = abs(b-end)
                        values.append([x, y, v])
                values.sort(key= lambda val : val[-1])
                if len(values) == 0:
                    continue
                x, y, _ = values[0][::]

                # 置く場所決定
                grid[x][y] = idx
                harvest[end].append([idx, x, y])
                ans.append([idx+1, x, y, i])
                score += end - start + 1
            
            for idx, x, y in harvest[i]:
                grid[x][y] = -1
        
        score = int( 10**6 * score / ( self.H * self.W * MAX_MONTH ) )
        return score, ans
    
    def simulate_seeding_reverse(self, V):
        def make_use_list(V):
            use = list()
            for x in range(self.H):
                for y in range(self.W):
                    if grid[x][y] != -1:
                        continue
                    f = 1
                    m = -INF
                    # すべての子Nodeがすでに使っている状態なら使える
                    for to in V[(x,y)]:
                        s,t = to
                        if grid[s][t] != -1:
                            idx = grid[s][t]
                            start = self.kinds[idx][0]
                            m = max(m, start)
                        else:
                            f = 0

                    if f:
                        use.append([x,y,m])
            return use

        grid = [[-1 for i in range(self.W)] for j in range(self.H)]
        seeding = [[] for i in range(MAX_MONTH+1)]
        harvest = [[] for i in range(MAX_MONTH+1)]

        for i,[l,r] in enumerate(self.kinds):
            seeding[r].append([i, l, r])
        
        for i in range(len(seeding)):
            seeding[i].sort(key= lambda val : val[1])
        
        ans = []
        score = 0
        for i in range(MAX_MONTH, -1, -1):
            for idx,l,r in seeding[i]:
                start, end = self.kinds[idx]
                
                # 置く場所を決める
                use = make_use_list(V)
                if len(use) == 0:
                    continue
                
                values = []
                for x, y, b in use:
                    if b <= start:
                        if b == -INF:
                            v = 0.5
                        else:
                            v = abs(b-start)
                        values.append([x, y, v])
                values.sort(key= lambda val : val[-1])
                if len(values) == 0:
                    continue
                x, y, _ = values[0][::]

                # 置く場所決定
                grid[x][y] = idx
                harvest[start].append([idx, x, y])
                ans.append([idx+1, x, y, start])
                score += end - start + 1
            
            for idx, x, y in harvest[i]:
                grid[x][y] = -1
        
        score = int( 10**6 * score / ( self.H * self.W * MAX_MONTH ) )
        return score, ans[::-1]

    def output_answer(self):
        print(len(self.best_answer))
        for x in self.best_answer:
            print(*x)
    
    best_answer = None
    best_answer_score = 0
    def save_best_answer(self, score, ans):
        if self.best_answer_score < score:
            self.best_answer_score = score
            self.best_answer = copy.deepcopy(ans)

    def solve(self):
        V = self.determine_graph()
        self.evaluate(V, debug=True)
        score, ans = self.simulate_seeding(V)
        self.save_best_answer(score, ans)
        print(f"score is {score}", file=sys.stderr)
        score, ans = self.simulate_seeding_reverse(V)
        self.save_best_answer(score, ans)
        print(f"score is {score}", file=sys.stderr)
        self.output_answer()

    def can_move(self, x, y, dx, dy):
        if not (0 <= x+dx < self.H and 0 <= y+dy < self.W):
            return False
        if dx == 1:
            if self.h_grid[x][y] != "0":
                return False
        elif dx == -1:
            if self.h_grid[x-1][y] != "0":
                return False
        elif dy == 1:
            if self.w_grid[x][y] != "0":
                return False
        elif dy == -1:
            if self.w_grid[x][y-1] != "0":
                return False
        return True
    
    def make_edge_lists(self, V):
        edges = defaultdict(list)
        def dfs(fr):
            use.add(fr)
            for to in V[fr]:
                if to not in use:
                    dfs(to)
                    edges[fr].append(to)
        use = set()
        dfs((self.I0,0))
        return edges

    diff = [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
    ]
    def make_initial_graph(self):
        dist = [[INF for i in range(self.W)] for j in range(self.H)]
        x,y = self.I0, 0
        dist[x][y] = 0
        q = deque([])
        q.append([x,y])
        V = defaultdict(list)
        while q:
            x,y = q.popleft()
            for dx, dy in self.diff:
                if self.can_move(x, y, dx, dy):
                    if dist[x][y] + 1 < dist[x+dx][y+dy]:
                        dist[x+dx][y+dy] = dist[x][y] + 1
                        V[(x,y)].append((x+dx, y+dy))
                        V[(x+dx, y+dy)].append((x,y))
                        q.append([x+dx, y+dy])
        return V

solver = Solver()
solver.solve()
