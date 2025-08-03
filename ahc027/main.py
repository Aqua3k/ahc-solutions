"""
メモ

焼きなましと山登りであまり得点が変わらない
(むしろ山登りの方がいい？)
→小さいケースなら焼きなましの方が得点がいいので、
高速化とパラメータの調整をがんばる

クラスタリングするのか、なるべく長方形を作る方針のままか
→経路の短縮でそこそこ点が伸びるので、クラスタリングの方針のままでよさそう

"""

from typing import List
from collections import defaultdict, deque
import sys
import time
import random
import math
sys.setrecursionlimit(10**7)

USE_PYPY = False
try:
    import pypyjit
    pypyjit.set_param('max_unroll_recursion=-1')
    USE_PYPY = True
except:
    pass

TIME_LIMIT = 1.65
if not USE_PYPY:
    TIME_LIMIT *= 10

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
    def roots(self):
        return [i for i, x in enumerate(self.parents) if x < 0]
    def group_count(self):
        return len(self.roots())
    def all_group_members(self):
        return {r: self.members(r) for r in self.roots()}
    def __str__(self):
        return ' '.join('{}: {}'.format(r, self.members(r)) for r in self.roots())

class SolverTemplate():
    def __init__(self):
        self.time = time.time()
        self.N = int(input())
        self.h = [input() for _ in range(self.N-1)]
        self.v = [input() for _ in range(self.N)]
        self.dirt_per_turn = [list(map(int, input().split())) for _ in range(self.N)]
    
    def is_timelimit(self):
        return (TIME_LIMIT < time.time() - self.time)
    
    def output_answer(self, ans):
        print(ans)
    
    def debug_print(self, *arg, **key):
        print(*arg, **key, file=sys.stderr)
    
    def main(self):
        ans = self.solve()
        self.output_answer(ans)

    def solve(self) -> str:
        """子クラスで定義する"""
        return list()

    def can_move(self, x, y, dx, dy):
        """(x, y)から(dx, dy)方向に移動できるか調べる"""
        if not(0 <= x+dx <self.N):
            return False
        if not(0 <= y+dy <self.N):
            return False
        if dx == 0:
            if self.v[x][min(y, y+dy)] == '0':
                return True
            else:
                return False
        else:
            if self.h[min(x, x+dx)][y] == '0':
                return True
            else:
                return False

    def bfs(self, fr_x, fr_y):
        """(fr_x, fr_y)から幅優先探索して距離のリストと動き方を返す"""
        INF = 10**9
        dist = [[INF for _ in range(self.N)] for _ in range(self.N)]
        dist[fr_x][fr_y] = 0
        move_list = [["" for _ in range(self.N)] for _ in range(self.N)]
        q = deque([])
        q.append([fr_x, fr_y])
        DIJ = [(0, 1, "R"), (1, 0, "D"), (0, -1, "L"), (-1, 0, "U")]
        while q:
            x,y = q.popleft()
            for dx, dy, t in DIJ:
                to_x = x + dx
                to_y = y + dy
                if self.can_move(x, y, dx, dy):
                    if dist[x][y] + 1 < dist[to_x][to_y]:
                        dist[to_x][to_y] = dist[x][y] + 1
                        move_list[to_x][to_y] = move_list[x][y] + t
                        q.append([to_x, to_y])
        return dist, move_list

