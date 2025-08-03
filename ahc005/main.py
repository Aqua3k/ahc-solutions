from heapq import heappush, heappop, heapify
import time
import random
import copy

#######################################################################

inputPath  = "C:\\work\\AHC\\ahc005\\in\\0000.txt"
outputPath = "C:\\work\\AHC\\ahc005\\out\\out.txt"

INF = 10**18
TimeLimit = 2.8

####################################################################### 

def trace(s, t, ancestors, n):
    route = [t]
    c = t
    while True:
        a = ancestors[c]
        assert a is not None, 'Failed to trace'
        route.append(a)
        if a == s:
            break
        c = ancestors[c]
    route.reverse()
    return route

def dijkstra(s, t, links, n):
    heap = [(*l, s) for l in links[s]]
    heapify(heap)
    visited = set()
    ancestors = [None] * n
    while heap:
        cost, node, ancestor = heappop(heap)
        if node in visited:
            continue
        visited.add(node)
        ancestors[node] = ancestor
        if node == t:
            return cost, trace(s, t, ancestors, n)
        for cost2, node2 in links[node]:
            if node2 not in visited:
                heappush(heap, (cost + cost2, node2, node))
    return float('inf'), None

#######################################################################

class Game:
    global INF
    def __init__(self,n,r,c,z,t0):
        Game.nVal = n
        Game.startPos = [r,c]
        Game.grid = z
        Game.clossPos = []
        Game.clossPosInv = {}
        Game.clossPosSet = set([])
        Game.moveDict = {}
        Game.answer = []
        Game.startTime = t0
        Game.LootList = [[False for j in range(n)] for i in range(n)]
    def GetclossNum(self): return len(Game.clossPos)
    def InitDist(self):
        k = len(Game.clossPos)
        Game.dist = [[0 for i in range(k)] for j in range(k)]
        Game.Edge = [[] for i in range(k)]
        
    def MakeGraph(self, distEdge):
        k = len(Game.clossPos)
        for i in range(k):
            for j in range(k):
                if distEdge[i][j] != INF:
                     Game.Edge[i].append((distEdge[i][j], j))

    def OutputAnswer(self):
        print("".join(Game.answer))
    def SetDistanve(self, dist):
        Game.dist = copy.deepcopy( dist )
    def SetVisitedList(self, lis):
        Game.visitedList = copy.deepcopy( lis )
    def IsTimeLimit(self):
        global TimeLimit
        return time.time() - game.startTime >= TimeLimit
    def AddLookList(self, nowPoint):
        nowX, nowY = Game.clossPos[nowPoint]
        Game.LootList[nowX][nowY] = 1
        l = [[1,0],[-1,0],[0,1],[0,-1]]
        for dx, dy in l:
            nowX, nowY = Game.clossPos[nowPoint]
            while 0 <= nowX + dx < game.nVal and 0 <= nowY + dy < game.nVal and \
                Game.grid[nowX + dx][nowY + dy] != "#":
                nowX += dx
                nowY += dy
                Game.LootList[nowX][nowY] = True
    def IsVisited(self, nextPos):
        posX, posY = game.clossPos[nextPos]
        l = [[1,0],[-1,0],[0,1],[0,-1]]
        for dx, dy in l:
            if 0 <= posX + dx < game.nVal and 0 <= posY + dy < game.nVal:
                if Game.grid[posX + dx][posY + dy] != "#":
                    if not Game.LootList[posX + dx][posY + dy]:
                        return False
        return True

#######################################################################

def Input():
    n,x,y = map(int,input().split())
    z = [list(input()) for i in range(n)]
    return n,x,y,z

def SearchCloss():
    n = game.nVal
    num = 0
    l = [[1,0],[-1,0],[0,1],[0,-1]]
    for i in range(n):
        for j in range(n):
            if game.grid[i][j] == "#": continue
            a,b = 0,0
            for dx,dy in l:
                if 0 <= i+dx < n and 0 <= j+dy < n and game.grid[i+dx][j+dy] != "#":
                    if dx == 0: a |= 1
                    else: b |= 1
            if a&b:
                game.clossPos.append([i,j])
                game.clossPosInv[(i,j)] = num
                game.clossPosSet.add((i,j))
                num += 1
    sX,sY = game.startPos
    if (sX, sY) not in game.clossPosSet:
        game.clossPos.append([sX,sY])
        game.clossPosInv[(sX,sY)] = num
        game.clossPosSet.add((sX,sY))

