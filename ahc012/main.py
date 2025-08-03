import random
import math
import bisect
import copy
import time

"""
四角形で囲う
具体的にはy軸に平行な直線とx軸に平行な直線の2種類を使って区分けを管理する
x1 < x2の範囲に含まれるイチゴは
[x1, x2)を満たすもの
同様に、
y1 < y2の範囲に含まれるイチゴは
[y1, y2)を満たすもの
(直線上にある場合を除くため)

管理しやすくするため
x = ±10**5
y = ±10**5
に仮想的に最小値と最大値を入れておく
(答えを出力するときに間違えて出力しないように注意)
"""

class Game:
    TIME_LIMIT = 2.7
    XY_MIN = -10**5
    XY_MAX = -10**5
    def __init__(self):
        self.stat_time = time.time()
        self.n, self.k = map(int,input().split())
        self.a = list(map(int,input().split()))
        self.z = [list(map(int,input().split())) for i in range(self.n)]
        self.insert_line(self.XY_MIN, 0)
        self.insert_line(self.XY_MIN, 1)
        self.insert_line(self.XY_MAX, 0)
        self.insert_line(self.XY_MAX, 1)

    x_line = set([])
    y_line = set([])  
    def insert_line(self, xy, sign):
        """x = vもしくはy = vとなる直線を挿入する
        
        sign = 0のときはx, sign = 1のときはy
        """
        if sign == 0:
            self.x_line.add(xy)
        elif sign == 1:
            self.y_line.add(xy)
        else:
            assert 0, "error in insert_line() function."
    
    def output_answer(self):
        l = 0
        for x in self.best_x_line:
            if x == self.XY_MIN or x == self.XY_MAX:
                continue
            l += 1
        for y in self.best_y_line:
            if y == self.XY_MIN or y == self.XY_MAX:
                continue
            l += 1
        print(l)
        for x in self.best_x_line:
            if x == self.XY_MIN or x == self.XY_MAX:
                continue
            print(x, 10**5, x-1, -10**5)
        for y in self.best_y_line:
            if y == self.XY_MIN or y == self.XY_MAX:
                continue
            print(10**5, y, -10**5, y-1)
    
    def get_score(self):
        x_line_list = sorted(list(self.x_line))
        y_line_list = sorted(list(self.y_line))
        
        sections = {}
        for x, y in self.z:
            x_index = bisect.bisect_right(x_line_list, x)
            y_index = bisect.bisect_right(y_line_list, y)
            if (x_index, y_index) in sections:
                sections[(x_index, y_index)] += 1
            else:
                sections[(x_index, y_index)] = 1
        
        count = [0]*11
        for _, value in sections.items():
            if value > 10:
                continue
            count[value] += 1
        
        num = 0
        for i in range(10):
            num += min(self.a[i], count[i+1])
        score = round( 10**6 *(num /sum(self.a)) )
        self.save_best_score(score)
        return score
    
    best_x_line = set([])
    best_y_line = set([])
    best_score = 0
    def save_best_score(self, score):
        if score <= self.best_score:
            return
        self.best_score = score
        self.best_x_line = copy.deepcopy(self.x_line)
        self.best_y_line = copy.deepcopy(self.y_line)

    def is_time_limit(self):
        return time.time() - self.stat_time >= self.TIME_LIMIT
    
    def simulated_annealing(self, T, rate):
        
        def erase_line(xy, r):
            if xy == 0:
                self.x_line.discard(r)
            else:
                self.y_line.discard(r)
        
        def insert_line(xy, r):
            if xy == 0:
                self.x_line.add(r)
            else:
                self.y_line.add(r)

        def erase_random_line():
            r = random.randint(0, 1)
            if r == 0:
                #xを消す
                if len(self.x_line) == 2:
                    return None
                r = random.randint(0, len(self.x_line)-1)
                while x_list[r] == self.XY_MAX or x_list[r] == self.XY_MIN:
                    r = random.randint(0, len(self.x_line)-1)
                val = x_list[r]
                erase_line(0, x_list[r])
                return [0, 0, val]
            else:
                #yを消す
                if len(self.y_line) == 2:
                    return None
                r = random.randint(0, len(self.y_line)-1)
                while y_list[r] == self.XY_MAX or y_list[r] == self.XY_MIN:
                    r = random.randint(0, len(self.y_line)-1)
                val = y_list[r]
                erase_line(1, y_list[r])
                return [0, 1, val]

        def insert_random_line():
            r = random.randint(0, 1)
            if len(self.x_line) + len(self.y_line) >= self.k + 4:
                    return None
            if r == 0:
                r = random.randint(-10**4+1, 10**4-1)
                while r in self.x_line:
                    r = random.randint(-10**4+1, 10**4-1)
                insert_line(0, r)
                return [1, 0, r]
            else:
                r = random.randint(-10**4+1, 10**4-1)
                while r in self.y_line:
                    r = random.randint(-10**4+1, 10**4-1)
                insert_line(1, r)
                return [1, 1, r]

        def operate():
            r = random.randint(0, 1)
            if r == 0:
                return erase_random_line()
            else:
                return insert_random_line()
        
        def reset(ret):
            if ret is None:
                return
            elif ret[0] == 0:
                insert_line(*ret[1:])
            else:
                erase_line(*ret[1:])

        now_score = self.get_score()
        iteration = 0
        
        while 1:
            if self.is_time_limit():
                return iteration, T
            
            x_list = list(self.x_line)
            y_list = list(self.y_line)
        
            ret = operate()
            new_score = self.get_score()

            t = (new_score - now_score)/T
            if t > 1:
                prob = 1
            else:
                prob = pow(math.e, (new_score - now_score)/T)

            if prob > random.random():
                now_score = new_score
            else:
                reset(ret)
            
            T *= rate
            iteration += 1


game = Game()


t = 2*10**4 // 50
now = -10**4
for i in range(25):
    game.insert_line(now, 0)
    now += t
now = -10**4
for j in range(25):
    game.insert_line(now, 1)
    now += t

a,b = game.simulated_annealing(1000, 0.99)
#print(a,b)
game.output_answer()
