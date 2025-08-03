import sys
import random
from heapq import heappush, heappop, heapify
import copy

################################################
# 定数
QUERY_NUM = 1000 # クエリの数
LOCAL_TEST = 0   # ローカルテストするかどうか 0:テストしない 1:テストする
FILE_NUMBER = 0  # ローカルに保存してある入力ファイルの数
OUTPUT_ANS = 1
INIT_GRAPH_WEIGHT = 4000
SEPARATE_NUM = 3
################################################
# ローカルテスト用の関数

# テストデータ読み込み
def file_read():
    path = "C:\\work\\ahc003\\in\\"
    path += "0"*(4-len(str(FILE_NUMBER))) + str(FILE_NUMBER) + ".txt"
    f = open(path)
    with open(path) as f:
        h, v, z = [], [], []

        for i,x in enumerate(f):
            if i < 30:
                h.append(list(map(int,x.split())))
            elif i < 59:
                v.append(list(map(int,x.split())))
            else:
                p = list(map(float,x.split()))
                for j in range(5):
                    p[j] = int(p[j])
                z.append(p)
    return h,v,z

# 得点計算
def compute_path_length(ans):
    p = 0
    x,y = L[0], L[1]
    for string in ans:
        if string == "U":
            p += v[x-1][y]
            x -= 1
        elif string == "D":
            p += v[x][y]
            x += 1
        elif string == "R":
            p += h[x][y]
            y += 1
        elif string == "L":
            p += h[x][y-1]
            y -= 1
        else:
            print("Error in compute_path_length() function.")
            exit()
    return p

################################################
# 本計算用の関数

#-----------------------------------
# グラフ関係

# 座標変換
def conv(x,y): return x*30+y
def inv(x): return x//30, x%30

# グラフ(隣接リスト)の初期化
def init_graph():
    for i in range(30):
        for j in range(30):
            if i+1 < 30:
                Graph[conv(i,j)].add(((0, i, j), conv(i+1,j)))
                Graph[conv(i+1,j)].add(((0, i, j), conv(i,j)))
            if j+1 < 30:
                Graph[conv(i,j)].add(((1, i, j), conv(i,j+1)))
                Graph[conv(i,j+1)].add(((1, i, j), conv(i,j)))
    return

# dijkstra内で使用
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

