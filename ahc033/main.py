import sys

moves = {
    "U": (-1,0),
    "D": (1,0),
    "L": (0,-1),
    "R": (0,1),
}

class Crane:
    FREE = 0
    CATCH = 1
    DESTROYED = 2
    def __init__(self, index):
        self.index = index
        self.is_bigsize = (index == 0)
        self.x = index
        self.y = 0
        self.status = self.FREE
        self.catching_container = -1
    
    def is_big_crane(self):
        return self.is_bigsize
    
    def is_catching_container(self):
        return self.status == self.CATCH

    def move(self, dx, dy):
        self.x += dx
        self.y += dy
    
    def get_position(self):
        return self.x, self.y
    
    def catch(self, container_index):
        assert self.status != self.DESTROYED
        self.status = self.CATCH
        self.catching_container = container_index
    
    def release(self):
        assert self.status != self.DESTROYED
        self.status = self.FREE
        ret = self.catching_container
        self.catching_container = -1
        return ret

    def destroy(self):
        assert self.status == self.FREE
        self.status = self.DESTROYED

class Simulator:
    MAX_TURN = 10000

    def __init__(self, n: int, a: list[list[int]]):
        self.n = n
        self.containers = [[] for i in range(self.n)]
        for i, x in enumerate(a):
            self.containers[i] = x[::-1]

        self.turn = 0
        self.queries = [["" for i in range(self.MAX_TURN)] for j in range(self.n)]
        self.cranes = [Crane(i) for i in range(self.n)]
        self.container_positions = [[-1 for i in range(self.n)] for j in range(self.n)]
        self.crane_positions = [[-1 for i in range(self.n)] for j in range(self.n)]
        for i in range(self.n):
            self.crane_positions[i][0] = i
        self.removed_containers = []

        self._add_container()
    
    def _add_container(self):
        # 左端にコンテナとクレーンがなければ追加する
        for i in range(self.n):
            if self.container_positions[i][0] == -1:
                if self.crane_positions[i][0] != -1:
                    idx = self.crane_positions[i][0]
                    if self.cranes[idx].is_catching_container():
                        continue

                if self.containers[i]:
                    self.container_positions[i][0] = self.containers[i].pop()
    
    def _remove_container(self):
        # 右端にコンテナがあれば撤去する
        for i in range(self.n):
            if self.container_positions[i][-1] != -1:
                self.notify_remove_container(self.container_positions[i][-1], i)
                self.container_positions[i][-1] = -1
    
    def update(self):
        next_container_positions = self.container_positions[::]

        # queriesの通りに移動する
        for i in range(self.n):
            match self.queries[i][self.turn]:
                case "P":
                    x, y = self.cranes[i].get_position()
                    assert self.container_positions[x][y] != -1

                    self.cranes[i].catch(self.container_positions[x][y])
                    self.container_positions[x][y] = -1

                case "Q":
                    x, y = self.cranes[i].get_position()
                    assert self.container_positions[x][y] == -1

                    self.container_positions[x][y] = self.cranes[i].release()
                case "U" | "D" | "R" | "L":
                    x, y = self.cranes[i].get_position()
                    dx, dy = moves[self.queries[i][self.turn]]
                    assert 0 <= x + dx < self.n # 範囲内か？
                    assert 0 <= y + dy < self.n # 範囲内か？
                    assert self.crane_positions[x][y] == i

                    if not self.cranes[i].is_big_crane() and self.cranes[i].is_catching_container():
                        assert next_container_positions[x+dx][y+dy] == -1

                    self.crane_positions[x][y] = -1
                    self.crane_positions[x + dx][y + dy] = i
                    self.cranes[i].move(dx, dy)

                case "." | "":
                    pass

                case "B":
                    self.cranes[i].destroy()
                    x, y = self.cranes[i].get_position()
                    self.crane_positions[x][y] = -1

                case _:
                    assert 0, self.queries[i][self.turn]

        # 最後にgridを更新する
        self.container_positions = next_container_positions

        self._add_container()
        self._remove_container()
    
    def output_queries(self):
        for i in range(self.n):
            print("".join(self.queries[i]))

    def notify_remove_container(self, container_index: int, position: int):
        # NOTE: 得点計管理
        self.removed_containers.append(container_index)

    def debug_print_grid(self):
        for i in range(self.n):
            print(*self.container_positions[i], file=sys.stderr)
    
    def query(self, crane_index, move):
        self.queries[crane_index][self.turn] = move

    def add_turn(self):
        #self.debug_print_grid()
        self.update()
        self.turn += 1

