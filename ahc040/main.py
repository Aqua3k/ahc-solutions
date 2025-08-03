"""
TODO
・確認しながら配置する方法を考える

"""

import time
import sys
import json
import atexit
import re
import copy
from functools import wraps
from collections import defaultdict
from typing import Callable, TextIO, Any, Generator
from dataclasses import dataclass
from heapq import heapify, heappushpop, heappush

@dataclass
class _TimerLog:
    elapsed_time: float = 0.0
    count: int = 0
    def add(self, elapsed_time: float):
        self.elapsed_time += elapsed_time
        self.count += 1

class Timer:
    start_time: float = time.time()
    timer_logs = defaultdict(_TimerLog)
    @classmethod
    def measure(cls, func: Callable) -> Callable:
        """時間計測デコレータ

        Args:
            func (Callable): デコレータとして使う関数

        Returns:
            Callable: ラップ関数
        """
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            start = time.time()
            result = func(*args, **kwargs)
            end = time.time()
            cls.timer_logs[func.__name__].add(end - start)
            return result
        return wrapper
    
    @classmethod
    def show(cls, file: TextIO=sys.stderr):
        """measureメソッドの計測結果をfileへ出力する

        Args:
            file (TextIO, optional): 結果を出力するファイル Defaults to sys.stderr.
        """
        for func, log in cls.timer_logs.items():
            print(f"function name       : {func}", file=file)
            print(f"called count        : {log.count}", file=file)
            print(f"sum of elapsed time : {log.elapsed_time:.4f}", file=file)
            print(f"", file=file)
    
    @classmethod
    def get_elapsed_time(cls) -> float:
        """Timerクラスの初期化からの経過時間を返す

        Returns:
            float: 経過時間
        """
        return time.time() - cls.start_time 

@Timer.measure
def deepcopy(obj):
    """デコレータで時間計測できるようにするためのラッパー関数"""
    return copy.deepcopy(obj)

JSONType = None |\
        bool |\
        int |\
        float |\
        str|\
        list['JSONType'] |\
        dict[str, 'JSONType']
ValueName = str
RegistedData = dict[ValueName, JSONType]

class Recorder:
    """標準エラー出力を使って別プロセスにデータを渡す仕組み
    https://github.com/Aqua3k/AHC-coding-templates/blob/master/recorder.py
    """
    initial_regist = True
    registed_data: dict[ValueName, JSONType] = dict()
    def __new__(cls, *args, **kwargs):
        # インスタンス化するとエラーにする
        raise TypeError(f"{cls.__name__} cannot be instantiated")

    @classmethod
    def regist(cls, value_name: ValueName, data: JSONType):
        """データを登録する

        Args:
            value_name (ValueName): 登録するときのデータの名前(同じ名前を2回以上使うと上書きされる)
            data (JSONType): 登録するデータ
        """
        if cls.initial_regist:
            atexit.register(cls._finalize)
            cls.initial_regist = False
        cls.registed_data[value_name] = data
    
    @classmethod
    def _finalize(cls):
        """外部からの呼び出し禁止
        """
        damped_data = json.dumps(cls.registed_data)
        print(f"# @Recorder: {damped_data}", file=sys.stderr)
    
    @staticmethod
    def get_registed_data(stderr: str|None) -> RegistedData:
        """登録したデータを取得する

        Args:
            stderr (str | None): 標準エラー出力

        Returns:
            RegistedData: registで登録したデータ
        """
        if stderr is None:
            return dict()
        for str in stderr.splitlines()[::-1]:
            # 後ろからチェックして一番最初にマッチした結果だけ返す
            match = re.match(r'# @Recorder: (\{.*\})', str)
            if match:
                registed_data = match.group(1)
                return json.loads(registed_data)
        return dict()

class SolverTemplate:
    def __init__(self, n: int, t: int, sigma: int, wh: list[list[int]]):
        self.n = n
        self.t = t
        self.sigma = sigma
        self.boxes: list[Box] = []
        for i, [w, h] in enumerate(wh):
            self.boxes.append(Box(i, w, h))
    
    def solve(self):
        pass

Status = Any
Diff = Any
Score = int|float

