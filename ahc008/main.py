from collections import deque
import copy

TURN_MAX = 300
SIZE = 30

MOVE = 0 # 移動のみを行う

#Define Pet Type
COW = 1
PIG = 2
RABBIT = 3
DOG = 4
CAT = 5

#Define Status
NOTHING           = 0 #何もしてない
MOVING            = 1 #動いている最中
SETTING           = 2 #柵を置いている最中
SETTING_EXCEPTION = 3 #柵を置いている最中(例外状態)

CANNOT_ALLOC = -1

moveStr = deque([])

fenceLength = 14
setFenceMove = "{move}{direct}"
def GetMoveStr(m, d):
    return setFenceMove.format(move=m, direct=d)

for i in range(3,29,3):
    if i == 3:
        moveStr.append( [i, 0, GetMoveStr("R", "l")*fenceLength] )
    else:
        moveStr.append( [i-1, 0, GetMoveStr("d", "R")*fenceLength] )

for i in range(27, 2, -3):
    moveStr.append( [i+1, SIZE-1, GetMoveStr("u", "L")*(fenceLength-1)] )

moveDictLarge = {"R": (0,1), "L": (0, -1), "D": (1, 0), "U": (-1, 0)}
moveDictSmall = {"r": (0,1), "l": (0, -1), "d": (1, 0), "u": (-1, 0)}

fence2 = [[0 for i in range(SIZE)] for j in range(SIZE)]
for x,y,s in moveStr:
    for t in s:
        if t in moveDictLarge:
            dx, dy = moveDictLarge[t]
            x += dx
            y += dy
        else:
            dx, dy = moveDictSmall[t]
            if 0 <= x+dx < SIZE and 0 <= y+dy < SIZE:
                fence2[x+dx][y+dy] = 1

class Game:
    def __init__(self, n, nz, m, mz):
        self.petNum = n
        self.petPos = [[0,0] for i in range(n)]
        self.petType = [0]*n
        for i,[x,y,t] in enumerate(nz):
            self.petPos[i] = [x-1, y-1]
            self.petType[i] = t
        self.personNum = m
        self.personPos = [[0,0] for i in range(m)]
        for i,[x,y] in enumerate(mz):
            self.personPos[i] = [x-1, y-1]
        self.out = ["."]*m
        self.fence = [[0 for i in range(SIZE)] for j in range(SIZE)]
        self.turn = 0
        self.personMove = [deque([]) for i in range(m)]
        self.prePersonPos = [[0,0] for i in range(m)]

        self.status = [0]*self.personNum
        for i in range(self.personNum):
            self.SetStatus(i, NOTHING)
    
    def MovePets(self, moveLis):
        for i,s in enumerate(moveLis):
            for t in s:
                dx, dy = moveDictLarge[t]
                self.petPos[i][0] += dx
                self.petPos[i][1] += dy
    
    def MovePerson(self):
        for i,s in enumerate(self.out):
            self.MovePersonSub(i, s)
            
    def MovePersonSub(self, i, s):
        if s in "UDLR":
            dx, dy = moveDictLarge[s]
            self.personPos[i][0] += dx
            self.personPos[i][1] += dy
        elif s in "udlr":
            x,y = self.personPos[i]
            dx, dy = moveDictSmall[s]
            self.fence[x+dx][y+dy] = 1
        elif s == ".": pass
        else: assert 0, "error in MovePerson() function."
    
    def DeterminMove(self):
        for i in range(self.personNum):
            if len(self.personMove[i]):
                move = self.personMove[i].popleft()
                flg = 0
                while move in "0123456789":
                    self.SetStatus(i, int(move))
                    if len(self.personMove[i]):
                        move = self.personMove[i].popleft()
                    else:
                        flg = 1
                        break
                if flg: continue
                ret = self.Check(i, move)
                if type(ret) is str:
                    move = ret
                    while move in "0123456789":
                        self.SetStatus(i, int(move))
                        if len(self.personMove[i]):
                            move = self.personMove[i].popleft()
                        else: continue
                    self.out[i] = move
                    self.MovePersonSub(i, move)
                elif self.Check(i, move):
                    self.out[i] = move
                    self.MovePersonSub(i, move)
                else: self.personMove[i].appendleft(move)
    
    def Check(self, idx, move):
        if move == ".":
            return True
        elif move in "LRUD":
            x,y = self.personPos[idx]
            dx, dy = moveDictLarge[move]
            if self.fence[x+dx][y+dy] == 1:
                self.personMove[idx].appendleft(move)
                toX, toY = x, y
                while self.personMove[idx]:
                    s = self.personMove[idx].popleft()
                    if s == str(SETTING):
                        self.personMove[idx].appendleft(s)
                        break
                    if s not in moveDictLarge: continue
                    dx, dy = moveDictLarge[s]
                    toX += dx
                    toY += dy
                self.SetDestination(idx, MOVE, toX, toY)
                return self.personMove[idx].popleft()
            return True
        else:
            x,y = self.personPos[idx]
            dx, dy = moveDictSmall[move]
            x += dx
            y += dy
            if self.CanSetFence(x, y): return True
            else: return False
    
    def CanSetFence(self, x, y):
        for i,j in self.personPos:
            if x == i and y == j: return False
        for i,j in self.petPos:
            d = abs(i-x) + abs(j-y)
            if d <= 1: return False
        for i,j in self.prePersonPos:
            if x == i and y == j: return False
        return True

    def allocPerson(self):
        for i in range(game.personNum):
            if len(game.personMove[i]) == 0:
                return i
        return CANNOT_ALLOC

    def SetDestination(self, idx, mode, x, y):
        nowX, nowY = self.personPos[idx]
        move = ""
        if mode == MOVE:
            move = BFS(nowX, nowY, x, y)
            
        else: assert 0, "error in SetDestination() Function."
        for t in move[::-1]: self.personMove[idx].appendleft(t)
        self.personMove[idx].appendleft(str(MOVING))
        return True

    def SetDestinationDirect(self, idx, string, stat):
        self.personMove[idx].append(str(stat))
        for t in string: self.personMove[idx].append(t)

    def TurnEnd(self):
        self.out = ["."]*self.personNum
        self.turn += 1
        self.prePersonPos = copy.deepcopy(self.personPos)

    def stdIO(self):
        print("".join(self.out), flush=True)
        return input().split()

    def SetStatus(self, idx, stat):
        self.status[idx] = stat
    def GetStatus(self, idx):
        return self.status[idx]