class Block():
    def __init__(self, vertexes, sum_of_dirt_per_turn):
        self.vertexes = vertexes[::]
        self.size = len(vertexes)
        self.member = set()
        self.sum_of_dirt_per_turn = sum_of_dirt_per_turn
        self.mean_x = vertexes[self.size//2][0]
        self.mean_y = vertexes[self.size//2][1]
        for x,y in self.vertexes:
            self.member.add((x,y))

class KMeans:
    def __init__(self, k, dist_func, max_iters=20):
        self.k = k
        self.max_iters = max_iters
        self.dist_func = dist_func

    def fit(self, data):
        self.data = data
        # データからランダムにクラスタ中心を選ぶ
        self.centroids = random.sample(self.data, self.k)

        for _ in range(self.max_iters):
            # 各データポイントに最も近いクラスタ中心を見つける
            clusters = [[] for _ in range(self.k)]
            for point in self.data:
                distances = [self.dist_func(point, centroid) for centroid in self.centroids]
                closest_cluster = distances.index(min(distances))
                clusters[closest_cluster].append(point)

            # クラスタ中心を再計算する
            for i in range(self.k):
                if clusters[i]:
                    self.centroids[i] = [sum(dim) / len(clusters[i]) for dim in zip(*clusters[i])]

    def predict(self, data):
        # 各データポイントに最も近いクラスタ中心を予測する
        clusters = [[] for _ in range(self.k)]
        for point in data:
            distances = [self.dist_func(point, centroid) for centroid in self.centroids]
            closest_cluster = distances.index(min(distances))
            clusters[closest_cluster].append(point)
        return clusters

class Solver(SolverTemplate):
    def __init__(self):
        super().__init__()
        self.blocks: List[Block] = list()
        self.dists = dict()
        self.moves = dict()
        self.BLOCK_SIZE = self.N // 4
    
    def solve(self):
        t0 = time.time()
        self.separate_block()
        t1 = time.time()
        self.debug_print(f"separate_block() time: {t1-t0}")
        order = self.simulated_annealing()
        t2 = time.time()
        self.debug_print(f"simulated_annealing() time: {t2-t1}")
        all_route = self.make_route(order)
        return all_route

    def simulated_annealing(self):
        T = float(10**9)
        rate = 0.9995

        visit_list = list(range(len(self.blocks)))
        block_count = [1 for i in range(len(self.blocks))]
        best_visit_list = visit_list[::]
        score = self.evaluate_score(best_visit_list)
        best_score = score

        SWAP = 0
        INSERT = 1
        DISCARD = 2
        def ope():
            while 1:
                r = random.randint(0, 3)
                if r <= 1:
                    # swap
                    i,j = 0,0
                    while i == j:
                        i = random.randint(0, len(visit_list)-1)
                        j = random.randint(0, len(visit_list)-1)
                        swap(i,j)
                    return [SWAP,i,j]
                elif r == 2:
                    # insert
                    if 100000 <= len(visit_list):
                        continue
                    v = random.randint(0, len(self.blocks) - 1)
                    idx = random.randint(0, len(visit_list)-1)
                    insert(idx, v)
                    return [INSERT, idx, v]
                else:
                    # discard
                    idx = random.randint(0, len(visit_list)-1)
                    v = visit_list[idx]
                    if block_count[v] == 1:
                        continue
                    discard(idx, v)
                    return [DISCARD, idx, v]
        def undo(ret):
            op = ret[0]
            if op ==  SWAP:
                swap(*ret[1:])
            elif op == INSERT:
                discard(*ret[1:])
            elif op == DISCARD:
                insert(*ret[1:])

        def swap(i,j):
            visit_list[i], visit_list[j] = visit_list[j], visit_list[i]
        def insert(idx, v):
            block_count[v] += 1
            visit_list.insert(idx, v)
        def discard(idx, v):
            block_count[v] -= 1
            visit_list.pop(idx)

        iteration = 0
        swapped = 0
        while not self.is_timelimit():
            result = ope()
            new_score = self.evaluate_score(visit_list)
            #t = (score - new_score) / T
            #if t >= 1:
            #    p = 1
            #else:
            #    p = pow(math.e, t)
            #if random.random() < p:
            if new_score < score: #こっちのif文にすると山登り法になる
                score = new_score
                swapped += 1
                if new_score < best_score:
                    best_score = new_score
                    best_visit_list = visit_list[::]
            else:
                undo(result)
            T *= rate
            iteration += 1
        
        self.debug_print(f"iteration = {iteration}, T = {T}, swapped = {swapped}, best_score = {best_score}")
        #self.debug_print(best_visit_list)
        return best_visit_list

    def evaluate_score(self, visit_list: List[int]):
        blocks = [list() for i in range(len(self.blocks))]
        turn = 0
        now_x, now_y = 0, 0
        for x in visit_list:
            to_x, to_y = self.blocks[x].mean_x, self.blocks[x].mean_y
            turn += self.dists[(now_x, now_y)][to_x][to_y]
            now_x, now_y = to_x, to_y
            turn += self.blocks[x].size
            blocks[x].append(turn)
        turn += self.dists[(now_x, now_y)][0][0]

        score = 0
        for i in range(len(self.blocks)):
            for j in range(len(blocks[i]) - 1):
                interval = blocks[i][j+1] - blocks[i][j]
                score += interval ** 2 * self.blocks[i].sum_of_dirt_per_turn
            interval = turn - (blocks[i][-1] - blocks[i][0])
            score += interval ** 2 * self.blocks[i].sum_of_dirt_per_turn
        return score/turn/2

    def make_route(self, visit_list: List[int]):
        all_route = list()
        now_x, now_y = 0, 0
        for i in visit_list:
            d_min = 10**9
            to = None
            best_route = None
            for x,y in self.blocks[i].vertexes:
                d = self.dists[(now_x, now_y)][x][y]
                route = self.get_path(self.blocks[i], x, y)
                if d + len(route) < d_min:
                    d_min = d + len(route)
                    to = [x, y]
                    best_route = route[::]
            
            all_route.append(self.moves[(now_x, now_y)][to[0]][to[1]])
            all_route.append(best_route)
            now_x = to[0] + best_route.count("D") - best_route.count("U")
            now_y = to[1] + best_route.count("R") - best_route.count("L")

        # 最後に(0,0)に戻る
        route = self.moves[(now_x, now_y)][0][0]
        all_route.append(route)
        return "".join(all_route)
    
    def separate_block(self):
        def convert(x, y):
            return x*self.N + y

        # 全頂点間の最短の動き方を覚えておく
        for i in range(self.N):
            for j in range(self.N):
                dist, move = self.bfs(i,j)
                self.dists[(i,j)] = dist
                self.moves[(i,j)] = move

        uf = UnionFind(self.N**2)
        clusters = self.clustering_dirty_grid()
        grid = [[0 for _ in range(self.N)] for _ in range(self.N)]
        used = set()
        for i, cluster in enumerate(clusters):
            if len(clusters) == 0:
                continue
            for x, y in cluster:
                used.add((x,y))
                grid[x][y] = i+1
        
        d = [(0,1), (0,-1), (1, 0), (-1, 0)]
        
        for _ in range(5):
            count = 0
            for i in range(self.N):
                for j in range(self.N):
                    if (i,j) in used:
                        continue
                    c = defaultdict(int)
                    for dx, dy in d:
                        if not self.can_move(i,j,dx,dy):
                            continue
                        if (i+dx, j+dy) not in used:
                            continue
                        c[grid[i+dx][j+dy]] += 1
                    for k,v in c.items():
                        if 3 <= v:
                            grid[i][j] = k
                            used.add((i,j))
                            count += 1
                            break
            if count == 0:
                break
        for i in range(self.N):
            for j in range(self.N):
                if (i,j) not in used:
                    continue
                c = 0
                for dx, dy in d:
                    if not self.can_move(i,j,dx,dy):
                        c += 1
                        continue
                    if (i+dx, j+dy) not in used:
                        c += 1
                if c == 4:
                    grid[i][j] = 0
                    used.discard((i,j))

        for i in range(self.N):
            for j in range(self.N):
                if grid[i][j] == 0:
                    continue
                if self.can_move(i,j,0,1):
                    if grid[i][j] == grid[i][j+1]:
                        uf.union(convert(i,j), convert(i,j+1))
                if self.can_move(i,j,1,0):
                    if grid[i][j] == grid[i+1][j]:
                        uf.union(convert(i,j), convert(i+1,j))

        for x_ in range(self.N // self.BLOCK_SIZE + 1):
            x_base = x_ * self.BLOCK_SIZE
            for y_ in range(self.N // self.BLOCK_SIZE + 1):
                y_base = y_ * self.BLOCK_SIZE

                for i in range(self.BLOCK_SIZE):
                    x = x_base + i
                    if self.N <= x:
                        continue
                    for j in range(self.BLOCK_SIZE-1):
                        y = y_base + j
                        if self.N <= y:
                            continue
                        if (x,y) in used or (x,y+1) in used:
                            continue
                        # 壁がなければ右と繋げる
                        if y+1 < self.N:
                            if self.v[x][y] == "0":
                                uf.union(convert(x, y), convert(x, y+1))
                for i in range(self.BLOCK_SIZE-1):
                    x = x_base + i
                    if self.N <= x:
                        continue
                    for j in range(self.BLOCK_SIZE):
                        y = y_base + j
                        if self.N <= y:
                            continue
                        if (x,y) in used or (x+1,y) in used:
                            continue
                        # 壁がなければ下と繋げる
                        if x+1 < self.N:
                            if self.h[x][y] == "0":
                                uf.union(convert(x, y), convert(x+1, y))

        blocks_ = defaultdict(list)
        grid = [[0 for _ in range(self.N)] for _ in range(self.N)]
        for x in range(self.N):
            for y in range(self.N):
                p = convert(x,y)
                r = uf.find(p)
                blocks_[r].append([x,y])
        
        self.blocks = list()
        for _, b in blocks_.items():
            index = len(self.blocks)
            sum_of_dirt_per_turn = 0
            for x,y in b:
                grid[x][y] = index
                sum_of_dirt_per_turn += self.dirt_per_turn[x][y]
            block = Block(b[::], sum_of_dirt_per_turn)

            min_route = 10**9
            fr = None
            ro = None
            for i in range(block.size):
                route = self.get_path(block, *b[i])
                if len(route) < min_route:
                    min_route = len(route)
                    fr = b[i][::]
                    ro = route

            dx = ro.count("D") - ro.count("U")
            dy = ro.count("R") - ro.count("L")
            x,y = fr
            self.blocks.append(block)
        
        for i in range(self.N):
            out = ""
            for j,x in enumerate(grid[i]):
                if (i,j) in used:
                    x *= -1
                out += str(x).rjust(4)
            self.debug_print(out)
    
    def clustering_dirty_grid(self):
        """上位数割の汚れやすい場所をいい感じにクラスタリングする"""

        PERCANTAGE = 1/7
        all_dirt = list()
        for i in range(self.N):
            for j in range(self.N):
                all_dirt.append([i, j, self.dirt_per_turn[i][j]])
        all_dirt.sort(key= lambda val : val[-1], reverse=True)
        data = list()
        for i in range(int(len(all_dirt) * PERCANTAGE)):
            i,j,_ = all_dirt[i]
            data.append([i,j])
        return self.clustering(data)
    
    def clustering(self, data):
        def get_dist(p1, p2):
            p1 = (int(p1[0]+0.495), int(p1[1]+0.495))
            p2 = (int(p2[0]+0.495), int(p2[1]+0.495))
            return self.dists[p1][p2[0]][p2[1]]
        for i in range(len(data)//(self.BLOCK_SIZE**2), len(data)//(self.BLOCK_SIZE**2) + 1000):
            kmeans = KMeans(i, get_dist)
            kmeans.fit(data)
            clusters = kmeans.predict(data)
            max_size = 0
            for c in clusters:
                max_size = max(max_size, len(c))
            if 2*self.BLOCK_SIZE ** 2 < max_size:
                continue
            break
        return clusters

    def get_path(self, block: Block, fr_x, fr_y):
        """「なるべく深くまで再帰する、できなくなったら一番近い訪れていない頂点に移動する」を繰り返す"""
        visited = set()
        DIJ = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        DIR = "RLDU"
        def get_longest_path(fr_x, fr_y):
            result = list()
            is_end = False
            def dfs(i, j):
                nonlocal result, is_end
                visited.add((i,j))
                call = False
                for dir in range(4):
                    if is_end:
                        break
                    di, dj = DIJ[dir]
                    i2 = i + di
                    j2 = j + dj
                    if (i2, j2) not in block.member:
                        continue
                    if (i2, j2) not in visited:
                        if self.can_move(i, j, di, dj):
                            call = True
                            route.append(DIR[dir])
                            dfs(i2, j2)
                            route.pop()
                if not call:
                    if not is_end:
                        result = route[::]
                    is_end = True
                    
                if not is_end:
                    visited.discard((i,j))
            
            dfs(fr_x, fr_y)
            return result

        route = list()
        x, y = fr_x, fr_y
        all_move = list()
        while len(visited) != block.size:
            move = get_longest_path(x,y)
            all_move.append("".join(move))
            x += move.count("D") - move.count("U")
            y += move.count("R") - move.count("L")
            if len(visited) == block.size:
                break
            # まだ訪れておらず、一番近い場所に移動する
            d = 10**9
            v = None
            for xx, yy in block.vertexes:
                if (xx, yy) not in visited:
                    dd = abs(xx-x) + abs(yy-y)
                    if dd < d:
                        d = dd
                        v = (xx, yy)
            xx,yy = v
            move = self.moves[(x,y)][xx][yy]
            all_move.append(move)
            x,y = xx, yy

        return "".join(all_move)

solver = Solver()
solver.main()
