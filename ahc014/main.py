import time
import heapq

class Result:
    x = None
    y = None
    x1 = None
    y1 = None
    x2 = None
    y2 = None
    x3 = None
    y3 = None
    edges = None
    d1 = None
    d2 = None

    def set_rect(self, x, y, x1, y1, x2, y2, x3, y3):
        self.x, self.y = x, y
        self.x1, self.y1 = x1, y1
        self.x2, self.y2 = x2, y2
        self.x3, self.y3 = x3, y3
    
    def get_rect_size(self):
        return abs(self.x - self.x3) + abs(self.y - self.y3)
    
    def get_points(self):
        return [self.y, self.x, self.y1, self.x1, self.y3, self.x3, self.y2, self.x2]
    
    def get_directions(self):
        return self.d1, self.d2

    def get_edges(self):
        return self.edges

class Game:
    def __init__(self):
        self.n, self.m = map(int,input().split())
        self.pos = [list(map(int,input().split())) for i in range(self.m)]

        self.grid = [[0 for i in range(self.n)] for j in range(self.n)]
        for x, y in self.pos:
            self.grid[y][x] = 1

    def check_range(self, x, y):
        if 0 <= x < self.n and 0 <= y < self.n:
            return True
        else:
            return False

    def can_set_point_for_direction(self, x, y, d1, d2):
        if self.grid[x][y] != 0:
            return None

        x1, y1 = x, y
        x2, y2 = x, y
        dx1, dy1 = self.direction[d1]
        dx2, dy2 = self.direction[d2]

        x1 += dx1
        y1 += dy1
        x2 += dx2
        y2 += dy2
        edges = set([])
        edges.add((x, y, x1, y1))
        edges.add((x, y, x2, y2))
        edges.add((x1, y1, x, y))
        edges.add((x2, y2, x, y))

        f1 = 0
        f2 = 0
        while self.check_range(x1, y1):
            if self.grid[x1][y1] != 0:
                f1 = 1
                break
            edges.add((x1, y1, x1+dx1, y1+dy1))
            edges.add((x1+dx1, y1+dy1, x1, y1))
            x1 += dx1
            y1 += dy1
        
        while self.check_range(x2, y2):
            if self.grid[x2][y2] != 0:
                f2 = 1
                break
            edges.add((x2, y2, x2+dx2, y2+dy2))
            edges.add((x2+dx2, y2+dy2, x2, y2))
            x2 += dx2
            y2 += dy2
        
        if f1*f2 == 0:
            return None
        
        #4つ目の点を探す
        vec1 = [x1-x, y1-y]
        vec2 = [x2-x, y2-y]
        x3 = x + vec1[0] + vec2[0]
        y3 = y + vec1[1] + vec2[1]
        result = Result()
        result.set_rect(x, y, x1, y1, x2, y2, x3, y3)

        if not self.check_range(x3, y3):
            return None
        if self.grid[x3][y3] == 0:
            return None
        
        edges.add((x1, y1, x1+dx2, y1+dy2))
        edges.add((x1+dx2, y1+dy2, x1, y1))
        x1 += dx2
        y1 += dy2
        while self.check_range(x1, y1):
            if self.grid[x1][y1] != 0:
                break
            edges.add((x1, y1, x1+dx2, y1+dy2))
            edges.add((x1+dx2, y1+dy2, x1, y1))
            x1 += dx2
            y1 += dy2
        if x1 != x3 or y1 != y3:
            return None
        
        edges.add((x2, y2, x2+dx1, y2+dy1))
        edges.add((x2+dx1, y2+dy1, x2, y2))
        x2 += dx1
        y2 += dy1
        while self.check_range(x2, y2):
            if self.grid[x2][y2] != 0:
                break
            edges.add((x2, y2, x2+dx1, y2+dy1))
            edges.add((x2+dx1, y2+dy1, x2, y2))
            x2 += dx1
            y2 += dy1
        if x2 != x3 or y2 != y3:
            return None

        if len(self.used_edge & edges) != 0:
            return None
        result.edges = edges
        result.d1, result.d2 = d1, d2
        return result

    direction = {
        "l":  (0, -1),
        "r":  (0, 1),
        "u":  (-1, 0),
        "d":  (1, 0),
        "lu": (-1, -1),
        "ld": (1, -1),
        "ru": (-1, 1),
        "rd": (1, 1),
    }
    #確かめるべきは8組
    direction_sets = [
        ("l", "u"),
        ("l", "d"),
        ("r", "u"),
        ("r", "d"),
        ("lu", "ld"),
        ("lu", "ru"),
        ("ru", "rd"),
        ("rd", "ld")
    ]
    serch_directions = {
        "d": [0, 2],
        "u": [1, 3],
        "l": [2, 3],
        "r": [0, 1],
        "lu": [6, 7],
        "ld": [5, 6],
        "ru": [4, 7],
        "rd": [4, 5]
    }
    def get_position_status(self, x, y):
        
        results = []
        if self.grid[x][y] != 0:
            return results
        
        for d1, d2 in self.direction_sets:
            result = self.can_set_point_for_direction(x, y, d1, d2)
            if result is None:
                continue
            results.append(result)
        return results

    answer = []
    used_edge = set()
    def add_point_to_answer(self, result):

        for edge in result.get_edges():
            self.used_edge.add(edge)
        self.answer.append(result.get_points())
        x, y = result.x, result.y
        self.grid[x][y] = 1
    
    def output_answer(self):
        print(len(self.answer))
        for x in self.answer:
            print(*x)