def BFS(frX, frY, toX, toY):
    INF = 10**18
    dist = [[INF for i in range(SIZE)] for j in range(SIZE)]
    q = deque([])
    l = [[1, 0], [-1, 0], [0, 1], [0, -1]]

    dist[frX][frY] = 0
    q.append((frX, frY))

    while q:
        x,y = q.popleft()
        for dx, dy in l:
            if 0 <= x+dx < SIZE and 0 <= y+dy < SIZE and dist[x+dx][y+dy] == INF:
                if game.fence[x+dx][y+dy] == 0 and fence2[x+dx][y+dy] == 0:
                    dist[x+dx][y+dy] = dist[x][y] + 1
                    q.append((x+dx, y+dy))
    move = ""
    nowX, nowY = toX, toY
    if dist[toX][toY] == INF:
        newVal = INF
        for dx, dy in l:
            if 0 <= toX+dx < SIZE and 0 <= toY+dy < SIZE:
                newVal = min(newVal, dist[toX+dx][toY+dy])
        dist[toX][toY] = newVal + 1
    assert dist[toX][toY] != INF, "error in BFS() function."
    while nowX != frX or nowY != frY:
        for dx, dy in l:
            if 0 <= nowX+dx < SIZE and 0 <= nowY+dy < SIZE:
                if dist[nowX+dx][nowY+dy] == dist[nowX][nowY] - 1:
                    if   dx == 1:  move += "U"
                    elif dx == -1: move += "D"
                    elif dy == 1:  move += "L"
                    elif dy == -1: move += "R"
                    else: assert 0, "error in BFS() function."
                    nowX, nowY = nowX+dx, nowY+dy
                    break
    return move[::-1]

class MoveInfo:
    def __init__(self):
        self.moveQue = deque([])
        self.doingMainFunc = None
    def EndFunc(self):
        self.doingCheckFunc = None
        self.doingMainFunc = None
        self.doingArgs = []
    def Append(self, mainFunc):
        self.moveQue.append(mainFunc)
    def Popleft(self):
        mainFunc = self.moveQue.popleft()
        return mainFunc
    def DetermineMove(self):
        if self.doingMainFunc == None:
            if len(self.moveQue):
                self.doingMainFunc = self.Popleft()
            else:
                return
        self.doingMainFunc()

def DebugOut():
    d = [[1 for i in range(SIZE)] for j in range(SIZE)]
    q = deque([])
    s = set([])
    x,y = game.personPos[0]
    d[x][y] == 0
    s.add((x,y))
    q.append((x,y))
    l = [[0,1],[0,-1],[1,0],[-1,0]]    
    while q:
        x,y = q.popleft()
        for dx,dy in l:
            if 0 <= x+dx < SIZE and 0 <= y+dy < SIZE:
                if game.fence[x+dx][y+dy] == 1: continue
                if d[x+dx][y+dy] == 1:
                    d[x+dx][y+dy] = 0
                    q.append((x+dx, y+dy))
                    s.add((x+dx, y+dy))
    c = [0]*5
    for i in range(game.petNum):
        x,y = game.petPos[i]
        t = game.petType[i]
        if (x,y) in s:
            c[t-1] += 1
    print("#DEBUG", len(s), *c)

