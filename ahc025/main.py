from typing import List
from enum import Enum, auto
import sys
import math
import random
from copy import deepcopy
import time
sys.setrecursionlimit(10**7)

TIME_LIMIT = 1.5
DEBUG = 0

try:
    import pypyjit
    pypyjit.set_param('max_unroll_recursion=-1')
except:
    TIME_LIMIT *= 3

def quick_sort(data: List[int], compare_method):
    if len(data) <= 1:
        return data
    pivot = data.pop(0)
    left = list()
    right = list()
    for x in data:
        if not compare_method(pivot, x):
            left.append(x)
        else:
            right.append(x)
    left = quick_sort(left, compare_method)
    right = quick_sort(right, compare_method)
    return left + [pivot] + right

def insertion_sort(data: List[int], compare_method):
    result = list()
    for x in data:
        if len(result) == 0:
            result.append(x)
        else:
            idx = bisect(result, x, compare_method)
            result.insert(idx, x)
    return result

def bisect(arr, value, compare_method):
    ng = -1
    ok = len(arr)
    while (abs(ok - ng) > 1):
        mid = (ok + ng) // 2
        mid = (ok + ng) // 2
        if compare_method(value, arr[mid]):
            ok = mid
        else:
            ng = mid
    return ok

class SortedSet():
    def __init__(self, g, compare_func):
        self.compare_func = compare_func
        self.g = deepcopy(g)
        self.elements = [[] for i in range(len(self.g))]

        for i in range(len(self.elements)):
            self.elements[i].append(self.g[i])
    
    @property
    def element_length(self):
        return len(self.elements)
    
    def bisect(self, ele):
        def is_ok(arg):
            e2 = self.elements[arg]
            e1 = deepcopy(ele)
            e1, e2 = list( set(e1) - (set(e1)&set(e2)) ), list( set(e2) - (set(e1)&set(e2)) )
            return self.compare_func(e1, e2)
        def meguru_bisect(ng, ok):
            while (abs(ok - ng) > 1):
                mid = (ok + ng) // 2
                mid = (ok + ng) // 2
                if is_ok(mid):
                    ok = mid
                else:
                    ng = mid
            return ok
        
        return meguru_bisect(-1, self.element_length)
    
    def is_existed(self, ele):
        ele = sorted(ele)
        for e in self.elements:
            if sorted(e) == ele:
                return True
        return False
    
    def get_kth_element(self, k):
        return deepcopy(self.elements[k])

    def erase(self, v):
        new = list()
        for i in range(self.element_length):
            if v not in self.elements[i]:
                new.append(self.elements[i])
        self.elements = new
    
    def add(self, v):
        ele = [v]
        idx = self.bisect(ele)
        self.elements.insert(idx, ele)
    
    def sum_two_elements(self, idx1, idx2):
        """2つの「和」を計算する"""

        e1  = self.elements[idx1]
        e2  = self.elements[idx2]

        # 重複している要素を取り除く
        p = set(e1) & set(e2)
        if len(p) != 0:
            return False, None
        ele = e1 + e2
        if self.is_existed(ele):
            return False, None

        idx = self.bisect(ele)
        self.elements.insert(idx, ele)
        return True, ele

    def __str__(self):
        s = ""
        for i,ele in enumerate(self.elements):
            s += f"{i} {ele}\n"
        return s

class Result(Enum):
    LEFT_IS_HEAVIER     = auto()
    RIGHT_IS_HEAVIER    = auto()
    EQUAL               = auto()

    CANNOT_COMPARE      = auto()

class SolverManager():
    def __init__(self):
        self.n, self.d, self.q = map(int,input().split())
        #self.solver = LargeQSolver
        #return
        if 5 <= self.q / self.n:
            self.solver = LargeQSolver
        else:
            self.solver = SmallQSolver
    
    def solve(self):
        solver = self.solver(self.n, self.d, self.q)
        solver.solve()

