####################################################################
# import

import time
import random
import copy

####################################################################
# 定数宣言
# pythonには定数なんてないけど

DEBUG = False
DEBUG_MODE = 1
NAPIER_NUMBER = 2.7182818459
if DEBUG:
    TIME_LIMIT = 20
else:
    TIME_LIMIT = 4.7

if DEBUG and DEBUG_MODE == 2:
    import hedder
    path = hedder.path
    path_out = hedder.path_out
    TIME_LIMIT = hedder.TIME_LIMIT
else:
    path = r"C:\work\input.txt"
    path_out = r"C:\work\output.txt"

####################################################################
# 関数宣言

# 実際の面積s, 請求面積r の四角形の得点を返す
def point(s,r):
    return ( 1 - min(s,r)/max(s,r) )**2

# 四角形情報arr の配列の得点を計算する
def score(arr):
    s = 0
    for i in range(n):
        x = arr[i][2] - arr[i][0]
        y = arr[i][3] - arr[i][1]
        s += 10**9 * ( 1 - point(x*y, z[i][2]) )
        
    return int((s+0.5)/n)

# i番目の四角形の左右それぞれに一番近い四角形or壁までの距離left, right を返す
def next_square_hol(i):
    
    migi   = 2*10**4
    hidari = -10
    for j in range(n):
        if i == j:
            pass
        else:
            if c[i][1] > c[j][3] or c[i][3] < c[j][1] :
                pass
            else:
                if c[j][2] < c[i][0]:
                    hidari = max(hidari, c[j][2])
                elif c[i][2] < c[j][0]:
                    migi = min(migi, c[j][0])
            
        if migi == 2*10**4:
            right = 10**4 - c[i][2]
        else:
            right = max(0, migi - c[i][2] - 1)
        
        if hidari == -10:
            left = c[i][0]
        else:
            left = max(0, c[i][0] - hidari - 1)
    
    return left, right

# i番目の四角形の上下それぞれに一番近い四角形or壁までの距離low, up を返す
def next_square_var(i):
    
    sita = 2*10**4
    ue   = -10
    for j in range(n):
        if i == j:
            pass
        else:
            if c[i][0] > c[j][2] or c[i][2] < c[j][0] :
                pass
            else:
                if c[j][3] < c[i][1]:
                    ue = max(ue, c[j][3])
                elif c[i][3] < c[j][1]:
                    sita = min(sita, c[j][1])
            
        if sita == 2*10**4:
            up = 10**4 - c[i][3]
        else:
            up = max(0, sita - c[i][3] - 1)
        
        if ue == -10:
            low = c[i][1]
        else:
            low = max(0, c[i][1] - ue - 1)
    
    return low, up
    
# i番目の四角形を左右へMだけ(無理なら可能なところまで)広げる
def extend_hol(i, M):
    
    left, right = next_square_hol(i)

    x = abs(c[i][2] - c[i][0])
    y = abs(c[i][3] - c[i][1])
    
    
    k = 0
    while 0 <= c[i][0] - 1 and k < left:
        if k > M:
            break
        if (x + k)*y < z[i][2]:
            c[i][0] -= 1
        else:
            break

        k += 1

    # 右に広げる
    x = abs(c[i][2] - c[i][0])
    y = abs(c[i][3] - c[i][1])

    k = 0
    while c[i][2] + 1 <= 10000 and k < right:
        if k > M:
            break
            
        if (x + k)*y < z[i][2]:
            c[i][2] += 1
        else:
            break

        k += 1

# i番目の四角形を上下へMだけ(無理なら可能なところまで)広げる
def extend_ver(i, M):
    
    low, up = next_square_var(i)
    
    x = abs(c[i][2] - c[i][0])
    y = abs(c[i][3] - c[i][1])

    k = 0
    while 0 <= c[i][1] - 1 and k < low:
        if k > M:
            break
        if x*(y + k) < z[i][2]:
            c[i][1] -= 1
        else:
            break

        k += 1

    # 下に広げる
    x = abs(c[i][2] - c[i][0])
    y = abs(c[i][3] - c[i][1])

    k = 0
    while c[i][3] + 1 <= 10000 and k < up:
        if k > M:
            break
            
        if x*(y + k) < z[i][2]:
            c[i][3] += 1
        else:
            break

        k += 1


# i番目の四角形を上方向へ可能なところまで平行移動する
def move_ver_upper(i):
    low, up = next_square_var(i)
                
    # 上に移動する
    k = 0
    while 0 <= c[i][1] - 1 and k < low:
        if z[i][1] >= c[i][3] - 1:
            break
        else:
            c[i][1] -= 1
            c[i][3] -= 1
        k += 1

    