#################################

n = int(input())
nz = [list(map(int,input().split())) for i in range(n)]
m = int(input())
mz = [list(map(int,input().split())) for i in range(m)]
game = Game(n,nz,m,mz)
moveInfo = MoveInfo()

EXIST_DOG = False
for t in game.petType:
    if t == DOG:
        EXIST_DOG = True
        break

tantou = [-1]*len(moveStr)
moveStrLen = len(moveStr)
def MakeFence():
    """柵を作る"""
    global moveFlg, lockPos, readyFlg, moveStrLen
    for i in range(game.personNum):
        if len(moveStr):
            x, y, move = moveStr.popleft()
            if IsReady(i):
                if tantou[i] != -1: readyFlg[tantou[i]] = True
                tantou[i] = moveStrLen - len(moveStr) - 1
                game.SetDestination(i, MOVE, x, y)
                game.SetStatus(i, MOVING)
                game.SetDestinationDirect(i, move, SETTING)
            else:
                moveStr.appendleft( (x, y, move) )
        if game.GetStatus(i) == SETTING:
            if LockCheck(i): #動物を閉じ込めることができるかチェック(犬以外)
                Lock(i) #閉じ込める処理を割り込ませる
        if len(moveStr) == 0: moveFlg[i] = 1
    if len(moveStr) == 0:
        moveInfo.EndFunc()
        moveInfo.Append(CatchAnimals)
        print("# MakeFence has finished!")

lockPos = []
flgCatchAnimal = [-1]*game.personNum
for i in range(2, SIZE, 3):
    lockPos.append((i, fenceLength))
for i in range(SIZE-2, 1, -3):
    lockPos.append((i, SIZE-fenceLength))
lockedFlg = [False]*(len(lockPos))
readyFlg = [False]*(len(lockPos))
def DistManhattan(x1, y1, x2, y2):
    return abs(x1-x2) + abs(y1-y2)

def CatchAnimals():
    """動物を捕まえる"""
    for i in range(game.personNum):
        if IsReady(i):
            if tantou[i] != -1: readyFlg[tantou[i]] = True
            if LockCheck2(i) and lockedFlg[flgCatchAnimal[i]] == False and readyFlg[flgCatchAnimal[i]]:
                Lock(i)
                lockedFlg[flgCatchAnimal[i]] = True
            else:
                if flgCatchAnimal[i] == -1:
                    d = []
                    x1,y1 = game.personPos[i]
                    for j,[x,y] in enumerate(lockPos):
                        d.append([j, x, y, DistManhattan(x,y,x1,y1)])
                    d.sort(key= lambda val : val[3])
                    game.SetDestination(i, MOVE, d[0][1], d[0][2])
                    flgCatchAnimal[i] = d[0][0]
                else:
                    now = flgCatchAnimal[i]
                    if i%2 == 0:
                        now += 1
                    else:
                        now -= 1
                    if now == len(lockPos):
                        now = 0
                    if now == -1:
                        now = len(lockPos) - 1
                    game.SetDestination(i, MOVE, *lockPos[now])
                    flgCatchAnimal[i] = now
        else:
            if game.GetStatus(i) == SETTING:
                if LockCheck(i): #動物を閉じ込めることができるかチェック(犬以外)
                    Lock(i) #閉じ込める処理を割り込ませる
                

moveFlg = [0]*game.personNum
flg1, flg2 = False, False
def CatchDog1():
    """上の方で犬を捕まえる"""
    pos1 = (1,14)
    pos2 = (1,15)
    lis = []
    for idx, [x, y] in enumerate(game.personPos):
        st = BFS(x, y, *pos1)
        d = len(st)
        lis.append([idx, d])
    lis.sort(key= lambda val : val[1])

    flg = [0]*(game.personNum)
    flg[lis[0][0]] = 1
    flg[lis[1][0]] = 1
    game.SetDestination(lis[0][0], MOVE, *pos1)
    game.SetDestinationDirect(lis[0][0], "Lr"*10 + "Ud", SETTING)

    game.SetDestination(lis[1][0], MOVE, *pos2)
    game.SetDestinationDirect(lis[1][0], "Rl"*10 + "Ud", SETTING)

    c = 0
    for i in range(game.personNum):
        if flg[i]: continue
        if c%2 == 0:
            pos = (0,4)
        else:
            pos = (0, 25)
        c += 1
        game.SetDestination(i, MOVE, *pos)

    moveInfo.EndFunc()
    moveInfo.Append(CatchDog2)
    print("# CatchDog1() function has finished!")

