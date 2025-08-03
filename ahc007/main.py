import sys
from collections import deque, defaultdict
import copy
sys.setrecursionlimit(10**9)

######################################################################

DEBUG = 0
if __name__ != "__main__":
    DEBUG = 1
    import DebugLib as dl

def MyInput():
    global DEBUG
    if DEBUG: return dl.DebugInput()
    else: return input()

def MyPrint(*arg, **keys):
    global DEBUG
    if DEBUG: return dl.DebugPrint(*arg, **keys)
    else: return print(*arg, **keys)

######################################################################
#UnionFind
class UnionFind():
    def __init__(self, n):
        self.n = n
        self.parents = [-1] * n
        self.group = n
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
        self.group -= 1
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
        return self.group
    def all_group_members(self):
        return {r: self.members(r) for r in self.roots()}
    def __str__(self):
        return ' '.join('{}: {}'.format(r, self.members(r)) for r in self.roots())

######################################################################

def CalcDist(x1,y1,x2,y2):
    dx = abs(x1-x2)
    dy = abs(y1-y2)
    d2 = dx*dx + dy*dy
    d = int(pow(d2, 0.5))
    return d

def ClosedPathDetection(idx):
    global n, stack, reach
    
    u,v = uv[idx]
    G[u].add((v,idx))
    G[v].add((u,idx))
    fr = u
    reach = [10**18]*n
    reach[fr] = 0
    DFS(fr)
    G[u].remove((v,idx))
    G[v].remove((u,idx))

def DFS(fr):
    for to, idx in G[fr]:
        if reach[to] == 10**18:
            if use[idx]:
                stack.append([-1, -1])
            else:
                d = CalcDist(xy[to][0], xy[to][1], xy[fr][0], xy[fr][1])
                stack.append([idx, d])
            reach[to] = reach[fr] + 1
            DFS(to)
        elif abs(reach[to] - reach[fr]) >= 2:
            global mem
            if len(stack) == 0:
                pass
            else:
                mem = copy.deepcopy(stack)
    if stack: stack.pop()

def Evaluation(k):
    eMax = 1.5
    eMin = 2
    return (eMax-eMin)/1995*k + 1.5


n,m = 400,1995

G = [set([]) for i in range(n)]
stack = []
reach = [0]*n
mem = []

xy = [list(map(int,MyInput().split())) for i in range(n)]
uv = [list(map(int,MyInput().split())) for i in range(m)]

dist = []
for i,[u,v] in enumerate(uv):
    xu,yu = xy[u]
    xv,yv = xy[v]
    d = CalcDist(xu,yu,xv,yv)
    dist.append([i,d,u,v])

dist.sort(key= lambda val : val[1])

uf = UnionFind(n)

ans = [0]*m

for idx, d, u, v in dist:
    if uf.group_count() == 1: break
    if uf.same(u,v): continue
    ans[idx] = 1
    uf.union(u,v)
    G[u].add((v,idx))
    G[v].add((u,idx))

length = 0
use = [0]*m

for i in range(m):
    l = int(MyInput())
    u,v = uv[i]

    if not ans[i]:
        ClosedPathDetection(i) # 閉路検出

    # 辺の処理
    maxDist = 0
    maxIdx = -1
    if not ans[i]:
        for idx, d in mem:
            if idx == -1: continue
            if idx != i and d > maxDist:
                maxDist = d
                maxIdx = idx
    
    if maxDist != 0:
        if maxDist*1.8 >= l:
            # 辺を交換
            u_old, v_old = uv[maxIdx]

            G[u_old].remove((v_old, maxIdx))
            G[v_old].remove((u_old, maxIdx))

            G[u].add((v, i))
            G[v].add((u, i))
            
            ans[maxIdx] = 0
            ans[i] = 1
    
    if ans[i]:
        length += l
    MyPrint(ans[i])
    sys.stdout.flush()
    use[i] = 1

