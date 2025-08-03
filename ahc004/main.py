from collections import deque
import bisect
import math
from decimal import Decimal
import heapq
import sys
sys.setrecursionlimit(10**9)


n,m = map(int,input().split())
s = [list(input()) for i in range(m)]
t = [[0,0] for i in range(m)]

use = [0]*20
for i,x in enumerate(s):
    t[i][0] = len(x)
    t[i][1] = x

t.sort(key= lambda val : val[0], reverse=True)
out = [["." for i in range(n)] for j in range(n)]
wordSet = set([])

def addWordSet(wordArray):
    for i in range(n-1):
        for j in range(i+1, n):
            word = "".join(wordArray[i:j])
            if word in wordSet: continue
            wordSet.add(word)

for leng, word in t: # 400 ~ 800回
    if "".join(word) in wordSet: continue
    for i in range(n): # ~20回
        if n - use[i] >= leng: # まだスペースがある
            for j in range(leng): # 2 ~ 12回
                out[i][use[i] + j] = word[j]
            use[i] += leng
            addWordSet(out[i])
            break

for i in range(n):
    print("".join(out[i]))
