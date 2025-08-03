"""
* 解法の説明
    Aの作り方
        t0, t1, t2, ...と順番に最短距離を計算してA'に追加する
        使っていない頂点は最後に追加する
        LAを超えないところまで続けてA'をAにする

"""

from collections import deque, defaultdict
import sys
import random
import time
from functools import wraps

TIMELIMIT = 1.5
DEBUG = False
try:
    import pypyjit
except:
    DEBUG = True
    TIMELIMIT *= 10

def debug_print(*args, **keys):
    if DEBUG:
        print(*args, **keys, file=sys.stderr)

def timer_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        debug_print(f"function '{func.__name__}': {execution_time:.4f} sec")
        return result
    return wrapper

class UnionFind():
    def __init__(self, n):
        self.n = n
        self.parents = [-1] * n
    def find(self, x):
        if self.parents[x] < 0:
            return x
        else:
            self.parents[x] = self.find(self.parents[x])
            return self.parents[x]
    def union(self, x, y):
        x = self.find(x)
        y = self.find(y)
        if x == y:
            return
        if self.parents[x] > self.parents[y]:
            x, y = y, x
        self.parents[x] += self.parents[y]
        self.parents[y] = x
    def size(self, x):
        return -self.parents[self.find(x)]
    def same(self, x, y):
        return self.find(x) == self.find(y)
    def members(self, x):
        root = self.find(x)
        return [i for i in range(self.n) if self.find(i) == root]
    def __str__(self):
        return ' '.join('{}: {}'.format(r, self.members(r)) for r in self.roots())