class SolverTemplate():
    not_used = -1
    def __init__(self, n, d, q):
        self.n, self.d, self.q = n, d, q
        self._compare_count = 0
        self._weight_sets = [[] for i in range(self.d)]
        self._groups = [self.not_used for i in range(self.n)]
        self._compare_result = dict()
        self._start_time = time.time()
    
    def solve(self):
        self.answer()

    def debug_print(self, out):
        print(f"{out}", file=sys.stderr)    
    
    def debug_answer(self):
        if not DEBUG:
            return
        _groups = deepcopy(self._groups)
        for i in range(self.n):
            # もし、割り当てていないアイテムが残っていたら0番目の集合に割り当てさせる
            if _groups[i] == self.not_used:
                _groups[i] = 0
        print("#c", *_groups)

    def can_compare(self):
        return self._compare_count < self.q and time.time() - self._start_time < TIME_LIMIT
    
    @property
    def compare_count(self):
        return self._compare_count
    
    def _record_result(self, s1: List[int], s2: List[int], result: Result):
        s1 = sorted(s1)
        s2 = sorted(s2)
        key = ( tuple(s1), tuple(s2) )
        self._compare_result[key] = result
    
    def _is_compared(self, s1: List[int], s2: List[int]):
        s1 = sorted(s1)
        s2 = sorted(s2)
        key = ( tuple(s1), tuple(s2) )
        if key in self._compare_result:
            return True
        return False
    
    def _get_compared_result(self, s1: List[int], s2: List[int]):
        s1 = sorted(s1)
        s2 = sorted(s2)
        key = ( tuple(s1), tuple(s2) )
        return self._compare_result[key]

    def compare(self, s1: List[int], s2: List[int]):
        if not self.can_compare():
            return Result.CANNOT_COMPARE
        self.debug_answer()
        if DEBUG:
            print(f"# compare: {s1}, {s2}")
        if self._is_compared(s1, s2):
            return self._get_compared_result(s1, s2)

        if len(s1) == 0 and len(s2) == 0:
            return Result.EQUAL
        elif len(s1) == 0:
            return Result.RIGHT_IS_HEAVIER
        elif len(s2) == 0:
            return Result.LEFT_IS_HEAVIER
        self._compare_count += 1
        print(len(s1), len(s2), *s1, *s2, flush=True)
        result = input()
        match result:
            case ">":
                ret = Result.LEFT_IS_HEAVIER
            case "<":
                ret = Result.RIGHT_IS_HEAVIER
            case "=":
                ret = Result.EQUAL
            case _:
                assert 0
        self._record_result(s1, s2, ret)
        if DEBUG:
            print(f"# compare result: {ret}")
        return ret

    def set_group(self, idx: int, d: int):
        """idx番目のアイテムをd番目の集合に加える"""
        assert d < self.d, f'given "d": {d}'
        assert idx < self.n, f'given "idx": {idx}'
        if self._groups[idx] != self.not_used:
            self._weight_sets[ self._groups[idx] ].remove(idx)
        self._weight_sets[d].append(idx)
        self._groups[idx] = d
    
    def get_kth_group(self, d: int):
        """d番目の集合に加えられているアイテム番号を取得する"""
        assert self.d, f'given "d": {d}'
        return deepcopy(self._weight_sets[d])
    
    def get_group(self, idx):
        return self._groups[idx]

    def answer(self):
        # 足りていない分適当に質問する
        for _ in range(self.q - self._compare_count):
            print(1, 1, 1, 2, flush=True)

        for i in range(self.n):
            # もし、割り当てていないアイテムが残っていたら0番目の集合に割り当てさせる
            if self._groups[i] == self.not_used:
                self._groups[i] = 0
        print(*self._groups)