# i番目の四角形を下方向へ可能なところまで平行移動する
def move_ver_lower(i):
    low, up = next_square_var(i)
                
    # 下に移動する

    k = 0
    while c[i][3] + 1 <= 10000 and k < up:
        if c[i][1] + 1 >= z[i][1]:
            break
        else:
            c[i][1] += 1
            c[i][3] += 1
        k += 1
    
def move_hol_upper(i):
    left, right = next_square_hol(i)

    # 左に移動する
    
    k = 0
    while 0 <= c[i][0] - 1 and k < left:
        if z[i][0] >= c[i][2] - 1:
            break
        else:
            c[i][0] -= 1
            c[i][2] -= 1
        k += 1


def move_hol_lower(i):
    left, right = next_square_hol(i)

    # 右に移動する
    
    k = 0
    while c[i][2] + 1 <= 10000 and k < right:
        if c[i][0] + 1 >= z[i][0]:
            break
        else:
            c[i][0] += 1
            c[i][2] += 1
        k += 1

# 形を整える　左右を伸ばして上下を短くする
def reshape_hol(i,left,right,lower,upper, M):
    
    x = abs(c[i][0] - c[i][2])
    y = abs(c[i][1] - c[i][3])

    left = min(left, M)
    right = min(right, M)
            
    yy = -(-z[i][2]//(x + left + right))
            
    dif = y - yy

    if dif > y + 1:
        pass
    else:
        k = 0
                
        c[i][0] -= left
        c[i][2] += right

        while k < dif:
            if c[i][1] + 1 <= z[i][1]:
                c[i][1] += 1
            else:
                break
            k += 1

        while k < dif:
            if z[i][1] < c[i][3] - 1:
                c[i][3] -= 1
            else:
                break
            k += 1

# 形を整える　上下を伸ばして左右を短くする
def reshape_var(i,left,right,lower,upper, M):

    x = abs(c[i][0] - c[i][2])
    y = abs(c[i][1] - c[i][3])
    
    lower = min(lower, M)
    upper = min(upper, M)

    xx = -(-z[i][2]//(y + upper + lower))
            
    dif = x - xx
            
    if dif > x + 1:
        pass
    else:
        c[i][1] -= lower
        c[i][3] += upper

        k = 0
        while k < dif:
            if c[i][0] + 1 <= z[i][0]:
                c[i][0] += 1
            else:
                break
            k += 1

        while k < dif:
            if z[i][0] < c[i][2] - 1:
                c[i][2] -= 1
            else:
                break
            k += 1

# 上下左右に形を広げる
def reshape(i, M):
    flg = False

    left, right  = next_square_hol(i)
    lower, upper = next_square_var(i)
    
    ran = random.randint(0,1)

    if ran == 1:
        # 上下どちらかあたっている場合
        if upper == 0 or lower == 0:
            flg = True
            if max(left, right) >= 1:
                reshape_hol(i,left,right,lower,upper, M)
                
        
        # 左右どちらかあたっている場合
        if ( left == 0 or right == 0 ) and (not flg):
            flg = True
            if max(upper, lower) >= 1:
                reshape_var(i,left,right,lower,upper, M)
    else:
        # 左右どちらかあたっている場合
        if left == 0 or right == 0:
            flg = True
            if max(upper, lower) >= 1:
                reshape_var(i,left,right,lower,upper, M)

        # 上下どちらかあたっている場合
        if ( upper == 0 or lower == 0 ) and (not flg):
            flg = True
            if max(left, right) >= 1:
                reshape_hol(i,left,right,lower,upper, M)
            
    return flg       

# 四角形を移動させて拡張, 整形する
def extend_and_move_square(rep):
    
    if rep%4 == 0:
        # 上
        d = sorted(c, key=lambda x: x[3])
        for _1,_2,_3,_4,i in d:
            if add_square[i] == 1:
                extend_hol(i, 100)
                extend_ver(i, 100)
                move_ver_upper(i)

    elif rep%4 == 1:
        # 下
        d = sorted(c, key=lambda x: x[1], reverse=True)
        for _1,_2,_3,_4,i in d:
            if add_square[i] == 1:
                extend_hol(i, 100)
                extend_ver(i, 100)
                move_ver_lower(i)

    elif rep%4 == 2:
        # 右
        d = sorted(c, key=lambda x: x[2], reverse=True)
        for _1,_2,_3,_4,i in d:
            if add_square[i] == 1:
                extend_hol(i, 100)
                extend_ver(i, 100)
                move_hol_upper(i)

    else:
        # 左
        d = sorted(c, key=lambda x: x[0])
        for _1,_2,_3,_4,i in d:
            if add_square[i] == 1:
                extend_hol(i, 100)
                extend_ver(i, 100)
                move_hol_lower(i)
    
    ran = random.randint(0,1)
    if ran == 0:
        for i in range(n):
            if add_square[i] == 1:
                extend_hol(i, 100)
                extend_ver(i, 100)
    else:
        for _1,_2,_3,_4,i in d:
            if add_square[i] == 1:
                extend_ver(i, 100)
                extend_hol(i, 100)
    
    if 2 <= time.time() - t0:
        for _1,_2,_3,_4,i in d:
            if add_square[i] == 1:
                M = random.randint(0, 5000)
                p = reshape(i, M)

        
        for _1,_2,_3,_4,i in d:
            if add_square[i] == 1:
                extend_hol(i, 500)
                extend_ver(i, 500)

    rep += 1
    #return rep

# 四角形の情報を初期化
# 自明に重ならないところまで四角形を広げる
def init_square(i):
    
    d = float("Inf")
    for j in range(n):
        if i == j:
            pass
        else:
            dis = max(abs(z[i][0] - z[j][0]), abs(z[i][1] - z[j][1]))
            d = min(d, dis)
                
    x,y,r = z[i][0], z[i][1], z[i][2]

    x_u = max(0, x - d//2 + 1)
    y_u = max(0, y - d//2 + 1)
    
    x_l = min(10000, x + d//2 - 1)
    y_l = min(10000, y + d//2 - 1)
    
    if (x_l - x_u)*(y_l - y_u) > r:
        p = int(pow(r,0.5))
        r = p//2
        
        x_ua = 0
        y_ua = 0
        x_la = 0
        y_la = 0
        if x - r < 0:
            x_ua = r - x
        if y - r < 0:
            y_ua = r - y
            
        if 10000 < x + r:
            x_la = x + r - 10000
        if 10000 < y + r:
            y_la = y + r - 10000
        
        ret = [x - r + x_ua, y - r + y_ua, x + r - x_la, y + r - y_la, i]
            
    else:
        ret = [x_u, y_u, x_l, y_l, i]
    
    return ret

#四角形の情報を初期化(一番小さい状態)にする
def delete(i):
    c[i][0] = z[i][0]
    c[i][1] = z[i][1]
    c[i][2] = z[i][0] + 1
    c[i][3] = z[i][1] + 1

# arrの中の答えを出力する
def print_ans(arr):
    if not DEBUG:
        for x in arr:
            print(*x[:4])
        exit()
    else:
        for x in arr:
            print(*x[:4])
        output_file(c)
        
# 四角形の評価
def evaluation_function(i):
    x = abs(c[i][2] - c[i][0])
    y = abs(c[i][3] - c[i][1])
    s = x*y
    v = (point(s, z[i][2]) + 1)*(z[i][2]/MAX_S)**2
    return v

def evaluate_square():
    lis = [[0 for i in range(2)] for j in range(n)]

    for i in range(n):
        lis[i][0] = i
        lis[i][1] = evaluation_function(i)

    lis.sort(key= lambda val : val[1],reverse=True)

    return lis


# デバッグ時の入力用
def input_file():    
    
    with open(path) as f:
        t = f.readlines()
    
        p = [x.split() for x in t]
        n = int(p[0][0])
        z = []
        for x in p[1:]:
            z0 = int(x[0])
            z1 = int(x[1])
            z2 = int(x[2])
            z.append([z0,z1,z2])
    
    f.close()

    return n, z

def output_file(arr):
    with open(path_out, mode='w') as f:
        for x in arr:
            s = []
            for y in x[:4]:
                s.append(str(y))
            f.write(" ".join(s))
            f.write("\n")

    f.close()
    
    return

# タイマー
def timer():
    return time.time() - t0


####################################################################
# main処理

t0 = time.time()
if DEBUG:
    n,z = input_file()
else:
    n = int(input())
    z = [list(map(int,input().split())) for i in range(n)]

ss = 0
for _,__ , s in z:
    ss = max(ss, s)
MAX_S = ss

c = [[0 for i in range(4)] + [j] for j in range(n)]
for i in range(n):
    arr = init_square(i)
    for j,x in enumerate(arr):
        c[i][j] = x

while timer() < 0.4:
    ran = random.randint(0,1)
    if ran == 0:
        for i in range(n):
            extend_hol(i,100)
            extend_ver(i,100)
    else:
        for i in range(n):
            extend_ver(i,100)
            extend_hol(i,100)


add_square = [1]*n
rep = 0

lis = evaluate_square()

for i, _ in lis[:n//20]:
    add_square[i] = 0
    delete(i)

while timer() < 2:
    extend_and_move_square(rep)
    rep += 1

add_square = [1]*n

while timer() < TIME_LIMIT:
    extend_and_move_square(rep)
    rep += 1
    
print_ans(c)