class BeamSearchTemplate:
    def __init__(self, beam_width: int):
        self.depth = 0
        self.beam_width = beam_width

    def step(self, status: Status) -> Generator[list[tuple[Status, Score]], None, None]:
        pass

    def forward(self):
        pass

    def should_terminate(self) -> bool:
        pass

    def update_beam_width(self, beam_width) -> int:
        self.beam_width = beam_width
    
    def push(self, operation, score):
        if len(self.top_paths) < self.beam_width:
            heappush(self.top_paths, (score, operation))
        else:
            heappushpop(self.top_paths, (score, operation))
    
    def optimize(self, initial_status: Status, initial_score: Score) -> Status:
        self.paths: list[tuple[int, Status]] = [(initial_score, initial_status)]
        heapify(self.paths)
        while not self.should_terminate():
            self.top_paths: list[tuple[int, Status]] = []
            heapify(self.top_paths)
            for _, path in self.paths:
                self.step(path)
            self.forward()
            self.paths = self.top_paths
            self.depth += 1
        return self.paths

@dataclass
class Operation:
    p: int
    r: int
    d: str
    b: int

    def __repr__(self):
        return f"{self.p} {self.r} {self.d} {self.b}"
    
    def __deepcopy__(self, _) -> 'Operation':
        return Operation(self.p, self.r, self.d, self.b)

@dataclass
class Box:
    index: int
    width: int
    height: int

    def __deepcopy__(self, _) -> 'Box':
        return Box(self.index, self.width, self.height)
    
    def rotate(self):
        self.width, self.height = self.height, self.width

@dataclass
class PlacedBox:
    box: Box
    left: int
    upper: int
    operation: Operation

    def __deepcopy__(self, _) -> 'PlacedBox':
        return PlacedBox(self.box, self.left, self.upper, self.operation)

class Judge:
    @staticmethod
    def query(operations: list[Operation]) -> tuple[int, int]:
        print(len(operations))
        for operation in operations:
            print(operation, flush=True)
        W, H = map(int, input().split())
        return W, H

class Simulator:
    def __init__(self, n: int, boxes: list[Box]):
        self.n = n
        self.boxes = boxes
        self.placed_boxes: list[PlacedBox|None] = [None for i in range(self.n)]

    def __eq__(self, other: Any):
        return True

    def __deepcopy__(self, _):
        replica = Simulator(self.n, self.boxes[:])
        replica.placed_boxes = self.placed_boxes[:]
        return replica
    
    @Timer.measure
    def place_position(self, operation: Operation) -> PlacedBox:
        def is_overlapping(a1, a2, b1, b2) -> bool:
            """半開区間[a1, a2)と[b1, b2)に共有する部分があるか調べる
            """
            return max(a1, b1) < min(a2, b2)

        box: Box = deepcopy(self.boxes[operation.p])
        if operation.r == 1:
            box.rotate()

        if operation.d == "U":
            if operation.b == -1:
                left = 0
            else:
                left = self.placed_boxes[operation.b].left + self.placed_boxes[operation.b].box.width
            right = left + box.width
            up = 0
            for placed_box in self.placed_boxes:
                if placed_box is None:
                    continue
                # 範囲が被っていたらupを更新
                if is_overlapping(left, right, placed_box.left, placed_box.left + placed_box.box.width):
                    up = max(up, placed_box.upper + placed_box.box.height)

        elif operation.d == "L":
            left = 0
            if operation.b == -1:
                up = 0
            else:
                up = self.placed_boxes[operation.b].upper + self.placed_boxes[operation.b].box.height
            down = up + box.height
            for placed_box in self.placed_boxes:
                if placed_box is None:
                    continue
                # 範囲が被っていたらleftを更新
                if is_overlapping(up, down, placed_box.upper, placed_box.upper + placed_box.box.height):
                    left = max(left, placed_box.left + placed_box.box.width)
        else:
            assert 0
        return PlacedBox(box, left, up, operation)
    
    def get_max_width_and_height(self) -> tuple[int, int]:
        width = 0
        height = 0
        for placed_box in self.placed_boxes:
            if placed_box is None:
                continue
            width = max(width, placed_box.left + placed_box.box.width)
            height = max(height, placed_box.upper + placed_box.box.height)
        return width, height

    def evaluate_operation(self, operation: Operation) -> tuple[PlacedBox, int, int]|None:
        if self.placed_boxes[operation.p] is not None:
            print("# already palced.")
            return None # 既に配置されていたらエラー
        if operation.b != -1 and self.placed_boxes[operation.b] is None:
            print(f"# not palced {operation.b}.")
            return None # 基準となる箱が配置されていなければエラー
        placed_box = self.place_position(operation)
        width, height = self.get_max_width_and_height()
        W = max(placed_box.left + placed_box.box.width, width)
        H = max(placed_box.upper + placed_box.box.height, height)
        return placed_box, W, H

    def add_box(self, placed_box: PlacedBox):
        self.placed_boxes[placed_box.box.index] = placed_box
    
    def get_operations(self) -> list[Operation]:
        operations = []
        for placed_box in self.placed_boxes:
            operations.append(placed_box.operation)
        return operations