# 復元可能なダイクストラ
def dijkstra(s, t, links, n):
    heap = [(V[ l[0][1]//(-(-30//SEPARATE_NUM)) ][ l[0][2] ], l[1], s) if l[0][0] == 0 else (H[ l[0][1] ][ l[0][2]//(-(-30//SEPARATE_NUM)) ], l[1], s) for l in links[s]]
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
        for tup, node2 in links[node]:
            cost2 = V[ tup[1]//(-(-30//SEPARATE_NUM)) ][ tup[2] ] if tup[0] == 0 else H[ tup[1] ][ tup[2]//(-(-30//SEPARATE_NUM)) ]
            if node2 not in visited:
                heappush(heap, (cost + cost2, node2, node))
    return float('inf'), None


#-----------------------------------
# 解法のまとまり

# 貪欲に最短距離を選ぶ
def greedy():
    si,sj,ti,tj = L[:4]
    ans = []
    if si > ti:
        ans += list("U"*(si-ti))
    else:
        ans += list("D"*(ti-si))
    
    if sj > tj:
        ans += list("L"*(sj-tj))
    else:
        ans += list("R"*(tj-sj))
    return ans

# dijkstraを使った最短経路の計算
def serch_path():
    si,sj,ti,tj = L[:4]
    fr = conv(si, sj)
    to = conv(ti, tj)

    cost, path = dijkstra(fr, to, Graph, 30*30)

    ret = []
    x, y = si, sj
    for coo in path[1:]:
        next_x, next_y = inv(coo)
        if conv(x,y) - coo == 30: ret.append("U")
        elif conv(x,y) - coo == -30: ret.append("D")
        elif conv(x,y) - coo == 1: ret.append("L")
        elif conv(x,y) - coo == -1: ret.append("R")
        else:
            print("Error in serch_path() function.")
            exit()
        x, y = next_x, next_y
    
    return ret

def count(ans):
    aV = [[0 for j in range(30)] for i in range(30)]
    aH = [[0 for j in range(30)] for i in range(30)]
    si, sj = L[0], L[1]

    for x in ans:
        if x == "U":
            aH[si//(-(-30//SEPARATE_NUM))][sj] += 1
            si -= 1
        elif x == "D":
            aH[si//(-(-30//SEPARATE_NUM))][sj] += 1
            si += 1
        elif x == "R":
            aV[si][sj//(-(-30//SEPARATE_NUM))] += 1
            sj += 1
        elif x == "L":
            aV[si][sj//(-(-30//SEPARATE_NUM))] += 1
            sj -= 1
        else:
            print("Error in count() function.")
            exit()

    return aH, aV

def distance(): return abs(L[2]-L[0]) + abs(L[3]-L[1])


################################################
# main処理

if LOCAL_TEST:
    score = 0
    h,v,z = file_read()

Graph = [set([]) for i in range(30*30)]

H = [[INIT_GRAPH_WEIGHT for j in range(SEPARATE_NUM)] for i in range(30)]
V = [[INIT_GRAPH_WEIGHT for j in range(30)] for i in range(SEPARATE_NUM)]

init_graph()

flag = False
for NOW in range(QUERY_NUM):

    # input
    if LOCAL_TEST:
        L = z[NOW]
    else:
        L = list(map(int,input().split()))
    
    # ここに解法を書く
    if NOW < 80:
        ans = greedy()
    else:
        ans = serch_path()

    # 答えを出力
    if OUTPUT_ANS:
        print("".join(ans), flush = True)
    

    # 結果(実際のパスの長さ)を受け取る
    if LOCAL_TEST:
        b = compute_path_length(ans)
        score = score*0.998 + L[4]/b
        p = int(b*L[-1])
    else:
        p = int(input())
    dis = distance()

    # パスの情報を追加
    array_H, array_V = count(ans)
    ave = p/dis

    # HとV値の更新
    for i in range(SEPARATE_NUM):
        for j in range(30):
            V[i][j] = (V[i][j] + ave*(array_H[i][j]/dis))/(1 + (array_H[i][j]/dis))

    for i in range(30):
        for j in range(SEPARATE_NUM):
            H[i][j] = (H[i][j] + ave*(array_V[i][j]/dis))/(1 + (array_V[i][j]/dis))

    
    if NOW == -1:
        for i in range(30):
            for j in range(SEPARATE_NUM):
                if H[i][j] > INIT_GRAPH_WEIGHT:
                    H[i][j] = INIT_GRAPH_WEIGHT + 5*(H[i][j] - INIT_GRAPH_WEIGHT)
        for i in range(SEPARATE_NUM):
            for j in range(30):
                if V[i][j] > INIT_GRAPH_WEIGHT:
                    V[i][j] = INIT_GRAPH_WEIGHT + 5*(V[i][j] - INIT_GRAPH_WEIGHT)
    


if LOCAL_TEST:
    # スコアの表示
    print(round(2312311 * score))
    
    #exit()
    print()
    #print h
    out_h = [[0 for j in range(29)] for i in range(30)]
    for i in range(30):
        for j in range(29):
            out_h[i][j] = int(H[i][j//(-(-30//SEPARATE_NUM))])
    for i in range(30):
        print(*out_h[i])
    #print w
    out_v = [[0 for j in range(30)] for i in range(29)]
    for i in range(29):
        for j in range(30):
            out_v[i][j] = int(V[i//(-(-30//SEPARATE_NUM))][j])
    for i in range(29):
        print(*out_v[i])
    