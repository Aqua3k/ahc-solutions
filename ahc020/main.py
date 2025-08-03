from copy import deepcopy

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


class Graph:
    def __init__(self, n, edges):
        self.n = n
        self.m = len(edges)
        self.edges = deepcopy(edges)

    def add_vertex():
        pass

    def erase_vertex():
        pass

    def add_power():
        pass

    def is_connected():
        pass

    def kruskal_algorithm(self):
        uf = UnionFind(self.n+1)
        e = deepcopy(self.edges)
        edges = [[i] + e[i] for i in range(self.m)]
        edges.sort(key= lambda val : val[-1])

        use = [0]*self.m
        for i,u,v,w in edges:
            if not uf.same(u,v):
                uf.union(u,v)
                use[i] = 1
        return use


class Solver:
    def __init__(self):
        self.recieve_input()
        self.graph = Graph(self.n, self.edges)

    def recieve_input(self):
        self.n, self.m, self.k = map(int,input().split())
        self.vertexs = [list(map(int,input().split())) for i in range(self.n)]
        self.edges = [list(map(int,input().split())) for i in range(self.m)]
        self.position = [list(map(int,input().split())) for i in range(self.k)]

    def test(self):
        print(*([1000]*self.n))
        print(*([1]*self.m))
    
    def determine_nearest_vertex(self):

        power = [0 for i in range(self.n)]
        for i,[x,y] in enumerate(self.position):
            min_dist = 10**18
            min_index = None
            for j,[xx,yy] in enumerate(self.vertexs):
                d = (x-xx) ** 2 + (y-yy) ** 2
                if d < min_dist:
                    min_dist = d
                    min_index = j
            power[min_index] = max(power[min_index], int(pow(min_dist, 0.5)) + 1)
        
        return power

    def determine_edge_use(self):
        return self.graph.kruskal_algorithm()

solver = Solver()

power = solver.determine_nearest_vertex()
use = solver.determine_edge_use()
print(*power)
print(*use)

# それぞれの家から一番近い放送局を探す





# 1. 円の大きさを決める


# 2. 使う辺を決める