class BeamSearch(BeamSearchTemplate):
    def __init__(self, n):
        self.depth = 0
        self.n = n
        self.candidates: list[int, Operation, Simulator] = []
        super().__init__(10)
    
    def should_terminate(self):
        return self.n <= self.depth
    
    def forward(self):
        self.candidates.sort(key= lambda val : val[0])
        for score, ope, sim in self.candidates[:self.beam_width]:
            s: Simulator = deepcopy(sim)
            s.add_box(ope)
            self.push(s, -score)
        self.candidates = []
    
    def step(self, status: Simulator):
        for i in range(2):
            for j in range(2):
                for k in range(self.depth + 1):
                    operation = Operation(
                        self.depth,
                        i,
                        "LU"[j],
                        k-1,
                    )
                    v = status.evaluate_operation(operation)
                    assert v is not None
                    placed_box, w, h = v
                    self.candidates.append([w + h, placed_box, status])

class BeamSearcgSolver(SolverTemplate):
    def __init__(self, n: int, t: int, sigma: int, wh: list[list[int]]):
        super().__init__(n, t, sigma, wh)
    
    def solve(self):
        simulator = Simulator(self.n, self.boxes)
        beam_search = BeamSearch(self.n)
        results = beam_search.optimize(simulator, 0)

        out = 0
        for i in range(min(self.t, len(results))):
            simu: Simulator = results[i][1]
            Judge.query(simu.get_operations())
            # Recorder.regist(f"placed {i+1}", str(simu.placed_boxes))
            out += 1

        while out < self.t:
            simu: Simulator = results[0][1]
            Judge.query(simu.get_operations())
            out += 1

class SimpleSolver(SolverTemplate):
    def __init__(self, n: int, t: int, sigma: int, wh: list[list[int]]):
        super().__init__(n, t, sigma, wh)
    
    def determine_operations(self, threshold):
        sum_of_width = 0
        ope = 0
        simulator = Simulator(self.n, self.boxes)
        for i, box in enumerate(self.boxes):
            box: Box = deepcopy(box)
            ope = Operation(
                i,
                0,
                "U",
                i-1,
            )
            if box.height < box.width:
                box.rotate()
                ope.r = 1
            if threshold < sum_of_width + box.width:
                # 次の行に配置する
                ope.b = -1
                sum_of_width = 0
            sum_of_width += box.width
                
            placed_box, _, _ = simulator.evaluate_operation(ope)
            simulator.add_box(placed_box)
        return simulator.get_operations()
    
    def solve(self):
        s = 0
        for box in self.boxes:
            s += box.height * box.width
        threshold = int(pow(s*1.4, 0.5))

        for i in range(self.t):
            threshold = int(pow(s*(0.5 + i/self.t), 0.5))
            print(f"# threshold is {threshold}")
            result = self.determine_operations(threshold)
            Judge.query(result)

if __name__ == "__main__":
    atexit.register(Timer.show)
    N, T, sigma = map(int, input().split())
    Recorder.regist("N", N)
    Recorder.regist("T", T)
    Recorder.regist("sigma", sigma)
    wh = [tuple(map(int, input().split())) for _ in range(N)]
    solver = SimpleSolver(N, T, sigma, wh)
    solver.solve()
    print(f"time: {Timer.get_elapsed_time():.3f}", file=sys.stderr)