s = time.time()
game = Game()

def get_weight(x, y):
    c = game.n // 2
    return (x-c) ** 2 + (y-c)**2 + 1

def make_priority_que():
    q = []
    for i in range(game.n):
        for j in range(game.n):
            results = game.get_position_status(i, j)
            for result in results:
                d1, d2 = result.get_directions()
                value = get_evaluation_value(result)
                q.append([value, i, j, d1, d2])
    return q

def get_evaluation_value(result):
    size = result.get_rect_size()
    x, y = result.x, result.y
    w = get_weight(x, y)
    #if len(result.d1) == 2:
    #    size *= 1.414
    return size * 100 - w

c = 1
while c != 0:
    q = make_priority_que()
    heapq.heapify(q)
    c = 0
    while q:
        _, i, j, d1, d2 = heapq.heappop(q)
        result = game.can_set_point_for_direction(i, j, d1, d2)
        if result is None:
            continue

        game.add_point_to_answer(result)
        c += 1
        points = [(i, j)]
        for dx, dy in game.direction.values():
            x, y = i, j
            x += dx
            y += dy
            while 0 <= x < game.n and 0 <= y < game.n:
                if game.grid[x][y] != 0:
                    points.append((x, y))
                    break
                x += dx
                y += dy
        
        for d1, d2 in game.direction_sets:
            x, y = i, j
            dx, dy = game.direction[d1]
            x += dx
            y += dy
            f1 = 0
            while game.check_range(x, y):
                if game.grid[x][y] != 0:
                    f1 = 1
                    break
                x += dx
                y += dy
            
            xx, yy = x, y
            x, y = i, j
            dx, dy = game.direction[d2]
            x += dx
            y += dy
            f2 = 0
            while game.check_range(x, y):
                if game.grid[x][y] != 0:
                    f2 = 1
                    break
                x += dx
                y += dy

                xx += dx
                yy += dy
        
        if f1 * f2 != 0:
            points.append((xx, yy))

        for x_, y_ in points:
            for direction_key, (dx, dy) in game.direction.items():
                x, y = x_, y_
                x += dx
                y += dy
                while 0 <= x < game.n and 0 <= y < game.n:
                    directions = game.serch_directions[direction_key]
                    for direction in directions:
                        d01, d02 = game.direction_sets[direction]
                        result = game.can_set_point_for_direction(x, y, d01, d02)
                        if result is not None:
                            value = get_evaluation_value(result)
                            d1, d2 = result.get_directions()
                            heapq.heappush(q, [value, x, y, d1, d2])
                    if game.grid[x][y] != 0:
                        break
                    x += dx
                    y += dy

game.output_answer()