class LargeQSolver(SolverTemplate):
    def __init__(self, n, d, q):
        self.debug_print(f"selected LargeQSolver")
        super().__init__(n, d, q)
    
    def sort(self, target):
        def _compare(a,b):
            result = self.compare([a], [b])
            return result != Result.LEFT_IS_HEAVIER
        return insertion_sort(target, _compare)
        
    def solve(self):
        target = [i for i in range(self.n)]
        result = self.sort(target)
        self.allocate(result)
        self.answer()
    
    def allocate(self, sort_result: List[int]):
        def is_ok(a,b):
            if not self.can_compare():
                # 比較できないときは一番後ろにpushしたいので常にFalseを返す
                return False
            result = self.compare(self.get_kth_group(a), self.get_kth_group(b))
            if result == Result.RIGHT_IS_HEAVIER:
                return True
            else:
                return False
        target = sort_result[::] # 後でソートの結果は使うのでdeepcopyする

        # 最初のd回はそのまま順番に割り当てる
        for i in range(self.d):
            self.set_group(target.pop(), i%self.d)

        # d個の集合を軽い順に並べた配列
        weight_set_order = [self.d - 1 - i for i in range(self.d)]

        while target: # 割り当てるべき数が残っている限り続ける
            set_num = weight_set_order.pop(0)
            self.set_group(target.pop(), set_num)

            # 更新したset_numを何番目にinsertすべきか二分探索で探す
            insert_index = bisect(weight_set_order, set_num, is_ok)

            # 大小関係を保つため、途中にinsertする
            weight_set_order.insert(insert_index, set_num)

        self.debug_print(f"rest of compare count: {self.q - self.compare_count}")

        # S = (s1, s2, ..., sa), T = (t1, t2, ..., tb) とする
        # 集合Sの重さの和をΣSと書く
        # (1) ΣS - ΣSsub + ΣTsub < ΣT - ΣTsub + ΣSsub
        # (2) ΣSsub < ΣTsub
        # 上の2つの条件を満たすSの部分集合SsubとTの部分集合Tsubを見つけて
        # 以下の操作をすればスコアがよくなるはず
        # S → S - Ssub + Tsub
        # T → T - Tsub + Ssub
        # 比較ができる間行える山登り法みたいなかんじ
        while self.can_compare():
            swapped = False
            for i in range(len(weight_set_order)-1):
                ssub_idx = weight_set_order[i]
                gs = self.get_kth_group(ssub_idx)
                for ssub in gs:
                    # xより1つ大きいやつは何番目にあるか？
                    idx = sort_result.index(ssub)
                    if idx == len(sort_result) - 1:
                        continue
                    tsub = sort_result[idx+1]

                    tsub_idx = self.get_group(tsub)
                    gt = self.get_kth_group(tsub_idx)

                    if ssub_idx == tsub_idx:
                        continue
                    result = self.compare(gs, gt)
                    if result != Result.RIGHT_IS_HEAVIER:
                        continue

                    # 交換可能か調べる
                    gs2 = deepcopy(gs)
                    gt2 = deepcopy(gt)

                    gs2.remove(ssub)
                    gs2.append(tsub)

                    gt2.remove(tsub)
                    gt2.append(ssub)

                    # 交換した後の時点でgtの方がまだ大きければ交換可能
                    result = self.compare(gs2, gt2)
                    if result != Result.RIGHT_IS_HEAVIER:
                        continue

                    swapped = True
                    self.set_group(ssub, tsub_idx)
                    self.set_group(tsub, ssub_idx)
                    break

                if swapped:
                    break

            if not swapped:
                break
        self.debug_print(f"rest of compare count: {self.q - self.compare_count}")
        self.solve2(sort_result)

    def solve2(self, sort_result: List[int]):
        def compare(a,b):
            result = self.compare(self.get_kth_group(a), self.get_kth_group(b))
            return result != Result.LEFT_IS_HEAVIER

        def compare_by_weight(a,b):
            nonlocal sort_result
            return sort_result.index(a) < sort_result.index(b)

        def cmp(a,b):
            r = self.compare(a,b)
            return r != Result.LEFT_IS_HEAVIER
        
        def make_random():
            if random.randint(0, 1):
                while 1:
                    r1 = random.randint(0, max(1, (sorted_list[fr].element_length-1)//2))
                    r2 = random.randint(0, max(1, (sorted_list[fr].element_length-1)//2))
                    if r1 == r2:
                        continue
                    break
                
                f, trade1 = sorted_list[fr].sum_two_elements(r1, r2)
                if not f:
                    return False, 0, 0
                idx = sorted_list[to].bisect(trade1)
                if sorted_list[to].element_length-1 <= idx:
                    return False, 0, 0
                trade2 = sorted_list[to].get_kth_element(idx+1)
            else:
                while 1:
                    r1 = random.randint(0, max(1, (sorted_list[to].element_length-1)//2))
                    r2 = random.randint(0, max(1, (sorted_list[to].element_length-1)//2))
                    if r1 == r2:
                        continue
                    break
                f, trade2 = sorted_list[to].sum_two_elements(r1, r2)
                if not f:
                    return False, 0, 0
                idx = sorted_list[fr].bisect(trade2)
                if idx == 0:
                    return False, 0, 0
                trade1 = sorted_list[fr].get_kth_element(idx-1)
            return True, trade1, trade2
        
        sorted_group_list = [i for i in range(self.d)]
        sorted_group_list = insertion_sort(sorted_group_list, compare)
        sorted_list: List[SortedSet] = list()
        for idx in range(self.d):
            s = self.get_kth_group(idx)
            s = quick_sort(s, compare_by_weight)
            ss = SortedSet(s, cmp)
            sorted_list.append(ss)

        while self.can_compare():
            while 1:
                fr: int = sorted_group_list[0]
                to: int = sorted_group_list[-1]
                g1 = self.get_kth_group(fr)
                g2 = self.get_kth_group(to)
                if len(g2) == 1:
                    sorted_group_list.pop()
                    continue
                break

            while 1:
                if not self.can_compare():
                    break
                # 交換可能か調べる
                f, trade1, trade2 = make_random()
                if not f:
                    continue
                gs1 = list( (set(g1) - set(trade1)) | set(trade2) )
                gs2 = list( (set(g2) - set(trade2)) | set(trade1) )

                # 交換した後の時点でg2の方がまだ大きければ交換可能
                result = self.compare(gs1, gs2)
                if result not in [Result.RIGHT_IS_HEAVIER, Result.EQUAL]:
                    continue
                self.debug_print(f"gs1 gs2 compare: {result}")
                r = self.compare(trade1, trade2)
                self.debug_print(f"trade1 trade2 compare: {r}")

                for x in trade2:
                    self.set_group(x, fr)
                    sorted_list[to].erase(x)
                    sorted_list[fr].add(x)
                for x in trade1:
                    self.set_group(x, to)
                    sorted_list[fr].erase(x)
                    sorted_list[to].add(x)
                
                self.debug_print("swapped!")
                
                self.debug_print(f"trade: {trade1} {trade2}")
                self.debug_print(f"{sorted_group_list}")
                break

            sorted_group_list.pop(0)
            sorted_group_list.pop(-1)

            idx = bisect(sorted_group_list, fr, compare)
            sorted_group_list.insert(idx, fr)
            idx = bisect(sorted_group_list, to, compare)
            sorted_group_list.insert(idx, to)

        self.debug_print(f"rest of compare count: {self.q - self.compare_count}")

class SmallQSolver(SolverTemplate):
    def __init__(self, n, d, q):
        self.debug_print(f"selected SmallQSolver")
        super().__init__(n, d, q)
        
    def solve(self):
        def debug_output():
            ans = [0 for i in range(self.n)]
            for i,l in enumerate(groups):
                for x in l:
                    ans[x] = i
            s = " ".join(list(map(str, ans)))
            print(f"#c {s}")
        
        # とりあえず順番に割り当てる
        groups = [[] for i in range(self.d)]
        for i in range(self.n):
            groups[i%self.d].append(i)

        while self.can_compare():
            for i in range(self.d-1):
                for j in range(i+1, self.d):
                    s1 = deepcopy(groups[i])
                    s2 = deepcopy(groups[j])
                    result = self.compare(s1, s2)
                    if result == Result.LEFT_IS_HEAVIER:
                        s1, s2 = s2, s1
                    elif result == Result.EQUAL:
                        continue
                    elif result == Result.CANNOT_COMPARE:
                        break
                    random.shuffle(s1)
                    random.shuffle(s2)

                    #それぞれ2つに分ける
                    s11 = list()
                    s12 = list()
                    for k,x in enumerate(s1):
                        if k%2 == 0:
                            s11.append(x)
                        else:
                            s12.append(x)

                    #それぞれ2つに分ける
                    s21 = list()
                    s22 = list()
                    for k,x in enumerate(s2):
                        if (k+1)%2 == 0:
                            s21.append(x)
                        else:
                            s22.append(x)
                    
                    t1 = s11 + s21
                    t2 = s12 + s22

                    # t1とs1, s2を比べて s1 < t1 < s2になっていれば交換成立
                    seki_t1 = set(t1) - set(s1)
                    seki_s1 = set(s1) - set(t1)
                    result = self.compare(list(seki_t1), list(seki_s1))
                    if result != Result.LEFT_IS_HEAVIER:
                        continue
                    seki_t1 = set(t1) - set(s2)
                    seki_s2 = set(s2) - set(t1)
                    result = self.compare(list(seki_t1), list(seki_s2))
                    if result != Result.RIGHT_IS_HEAVIER:
                        continue
                    groups[i] = deepcopy(t1)
                    groups[j] = deepcopy(t2)

                    debug_output()

        for i,l in enumerate(groups):
            for x in l:
                self.set_group(x, i)
        self.answer()

class TestSolver(SolverTemplate):
    def __init__(self, n, d, q):
        self.debug_print(f"selected SmallQSolver")
        super().__init__(n, d, q)
        
    def solve(self):
        def debug_output():
            ans = [0 for i in range(self.n)]
            for i,l in enumerate(groups):
                for x in l:
                    ans[x] = i
            s = " ".join(list(map(str, ans)))
            print(f"#c {s}")
        
        # とりあえず順番に割り当てる
        groups = [[] for i in range(self.d)]
        for i in range(self.n):
            groups[i%self.d].append(i)

        swap_count = 0
        while self.can_compare():
            for i in range(self.d-1):
                for j in range(i+1, self.d):
                    s1 = deepcopy(groups[i])
                    s2 = deepcopy(groups[j])
                    result = self.compare(s1, s2)
                    if result == Result.LEFT_IS_HEAVIER:
                        s1, s2 = s2, s1
                    elif result == Result.EQUAL:
                        continue
                    elif result == Result.CANNOT_COMPARE:
                        break

                    # 1個交換する
                    minus1 = random.randint(0, len(s1)-1)
                    minus2 = random.randint(0, len(s2)-1)
                    t1 = deepcopy(s1)
                    t2 = deepcopy(s2)
                    p1 = t1.pop(minus1)
                    p2 = t2.pop(minus2)
                    t1 += [p2]
                    t2 += [p1]

                    # t1とs1, s2を比べて s1 < t1 < s2になっていれば交換成立
                    seki_t1 = set(t1) - set(s1)
                    seki_s1 = set(s1) - set(t1)
                    result = self.compare(list(seki_t1), list(seki_s1))
                    if result != Result.LEFT_IS_HEAVIER:
                        continue
                    seki_t1 = set(t1) - set(s2)
                    seki_s2 = set(s2) - set(t1)
                    result = self.compare(list(seki_t1), list(seki_s2))
                    if result != Result.RIGHT_IS_HEAVIER:
                        continue
                    groups[i] = deepcopy(t1)
                    groups[j] = deepcopy(t2)

                    debug_output()
                    swap_count += 1

        for i,l in enumerate(groups):
            for x in l:
                self.set_group(x, i)
        self.debug_print(f"swap count: {swap_count}")
        self.answer()

solver = SolverManager()
solver.solve()