class SolverTemplate:
    def __init__(self, n, a):
        self.n = n
        self.a = a
        self.simulator = Simulator(n, a)

    def solve(self):
        for i in range(n):
            print(".")

class SimpleSolver(SolverTemplate):
    def __init__(self, n, a):
        super().__init__(n, a)

class Test(SolverTemplate):
    TAKE_OUT = 0
    STORAGE = 1

    def __init__(self, n, a):
        super().__init__(n, a)

        self.storages = []
        for i in range(5):
            for j in range(1, 4):
                self.storages.append([i, j])
        
        self.depandency = [[] for i in range(self.n ** 2)]
        for i in range(self.n):
            for j in range(self.n):
                idx = self.a[i][j]
                for k in range(j):
                    self.depandency[idx].append(self.a[i][k])
        
        # 1番上のコンテナ以外は爆破する
        for i in range(1, self.n):
            self.simulator.query(i, "B")
        self.simulator.add_turn()

        self.crane_pos = [0, 0]
        self.possible_container = [i*5 for i in range(self.n)]
    
    def add_task(self, type, container_index):
        def get_move_string(fr_x, fr_y, to_x, to_y):
            r = []
            r += ["D"] * max(to_x - fr_x, 0)
            r += ["U"] * max(fr_x - to_x, 0)
            r += ["R"] * max(to_y - fr_y, 0)
            r += ["L"] * max(fr_y - to_y, 0)
            return r
        
        if type == self.TAKE_OUT:
            x, y = container_index//5, 4
            for i in range(self.n):
                if self.possible_container[i] == container_index:
                    self.possible_container[i] += 1
                    if self.possible_container[i] % 5 == 4:
                        self.possible_container[i] = -1
        else:
            if self.storages:
                x, y = self.storages.pop()
            else:
                return False

        fr_x, fr_y = None, None
        for i in range(self.n):
            for j in range(self.n):
                if self.simulator.container_positions[i][j] == container_index:
                    fr_x, fr_y = i, j
        
        assert fr_x is not None

        move = []
        move.extend(get_move_string(*self.crane_pos, fr_x, fr_y))
        move.append("P")
        move.extend(get_move_string(fr_x, fr_y, x, y))
        move.append("Q")
        self.crane_pos = [x, y]

        for m in move:
            self.simulator.query(0, m)
            self.simulator.add_turn()
        
        if fr_y != 0:
            self.storages.append([fr_x, fr_y])
        return True

    def solve(self):
        moved = [False for i in range(self.n ** 2 + 1)]
        removed = [False for i in range(self.n ** 2 + 1)]

        index = 0
        while index < self.n ** 2:
            tasked = False

            # もし搬出できるコンテナがあるなら搬出する
            for i in range(self.n):
                for j in range(self.n):
                    if self.simulator.container_positions[i][j] != -1:
                        idx = self.simulator.container_positions[i][j]
                        if idx in self.possible_container:
                            self.add_task(self.TAKE_OUT, idx)
                            removed[idx] = True
                            moved[idx] = True
                            tasked = True
            
            if tasked:
                continue

            if removed[index]:
                index += 1
                continue

            break_ = False
            for i in self.depandency[index]:
                if moved[i]:
                    continue
                moved[i] = True
                ret = self.add_task(self.STORAGE, i)
                if not ret:
                    break_ = True
                    break
            if break_:
                break
            self.add_task(self.TAKE_OUT, index)
            removed[index] = True
            moved[index] = True
            index += 1
        
        self.simulator.output_queries()

n = int(input())
a = [list(map(int,input().split())) for i in range(n)]

solver = Test(n, a)
solver.solve()