class Graph:
    def __init__(self, n: int, edges: list[tuple[int, int]]):
        self.n = n
        self.graph = self._construct_graph(n, edges)
        
        self._dists: list[list[int]] = []
        self._routes: list[list[list[int]]] = []
        for i in range(self.n):
            dists, routes = self._bfs(i)
            self._dists.append(dists)
            self._routes.append(routes)
    
    def _construct_graph(self, n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
        graph = [[] for _ in range(n)]
        for u, v in edges:
            graph[u].append(v)
            graph[v].append(u)
        return graph
    
    INF = 10**9
    def _bfs(self, s: int) -> tuple[list[list[int]], list[list[list[int]]]]:
        q = deque()
        dists = [self.INF for i in range(self.n)]
        routes = [[] for i in range(self.n)]
        
        q.append([s, [s]])
        dists[s] = 0
        while q:
            x, route = q.popleft()
            for y in self.graph[x]:
                if dists[y] == self.INF:
                    r: list[int] = route[::]
                    r.append(y)
                    dists[y] = dists[x] + 1
                    routes[y] = r[::]
                    q.append([y, r[::]])
        return dists, routes
    
    def get_dist(self, s: int, g: int) -> int:
        return self._dists[s][g]
    
    def get_route(self, s: int, g: int) -> list[int]:
        return self._routes[s][g]
    
class SolverTemplate:
    def __init__(
            self,
            N: int,
            M: int,
            T: int,
            LA: int,
            LB: int,
            g: list[tuple[int, int]],
            t: list[int],
        ):
        self.N = N
        self.M = M
        self.T = T
        self.LA = LA
        self.LB = LB
        self.g = g
        self.t = t
        
        self.graph = Graph(N, g)
        
        self.traffic_light_change_count = 0
        self.turn = 0
    
    def query_set_array(self, a: list[int]):
        assert len(a) == self.LA, f"length a is {len(a)}"
        print(*a)
    
    def query_change_traffic_light(self, l: int, pa: int, pb: int):
        self.traffic_light_change_count += 1
        self.turn += 1
        if DEBUG:
            print(f"# turn {self.turn}")
        print(f"s {l} {pa} {pb}")
    
    def query_move(self, p: int):
        self.turn += 1
        if DEBUG:
            print(f"# turn {self.turn}")
        print(f"m {p}")
    
    def get_dist(self, s: int, g: int) -> int:
        return self.graph.get_dist(s, g)
    
    def get_route(self, s: int, g: int ) -> list[int]:
        return self.graph.get_route(s, g)
    
    def solve(self):
        a = [0 for i in range(self.LA)]
        for i in range(self.N):
            a[i] = i
        self.query_set_array(a)
        
        now_pos = 0
        for next_pos in self.t:
            routes = self.get_route(now_pos, next_pos)
            for pos in routes[1:]:
                self.query_change_traffic_light(1, pos, 0)
                self.query_move(pos)
            
            now_pos = next_pos

class AdvancedGraph:
    def __init__(self, n: int, LB: int, a: list[int], g: Graph, revert: bool=False):
        self.n = n
        self.a = a
        self.LB = LB
        self.graph = g
        self.revert = revert
        self.traffic_graph = self.construct_graph()
        
    def construct_graph(self):
        def b(fr: int, status: int):
            q = deque()
            v = set()
            q.append([fr, [fr]])
            v.add(fr)
            d = {}
            while q:
                x, r = q.popleft()
                d[x] = r[:]
                for y in self.graph.graph[x]:
                    if y not in v and y in self.a[status:status+self.LB]:
                        v.add(y)
                        q.append([y, r[:] + [y]])
            return d

        graph = [set() for i in range(self.n)]
        self.status = dict()
        self.status_route = {}
        for i in range(len(self.a) - self.LB + 1):
            # ボトルネックにはならないと思うので適当に実装する
            # TODO 余力があれば高速化
            for j in range(self.LB):
                graph[self.a[i+j]].add(self.a[i+j])
                if self.revert:
                    d = b(self.a[i+j], i)
                    self.status_route[(i, self.a[i+j])] = d
                    self.status[(self.a[i+j], self.a[i+j])] = i
            uf = UnionFind(self.n)
            for j in range(self.LB - 1):
                for k in range(j+1, self.LB):
                    if self.graph.get_dist(self.a[i+j], self.a[i+k]) == 1:
                        uf.union(self.a[i+j], self.a[i+k])
            for j in range(self.LB - 1):
                for k in range(j+1, self.LB):
                    if uf.same(self.a[i+j], self.a[i+k]):
                        graph[self.a[i+j]].add(self.a[i+k])
                        graph[self.a[i+k]].add(self.a[i+j])
                        self.status[(self.a[i+j], self.a[i+k])] = i
                        self.status[(self.a[i+k], self.a[i+j])] = i
        return graph
    
    def get_route(self, fr: int, to: int, status: int=-1) -> list[int]:
        dist = self.bfs(fr, status)
        route = self.revert_route(dist, fr, to, status)
        return route
    
    def get_status_route(self, status: int, fr: int, to: int) -> list[int]|None:
        if (status, fr) not in self.status_route:
            return None
        if to not in self.status_route[(status, fr)]:
            return None
        return self.status_route[(status, fr)][to]

    def revert_route(self, dist: list[int], fr: int, to: int, status0: int=-1):
        routes = []
        visited = [0 for i in range(self.n)]
        now = to
        routes.append([now, -1])
        visited[now] = 1
        status = -1
        while now != fr:
            d = self.get_status_route(status0, now, fr)
            if d is not None:
                for p in d:
                    routes.append([p, -1])
                routes.append([status0, 0])
                break
            status = -1
            for y in self.traffic_graph[now]:
                for x in self.graph.graph[y]:
                    if dist[x] == dist[now] - 1:
                        status = self.status[(now, y)]
                        r = self.get_status_route(status, now, y)
                        now = x
                        for p in r:
                            routes.append([p, -1])
                        routes.append([x, -1])
                        routes.append([status, 0])
                        break
                if status != -1:
                    break
            
            assert status != -1, f"{routes}"
        routes = routes[::-1]
        assert routes[-1][0] == to
        return routes

    INF = 10**9
    def bfs(self, fr: int, status) -> list[int]:
        dist = [self.INF for i in range(self.n)]
        q = deque([])

        dist[fr] = 0
        q.append(fr)
        if status != -1:
            if (status, fr) in self.status_route:
                d = self.status_route[(status, fr)]
                for k, _ in d.items():
                    dist[k] = 0
                    q.append(k)

        while q:
            x = q.popleft()
            for y in self.graph.graph[x]:
                for z in self.traffic_graph[y]:
                    if dist[z] == self.INF:
                        dist[z] = dist[x] + 1
                        q.append(z)
        return dist

class Solver(SolverTemplate):
    def __init__(
            self,
            N: int,
            M: int,
            T: int,
            LA: int,
            LB: int,
            g: list[tuple[int, int]],
            t: list[int],
            pos: list[list[int]],
        ):
        self.start_time = time.time()
        self.pos = pos
        super().__init__(N,M,T,LA,LB,g,t)
    
    def print_score(self):
        debug_print(f"SCORE={self.traffic_light_change_count}")
    
    def get_union_find(self, a: list[int]) -> UnionFind:
        uf = UnionFind(self.N)
        s = set(a)
        for x in a:
            for y in self.graph.graph[x]:
                if y in s:
                    uf.union(x, y)
        return uf
    
    @timer_decorator
    def make_traffic_array(self) -> list[int]:
        def evaluate(a):
            g = AdvancedGraph(self.N, self.LB, a, self.graph)
            s = 0
            for i,x in enumerate(area_daihyou):
                if x is None:
                    continue
                d = g.bfs(x, -1)
                for t in area[i]:
                    for to in targets_vertexes[t]:
                        s += d[to]
            return s
        
        area = [[] for i in range(4)]
        area_center = [
            [750, 750],
            [250, 750],
            [750, 250],
            [250, 250],
        ]
        area_daihyou = [None for i in range(4)]

        targets = [0] + self.t
        targets_vertexes = [[] for i in range(self.N)]
        index_to_area_convert_table = [0] * len(targets)


        for i, idx in enumerate(targets):
            if i != 0:
                targets_vertexes[idx].append(targets[i-1])
            if i != len(targets)-1:
                targets_vertexes[idx].append(targets[i+1])

        X_MAX = 1000
        Y_MAX = 1000 
        for idx in targets:
            x, y = self.pos[idx]
            f = 0
            if x <= X_MAX//2:
                f |= 1
            if y <= Y_MAX//2:
                f |= 2
            area[f].append(idx)
            index_to_area_convert_table[idx] = f

        # エリアごとに代表の頂点を決める
        for i in range(4):
            m = 10**9
            idx = None
            tx, ty = area_center[i]
            for p in area[i]:
                x,y = self.pos[p]
                d = (tx-x)**2 + (ty-y)**2
                if d < m:
                    m = d
                    idx = p
            area_daihyou[i] = idx

        lt = len(targets)
        def operate():
            ret = [[], []]
            while 1:
                v = random.randint(0, lt-2)
                if v not in edges:
                    add_edge(v)
                    ret[0].append(v)
                    break
            while self.LA < get_length():
                p = random.randint(0, len(edges) - 1)
                v = edges[p]
                if v in ret[0]:
                    continue
                pop_edge(v)
                ret[1].append(v)

            return ret

        def undo(p):
            for v in p[0]:
                pop_edge(v)
            for v in p[1]:
                add_edge(v)

        def is_timelimit():
            return TIMELIMIT <= time.time() - self.start_time

        # aに含まなくてよい頂点を調べる
        a = [0 for i in range(self.LA)]
        for i in range(self.N):
            a[i] = i
        
        targets = [0] + self.t[:]
        targets_set = set(targets)
        need_to_include = set()
        for i in range(self.N):
            if i in targets_set:
                need_to_include.add(i)
                continue
            a[i] = 0
            uf = self.get_union_find(a)
            f = 1
            for j in range(len(targets) - 1):
                if not uf.same(targets[j], targets[j+1]):
                    f = 0
                    break
            if f == 0:
                a[i] = i
                need_to_include.add(i)
        
        sum_of_length = 0
        edges = []
        all_routes = []
        included = set()
        for i in range(len(targets) - 1):
            r = self.get_route(targets[i], targets[i+1])
            all_routes.append(r)
        
        node_counter = defaultdict(int)
        def add_edge(idx):
            nonlocal sum_of_length
            edges.append(idx)
            sum_of_length += len(all_routes[idx]) - 1
            for r in all_routes[idx][1:]:
                if node_counter[r] == 0 and r in need_to_include:
                    need_to_include.discard(r)
                    included.add(r)
                node_counter[r] += 1
        
        def pop_edge(idx):
            nonlocal sum_of_length
            edges.remove(idx)
            sum_of_length -= len(all_routes[idx]) - 1
            for r in all_routes[idx][1:]:
                node_counter[r] -= 1
                if node_counter[r] == 0 and r in included:
                    need_to_include.add(r)
                    included.discard(r)

        def get_length():
            r = sum_of_length + len(need_to_include)
            return r
        
        def make_traffic_array():
            a = []
            for i in edges:
                r = all_routes[i]
                a.extend(r[1:])
            t = list(need_to_include)
            a.extend(t)
            assert len(a) <= self.LA
            if len(a) <= self.LA:
                a += [0]*(self.LA - len(a))
            return a

        def make_traffic_array_default():
            i = 0
            while get_length() <= self.LA:
                add_edge(i)
                if self.LA < get_length():
                    pop_edge(i)
                    break
                i += 1
                if lt - 1 <= i:
                    break
            return make_traffic_array()

        def debug():
            for x in a:
                print(f"# visualize: node: {x}")

        a = make_traffic_array_default()
        if 850 < self.LA:
            return a # Mが大きい場合は悪くなったのでreturnする
        score = evaluate(a)
        iterate = 0
        improve = 0
        debug_print(f"score: {score}")
        while not is_timelimit():
            iterate += 1
            r = operate()
            a = make_traffic_array()
            s = evaluate(a)
            if s < score:
                score = s
                improve += 1
            else:
                a = make_traffic_array()
                undo(r)
        debug_print(f"iteration: {iterate}")
        debug_print(f"score: {score}")
        debug_print(f"improve: {improve}")
        
        return a
            
    @timer_decorator
    def answer_route(self, a: list[int]):
        g = AdvancedGraph(self.N, self.LB, a, self.graph, True)
        now = 0
        status = -1
        for x in self.t:
            route = g.get_route(now, x, status)
            for pos, s in route:
                if s == 0:
                    if status != pos:
                        self.query_change_traffic_light(self.LB, pos, 0)
                        status = pos
                else:
                    if now != pos:
                        self.query_move(pos)
                        now = pos
            assert now == x

    def solve(self):
        a = self.make_traffic_array()
        self.query_set_array(a)
        self.answer_route(a)
        self.print_score()

N, M, T, L_A, L_B = map(int, input().split())
g = [list(map(int,input().split())) for i in range(M)]
t = list(map(int, input().split()))
pos = [list(map(int,input().split())) for i in range(T)]

solver = Solver(N,M,T,L_A,L_B,g,t,pos)
solver.solve()
