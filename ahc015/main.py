from copy import deepcopy
import sys

MAX_TURN = 100
GRID_SIZE = 10

#UnionFind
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


class Game:
    turn = 0
    position = None
    grid = [[0 for i in range(GRID_SIZE)] for j in range(GRID_SIZE)]
    type_count = [0]*3

    def __init__(self):
        self.flutes = list(map(int,input().split()))
        self.position = self.__recieve()
        self.count = []
        for i in range(1, 4):
            self.count.append([i, self.flutes.count(i)])
        self.count.sort(key= lambda val : val[1], reverse=True)
    
    def __recieve(self):
        pos = int(input())
        self.add_flutes(pos)
        return pos
    
    def answer(self, direction):
        self.turn += 1
        if self.turn == MAX_TURN:
            return
        print(direction, flush=True)
        self.pad_box(direction)
        self.position = self.__recieve()
    
    def add_flutes(self, pos):
        idx = 0
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                if self.grid[i][j] == 0:
                    idx += 1
                    if idx == pos:
                        self.grid[i][j] = self.flutes[self.turn]
                        return
    
    def debug_print(self):
        for i in range(GRID_SIZE):
            print(*self.grid[i], file=sys.stderr)

    def pad_box(self, direction):
        def decide(direction):
            if direction == "F":
                d = 0
                dx = 1
            elif direction == "B":
                d = 0
                dx = -1
            elif direction == "L":
                d = 1
                dx = 1
            elif direction == "R":
                d = 1
                dx = -1
            else:
                assert 0
            return d, dx
        
        d, dx = decide(direction)

        for i in range(GRID_SIZE):
            l = []
            if d == 0:
                for j in range(GRID_SIZE):
                    if self.grid[j][i] != 0:
                        l.append(self.grid[j][i])
                if dx == -1:
                    l = l[::-1]
                
                if dx == 1:
                    s = 0
                else:
                    s = GRID_SIZE-1
                for j in range(GRID_SIZE):
                    if j < len(l):
                        self.grid[s][i] = l[j]
                    else:
                        self.grid[s][i] = 0
                    s += dx
            else:
                for j in range(GRID_SIZE):
                    if self.grid[i][j] != 0:
                        l.append(self.grid[i][j])
                if dx == -1:
                    l = l[::-1]
                
                if dx == 1:
                    s = 0
                else:
                    s = GRID_SIZE-1
                for j in range(GRID_SIZE):
                    if j < len(l):
                        self.grid[i][s] = l[j]
                    else:
                        self.grid[i][s] = 0
                    s += dx

    def is_connected(self, type, grid):
        def conv(x, y):
            return x*GRID_SIZE + y
        
        uf = UnionFind(GRID_SIZE ** 2 + 1)
        for x in range(GRID_SIZE):
            for y in range(GRID_SIZE):
                if grid[x][y] == type:
                    if x+1 < GRID_SIZE:
                        if grid[x+1][y] == type:
                            uf.union(conv(x, y), conv(x+1, y))
                    if y+1 < GRID_SIZE:
                        if grid[x][y+1] == type:
                            uf.union(conv(x, y), conv(x, y+1))

        s = set()
        for x in range(GRID_SIZE):
            for y in range(GRID_SIZE):
                if grid[x][y] == type:
                    r = uf.find(conv(x,y))
                    s.add(r)
        return len(s) == 1
    
    def dry_pad_box(self, direction):
        def decide(direction):
            if direction == "F":
                d = 0
                dx = 1
            elif direction == "B":
                d = 0
                dx = -1
            elif direction == "L":
                d = 1
                dx = 1
            elif direction == "R":
                d = 1
                dx = -1
            else:
                assert 0
            return d, dx
        
        d, dx = decide(direction)
        grid = deepcopy(self.grid)

        for i in range(GRID_SIZE):
            l = []
            if d == 0:
                for j in range(GRID_SIZE):
                    if grid[j][i] != 0:
                        l.append(grid[j][i])
                if dx == -1:
                    l = l[::-1]
                
                if dx == 1:
                    s = 0
                else:
                    s = GRID_SIZE-1
                for j in range(GRID_SIZE):
                    if j < len(l):
                        grid[s][i] = l[j]
                    else:
                        grid[s][i] = 0
                    s += dx
            else:
                for j in range(GRID_SIZE):
                    if grid[i][j] != 0:
                        l.append(grid[i][j])
                if dx == -1:
                    l = l[::-1]
                
                if dx == 1:
                    s = 0
                else:
                    s = GRID_SIZE-1
                for j in range(GRID_SIZE):
                    if j < len(l):
                        grid[i][s] = l[j]
                    else:
                        grid[i][s] = 0
                    s += dx
        return grid
    
    def get_score(self, grid):
        def conv(x, y):
            return x*GRID_SIZE + y
        
        uf = UnionFind(GRID_SIZE ** 2 + 1)
        for x in range(GRID_SIZE):
            for y in range(GRID_SIZE):
                if x+1 < GRID_SIZE:
                    if grid[x+1][y] == grid[x][y]:
                        uf.union(conv(x, y), conv(x+1, y))
                if y+1 < GRID_SIZE:
                    if grid[x][y+1] == grid[x][y]:
                        uf.union(conv(x, y), conv(x, y+1))

        s = set()
        for x in range(GRID_SIZE):
            for y in range(GRID_SIZE):
                r = uf.find(conv(x,y))
                s.add(r)
        score = 0
        for t in s:
            score += uf.size(t) ** 2
        return score

def f(grid):
    l = []
    for d in "FBLR":
        grid2 = game.dry_pad_box(d)
        s = game.get_score(grid2)
        l.append([s, d])
    l.sort(key= lambda val : val[0], reverse=True)
    return l[0][1]


game = Game()
pre_direct = None
for i in range(MAX_TURN):
    direction = "F"
    if i != MAX_TURN-1:
        next_flutes = game.flutes[i+1]
        if game.count[0][0] == next_flutes:
            direction = "B"
    
    if game.turn >= 90 and (not game.is_connected(game.count[0][0], deepcopy(game.grid))):
        for d in "FBLR":
            grid = game.dry_pad_box(d)
            if game.is_connected(game.count[0][0], grid):
                direction = d
                break
    pre_direct = direction

    if game.turn == 98:
        direction = f(deepcopy(game.grid))
    game.answer(direction)