def AddRouteAnswer(route):
    lis = route[::-1]
    now = lis.pop()
    while len(lis):
        nextPos = lis.pop()
        if now == nextPos: continue
        x,y = game.moveDict[(now, nextPos)]
        if x > 0:   game.answer += ["D"]*x
        elif x < 0: game.answer += ["U"]*(-x)
        elif y > 0: game.answer += ["R"]*y
        else:       game.answer += ["L"]*(-y)
        now = nextPos

def RestoreMove(visitedLis):
    lis = visitedLis[::-1]
    now = lis.pop()
    m = game.GetclossNum()
    while len(lis):
        nextPos = lis.pop()
        if len(lis) == 0: pass
        elif game.IsVisited(nextPos): continue
        
        game.AddLookList(nextPos)
        _, route = dijkstra(now, nextPos, game.Edge, m)
        AddRouteAnswer(route)
        now = nextPos

def FloydWarshall(d):
    m = game.GetclossNum()
    for k in range(m):
        for i in range(m):
            for j in range(m):
                if d[i][j] > d[i][k] + d[k][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d

def CalcDistEdge():
    n = game.nVal
    m = game.GetclossNum()
    l = [[1,0],[-1,0],[0,1],[0,-1]]

    distEdge = [[INF for i in range(m)] for j in range(m)]
    for i in range(m): distEdge[i][i] = 0

    for i in range(m):
        for dx,dy in l:
            d = 0
            c = -1
            nX,nY = game.clossPos[i]
            while 0 <= nX < n and 0 <= nY < n and game.grid[nX][nY] != "#":
                d += int(game.grid[nX][nY])
                if (nX,nY) in game.clossPosSet: c += 1
                if c:
                    distEdge[i][game.clossPosInv[(nX,nY)]] = d
                    frX,frY = game.clossPos[i]
                    game.moveDict[(i, game.clossPosInv[(nX,nY)])] = (nX-frX, nY-frY)
                    break
                nX += dx
                nY += dy
    
    return distEdge

def CalcDist():
    game.InitDist()
    distEdge = CalcDistEdge()
    game.MakeGraph(distEdge)
    dist = FloydWarshall(distEdge)
    return dist
    
def MoveGreedy(dist):
    m = game.GetclossNum()
    st = game.clossPosInv[tuple(game.startPos)]
    now = st
    visitedSet = set([now])
    visitedLis = [now]

    while len(visitedSet) != m:
        minVal = INF
        minX = 0
        for i,d in enumerate(dist[now]):
            if i in visitedSet: continue
            if d < minVal:
                minVal = d
                minX = i

        visitedSet.add(minX)
        visitedLis.append(minX)
        now = minX
    
    visitedLis.append(st)
    return visitedLis

def SwapLis(x,y):
    Game.visitedList[x], Game.visitedList[y] =\
             Game.visitedList[y], Game.visitedList[x]

def TwoOpt(r1, r2):
    if r1 == r2 : return
    if r2 < r1: r1, r2 = r2, r1

    distPre = game.dist[Game.visitedList[r1]][Game.visitedList[r1+1]] +\
         game.dist[Game.visitedList[r2]][Game.visitedList[r2+1]]
    distAft = game.dist[Game.visitedList[r1]][Game.visitedList[r2]] +\
         game.dist[Game.visitedList[r1+1]][Game.visitedList[r2+1]]
    if distAft < distPre:
        x, y = r1 + 1, r2
        while x < y:
            SwapLis(x, y)
            x += 1
            y -= 1
        return True
    else:
        return False

def ImprovementAnswer():
    flg = 1
    m = game.GetclossNum()
    while flg:
        flg = 0
        for i in range(1, m-2):
            for j in range(i+1, m-1):
                flg |= TwoOpt(i, j)
        if game.IsTimeLimit(): False
    return True

def OutputAnswer():
    game.OutputAnswer()

#######################################################################
n,r,c,z = Input()
game = Game(n,r,c,z,time.time())
SearchCloss()
dist = CalcDist()
visitedLis = MoveGreedy(dist)
game.SetDistanve(dist)
game.SetVisitedList(visitedLis)
while not game.IsTimeLimit():
    flg = ImprovementAnswer()
    if flg: break
RestoreMove(game.visitedList)

OutputAnswer()