def CatchDog2():
    if IsAllReady() and CheckAllDogIn():
        for i in range(game.personNum):
            x,y = game.personPos[i]
            if (x,y) == (0,4):
                game.SetDestinationDirect(i, "r", SETTING)
            elif (x,y) == (0, 25):
                game.SetDestinationDirect(i, "l", SETTING)
            else:
                assert 0, "error in CatchDog2() function."
        moveInfo.EndFunc()
        moveInfo.Append(MakeFence)
        print("# CatchDog2() function has finished!")

def CheckAllDogIn():
    for i,[x,y] in enumerate(game.petPos):
        t = game.petType[i]
        if t != DOG: continue
        if x == 0 and 7 <= y <= 22:
            pass
        else:
            return False
    if not game.CanSetFence(0, 5): return False
    if not game.CanSetFence(0, 24): return False
    return True

def Lock(idx):
    game.SetStatus(idx, SETTING_EXCEPTION)
    x,y = game.personPos[idx]
    if y <= SIZE//2:
        move = "lu" + str(SETTING)
    else:
        move = "rd" + str(SETTING)
    for s in move[::-1]:
        game.personMove[idx].appendleft(s)

def CountBFS(sx, sy, direct):
    if not (0 <= sy < SIZE):
        return False
    l = [(1,0), (-1,0), (0,1), (0,-1)]
    d = [[0 for i in range(SIZE)] for j in range(SIZE)]
    q = deque([])
    d[sx][sy] = 1
    q.append((sx, sy))

    low = 0
    up  = SIZE
    if direct == "L":   up = sy
    elif direct == "R": low = sy
    else: assert 0, "error in CountBFS() function."

    while q:
        x,y = q.popleft()
        for dx, dy in l:
            if 0 <= x+dx < SIZE and low <= y+dy < up:
                if game.fence[x+dx][y+dy] == 0 and fence2[x+dx][y+dy] == 0:
                    if d[x+dx][y+dy] == 0:
                        d[x+dx][y+dy] = d[x][y] + 1
                        q.append((x+dx, y+dy))
    m = 0
    for p in d:
        m = max(m, max(p))
    if m <= 2: return False # スペースが十分確保できてなければ確保しない
    for x,y in game.personPos:
        if d[x][y] != 0: return False # 人間がスペースにいたら確保しない
    for i,[x,y] in enumerate(game.petPos):
        if d[x][y] >= 3:
            if game.petType[i] != DOG:
                return True
    return False

def CountBFS2(sx, sy, direct):
    if not (0 <= sy < SIZE):
        return False
    l = [(1,0), (-1,0), (0,1), (0,-1)]
    d = [[0 for i in range(SIZE)] for j in range(SIZE)]
    q = deque([])
    d[sx][sy] = 1
    q.append((sx, sy))

    low = 0
    up  = SIZE
    if direct == "L":   up = sy
    elif direct == "R": low = sy
    else: assert 0, "error in CountBFS() function."

    while q:
        x,y = q.popleft()
        for dx, dy in l:
            if 0 <= x+dx < SIZE and low <= y+dy < up:
                if game.fence[x+dx][y+dy] == 0 and fence2[x+dx][y+dy] == 0:
                    if d[x+dx][y+dy] == 0:
                        d[x+dx][y+dy] = d[x][y] + 1
                        q.append((x+dx, y+dy))
    m = 0
    for p in d:
        m = max(m, max(p))
    if m <= 2: return False # スペースが十分確保できてなければ確保しない
    for x,y in game.personPos:
        if d[x][y] != 0: return False # 人間がスペースにいたら確保しない
    for i,[x,y] in enumerate(game.petPos):
        if d[x][y] >= 2:
            if game.petType[i] != DOG:
                return True
    return False

def LockCheck(idx):
    nowX, nowY = game.personPos[idx]
    x,y = nowX, nowY
    if nowY <= SIZE//2:
        direction = "L"
        y -= 1
    else:
        direction = "R"
        y += 1
    return CountBFS(x, y, direction)

def LockCheck2(idx):
    nowX, nowY = game.personPos[idx]
    x,y = nowX, nowY
    if nowY <= SIZE//2:
        direction = "L"
        y -= 1
    else:
        direction = "R"
        y += 1
    return CountBFS2(x, y, direction)

def IsAllReady():
    for s in game.personMove:
        if len(s) != 0: return False
    return True

def IsReady(idx):
    return len(game.personMove[idx]) == 0

if EXIST_DOG:
    moveInfo.Append(CatchDog1)
else:
    moveInfo.Append(MakeFence)

def Move():
    moveLis = game.stdIO()
    game.MovePets(moveLis)

def main():
    for turn in range(TURN_MAX):
        moveInfo.DetermineMove()
        game.DeterminMove()
        Move()
        game.TurnEnd()
        if turn == TURN_MAX-2: DebugOut()
if __name__ == '__main__':
    main()
