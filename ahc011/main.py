import copy
import random
import time
import math
from collections import deque

#TODO
#たまに途中で止まる
#SAの改善
#リファクタリング
#右下の4つがそろわないことがある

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
        return '\n'.join('{}: {}'.format(r, self.members(r)) for r in self.roots())


class GridInfo:
    space_position = [None, None]
    def __init__(self):
        self.grid_size, self.t = map(int,input().split())
        self.grid_for_sa = [list(input()) for i in range(self.grid_size)]
        self.grid = copy.deepcopy(self.grid_for_sa)
        self.can_move = [[True for i in range(self.grid_size)] for j in range(self.grid_size)]

        for i in range(self.grid_size):
            if "0" in self.grid_for_sa[i]:
                self.space_position = [i, self.grid_for_sa[i].index("0")]
    
    def replace_space_position(self, to_x, to_y):
        """空白の場所を入れ替える"""
        fr_x, fr_y = self.space_position
        self.grid[fr_x][fr_y], self.grid[to_x][to_y] =\
             self.grid[to_x][to_y], self.grid[fr_x][fr_y]
        self.space_position = [to_x, to_y]

class Game:
    TIME_LIMIT = 2.6
    best_ans = []
    best_size = 0

    ans = []

    all_directions = ["L", "U", "R", "D"]

    direction_bit = {"L": 0, "U": 1, "R": 2, "D": 3}
    convert_direction_to_coordinate = {"L": (0, -1), "U": (-1, 0), "R": (0, 1), "D": (1, 0)}
    convert_coordinate_to_direction = {(0, -1): "L", (-1, 0): "U", (0, 1): "R", (1, 0): "D"}
    convert_reverse_direction = {"L": "R", "R": "L", "U": "D", "D": "U"}

    debug_log = []

    def __init__(self):
        if DEBUG:
            self.TIME_LIMIT *= 60
        self.grid_info = GridInfo()
        self.start_time = time.time()
        self.exchange_limit = self.grid_info.t
    
    def get_max_tree_size(self):
        """最大の木の大きさを返す"""
        
        def convert_coordinate(x,y):
            return x*self.grid_info.grid_size + y
        
        max_size = 0
        edges = []
        for i in range(self.grid_info.grid_size):
            for j in range(self.grid_info.grid_size):
                for direction in "RD":
                    if self.has_edge(i,j,direction):
                        fr = convert_coordinate(i, j)
                        delta = self.convert_direction_to_coordinate[direction]
                        to_x = i + delta[0]
                        to_y = j + delta[1]
                        to = convert_coordinate(to_x, to_y)
                        edges.append([fr, to])
        uf = UnionFind(self.grid_info.grid_size**2)
        ng_flags = [0 for i in range(self.grid_info.grid_size ** 2)]
        for a,b in edges:
            if not uf.same(a,b):
                uf.union(a,b)
            else:
                ng_flags[uf.find(a)] = 1
        max_size = 1
        for i in range(self.grid_info.grid_size):
            for j in range(self.grid_info.grid_size):
                if not ng_flags[uf.find(convert_coordinate(i, j))]:
                    max_size = max(max_size, uf.size(convert_coordinate(i, j)))
        
        self.update_best_ans(max_size)

        return max_size
    
    def update_best_ans(self, new_score):
        if self.best_size < new_score:
            self.best_size = new_score
            self.best_ans = []
            # deepcopy
            for grid in self.grid_info.grid_for_sa:
                self.best_ans.append(grid[::])

    def has_edge(self, x, y, direction):
        """座標(x, y)からdirection方向に辺があるか調べる"""
        delta = self.convert_direction_to_coordinate[direction]
        to_x = x + delta[0]
        to_y = y + delta[1]
        if to_x < 0 or self.grid_info.grid_size <= to_x:
            return False
        if to_y < 0 or self.grid_info.grid_size <= to_y:
            return False
        
        fr_value = int(self.grid_info.grid_for_sa[x][y], 16)
        to_value = int(self.grid_info.grid_for_sa[to_x][to_y], 16)

        if (fr_value >> self.direction_bit[direction]) & 1:
            direction = self.convert_reverse_direction[direction]
            if (to_value >> self.direction_bit[direction]) & 1:
                return True
        return False
    
    def move(self, direction):
        """direction方向に動かす"""
        delta = self.convert_direction_to_coordinate[direction]
        x, y = self.grid_info.space_position
        to_x, to_y = x + delta[0], y + delta[1]
        self.grid_info.replace_space_position(to_x, to_y)

        self.ans.append(direction)
    
    def is_time_limit(self):
        return time.time() - self.start_time >= self.TIME_LIMIT
    
    def output_answer(self):
        if len(self.ans) > self.exchange_limit:
            self.ans = self.ans[:self.exchange_limit]
        print("".join(self.ans))
    
    # for SA
    
    def swap_grid(self, x1, y1, x2, y2):
        """(x1,y1)と(x2,y2)の2点を交換する"""
        self.grid_info.grid_for_sa[x1][y1], self.grid_info.grid_for_sa[x2][y2] =\
            self.grid_info.grid_for_sa[x2][y2], self.grid_info.grid_for_sa[x1][y1]
    
    debug_score_list = []
    def simulated_annealing(self, T, rate):
        def debug_out():
            return
            """
            with open("log.log", mode="w") as f:
                for x in self.debug_score_list:
                    print(*x, sep="\t\t", file=f)
            return
            """
            print()
            for i in range(self.grid_info.grid_size):
                print("".join(self.best_ans[i]))
            print()
        
        def generate_random_position():
            x = random.randint(0, self.grid_info.grid_size - 1)
            if x == self.grid_info.grid_size - 1:
                y = random.randint(0, self.grid_info.grid_size - 2)
            else:
                y = random.randint(0, self.grid_info.grid_size - 1)
            return x, y

        N = self.grid_info.grid_size

        if self.grid_info.space_position != [N-1, N-1]:
            self.swap_grid(N-1, N-1, *self.grid_info.space_position)

        now_score = self.get_max_tree_size()
        iteration = 0
        
        while 1:
            if game.is_time_limit() or self.best_size == self.grid_info.grid_size ** 2 - 1:
                debug_out()
                return iteration, T
            
            x1,y1 = generate_random_position()
            x2,y2 = generate_random_position()
            if x1 == x2 and y1 == y2:
                continue
            
            self.swap_grid(x1,y1,x2,y2)
            new_score = self.get_max_tree_size()

            t = (new_score - now_score)/T
            if t > 1:
                prob = 1
            else:
                prob = pow(math.e, (new_score - now_score)/T)

            if prob > random.random():
                now_score = new_score
            else:
                self.swap_grid(x1,y1,x2,y2)
            
            T *= rate
            iteration += 1
            if iteration % 10 == 0:
                self.debug_score_list.append([iteration, self.best_size, now_score])
    
    # for make answer

    def dfs(self, x, y):
        """スペースを(x, y)に動かすための経路を返す
        
        ただし、grid_info.can_moveがFalseのマスは使わない
        """

        self.debug_log.append(str(x)+" "+str(y))

        INF = 10**18
        N = self.grid_info.grid_size
        q = deque([])
        dist = [[INF for i in range(N)] for j in range(N)]

        q.append([x, y]) #(x, y)から空白のマスを目指す
        dist[x][y] = 0
        while q:
            xx, yy = q.popleft()

            if self.grid_info.space_position == [xx, yy]:
                break

            for direction in self.all_directions:
                dx, dy = self.convert_direction_to_coordinate[direction]
                if 0 <= xx+dx < N and 0 <= yy+dy < N:
                    if self.grid_info.can_move[xx+dx][yy+dy]:
                        if dist[xx+dx][yy+dy] == INF:
                            q.append([xx+dx, yy+dy])
                            dist[xx+dx][yy+dy] = dist[xx][yy] + 1
        
        # 経路復元
        now = [self.grid_info.space_position[0], self.grid_info.space_position[1]]
        route = []
        while now != [x, y]:
            flag = 0
            for direction in self.all_directions:
                dx, dy = self.convert_direction_to_coordinate[direction]
                if 0 <= now[0]+dx < N and 0 <= now[1]+dy < N:
                    if dist[now[0]+dx][now[1]+dy] == dist[now[0]][now[1]] - 1:
                        now[0] += dx
                        now[1] += dy
                        route.append(direction)
                        flag = 1
                        break
            assert flag, "無限ループ"
        return route

    def move_piece(self, fr_x, fr_y, to_x, to_y):
        """(fr_x, fr_y)のピースを(to_x, to_y)に移動させる
        
        動かすときは必ず横→縦の順番に動かす
        """

        while fr_y != to_y:
            if fr_y < to_y:
                dest = [fr_x, fr_y + 1]
            else:
                dest = [fr_x, fr_y - 1]
            
            self.grid_info.can_move[fr_x][fr_y] = False
            route = self.dfs(*dest)
            self.grid_info.can_move[fr_x][fr_y] = True

            if fr_y < to_y:
                route += ["L"]
                fr_y += 1
            else:
                route += ["R"]
                fr_y -= 1
        
            for d in route:
                self.move(d)
        
        while fr_x != to_x:
            if fr_x < to_x:
                dest = [fr_x + 1, fr_y]
            else:
                dest = [fr_x - 1, fr_y]
            
            self.grid_info.can_move[fr_x][fr_y] = False
            route = self.dfs(*dest)
            self.grid_info.can_move[fr_x][fr_y] = True

            if fr_x < to_x:
                route += ["U"]
                fr_x += 1
            else:
                route += ["D"]
                fr_x -= 1
        
            for d in route:
                self.move(d)

    
    def serch_piece(self, x, y, ng=False):
        piece_type = self.best_ans[x][y]
        min_dist = 10**9
        min_pos = [None, None]
        N = self.grid_info.grid_size
        for i in range(N):
            for j in range(N):
                if self.grid_info.grid[i][j] == piece_type:
                    if self.grid_info.can_move[i][j]:
                        dist = abs(x-i) + abs(y-j)
                        if ng != False:
                            if dist < 2:
                                continue
                            if dist == 2:
                                if ng == "D":
                                    if abs(x-i) != 2:
                                        continue
                                elif ng == "R":
                                    if abs(y-j) != 2:
                                        continue

                        if dist < min_dist:
                            min_dist = dist
                            min_pos = [i, j]
        return min_pos

    def make_answer(self):
        def end_row(i):
            if i%2 == 0:
                route = self.dfs(i, self.grid_info.grid_size - 1)
                route += ["L", "D"]
                self.grid_info.can_move[i+1][self.grid_info.grid_size - 2] = True
                self.grid_info.can_move[i][self.grid_info.grid_size - 1] = False
            else:
                route = self.dfs(i, 0)
                route += ["R", "D"]
                self.grid_info.can_move[i+1][1] = True
                self.grid_info.can_move[i][0] = False
            for d in route:
                self.move(d)
            for j in range(self.grid_info.grid_size):
                self.grid_info.can_move[i][j] = False
        

        N = self.grid_info.grid_size
        for i in range(N-2):
            for _j in range(N):
                if i % 2 == 0:
                    j = _j
                else:
                    j = N - 1 - _j
                self.debug_log.append("pos " + str(i) + " " + str(j))
                
                if _j < N - 2:
                    fr_x, fr_y = self.serch_piece(i, j)
                    self.move_piece(fr_x, fr_y, i, j)
                    self.grid_info.can_move[i][j] = False
                
                elif _j == N - 2:
                    if i % 2 == 0:
                        self.check_and_move(i, j, i, j+1, "D")
                        fr_x, fr_y = self.serch_piece(i, j+1)
                    else:
                        self.check_and_move(i, j, i, j-1, "D")
                        fr_x, fr_y = self.serch_piece(i, j-1)
                    self.move_piece(fr_x, fr_y, i, j)
                    self.grid_info.can_move[i][j] = False
                else:
                    if i % 2 == 0:
                        fr_x, fr_y = self.serch_piece(i, j-1, "D")
                        self.move_piece(fr_x, fr_y, i+1, j-1)
                        self.grid_info.can_move[i+1][j-1] = False
                    else:
                        fr_x, fr_y = self.serch_piece(i, j+1, "D")
                        self.move_piece(fr_x, fr_y, i+1, j+1)
                        self.grid_info.can_move[i+1][j+1] = False
            end_row(i)
        
        for j in range(N-2):
            self.debug_log.append("pos " + str(N-2) + " " + str(j))
            l1, l2 = N-2, N-1
            
            self.check_and_move(l1, j, l2, j, "R")
            
            x, y = self.serch_piece(l2, j)
            self.move_piece(x, y, l1, j)
            self.grid_info.can_move[l1][j] = False

            x, y = self.serch_piece(l1, j, "R")
            self.move_piece(x, y, l1, j+1)
            self.grid_info.can_move[l1][j+1] = False

            route = self.dfs(l2, j)
            route += ["U", "R"]
            for d in route:
                self.move(d)
            self.grid_info.can_move[l1][j+1] = True
            self.grid_info.can_move[l2][j] = False

        def check():
            """残りのマスが一致するか確認"""
            for i in range(N-2, N):
                for j in range(N-2, N):
                    if self.grid_info.grid[i][j] != \
                        self.best_ans[i][j]:
                        return False
            return True
        
        l = "RDLU"
        for _ in range(4):
            for d in l:
                self.move(d)
                if check():
                    return
        for d in "RD":
            self.move(d)
        
    
    def check_and_move(self, x, y, ng_x, ng_y ,direction):
        """(x, y)に置きたいピースが(ng_x, ng_y)から
        マンハッタン距離で2以下の場合はdirection方向に2つずらす"""
        
        def check():
            xx, yy = self.serch_piece(x, y)
            dist = abs(ng_x-xx) + abs(ng_y-yy)
            if dist <= 2:
                return False
            else:
                return True
        
        if not check():
            xx, yy = self.serch_piece(x, y)
            N = self.grid_info.grid_size
            if direction == "D":
                self.move_piece(xx, yy, min(xx+2, N-1), yy)
            else:
                self.move_piece(xx, yy, xx, min(yy+2, N-1))

    def debug_print(self):
        N = self.grid_info.grid_size
        for i in range(N):
            for j in range(N):
                print(int(self.grid_info.can_move[i][j]),end="")
            print()
        print()
        with open("log.log", mode="w") as f:
            print("\n".join(self.debug_log), file=f)

DEBUG = 0

game = Game()

c, t = game.simulated_annealing(20000, 0.999)

tmp = """84d18e5518
84f1e7181a
6d75f9cbcb
c3c92ebaa2
69aacb2671
822aa6d1c1
e1cba4b869
edbae16f4b
aa267147d3
2655555120"""

tmp = tmp.split()
#game.best_ans = copy.deepcopy(tmp)

#print(c, t)
if game.best_size == game.grid_info.grid_size ** 2 - 1:
    pass
try:
    game.make_answer()
except:
    pass

#game.debug_print()
game.output_answer()
