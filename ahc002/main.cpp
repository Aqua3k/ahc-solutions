#include <string>
#include <iostream>
#include <vector>
#include <algorithm>
#include <time.h>
#include <iterator>
#include <stdlib.h>
#include <random>

using namespace std;
typedef long long int ll;

#define rep(i,a,b) for(int i=(a);i<(b);++i)

vector<vector<int>> t;
vector<vector<int>> p;
vector<int> out;
vector<int> arr;
vector<int> use(2510, 0);
vector<vector<int>> lis = {
    {0, 1},
    {0, -1},
    {1, 0},
    {-1, 0},
};

int len = 0;
int si, sj;
clock_t t0;
int best = -1;
int ans = 0;
clock_t TIME_LIMIT = 1950000;
int ans_len = 0;
int stop = 0;
int flg2 = 0;
// random_device seed_gen;

void output( void )
{
    
    rep(i, 0, out.size()){
        if(out[i] == 0){
            cout<<"R";
        }
        else if(out[i] == 1){
            cout<<"L";
        }
        else if(out[i] == 2){
            cout<<"D";
        }
        else if(out[i] == 3){
            cout<<"U";
        }
    }
    cout<<"\n";
    exit(0);
}

void DFS(int i, int j)
{
    if(ans > best){
        best = ans;
        int tmp = out.size();

        rep(k,0,tmp){
            out.pop_back();
        }
        
        rep(x, 0, arr.size()){
            out.push_back(arr[x]);
        }
    }
    
    
    if(clock() - t0 > TIME_LIMIT){
        output();
    }
    vector<int> L = {0,2,1,3};
    
    /*
    mt19937 get_rand_mt;
    shuffle(L.begin(), L.end(), get_rand_mt);
    */
    int flg = 0;
    rep(h,0,4){
        int ii = i + lis[L[h]][0];
        int jj = j + lis[L[h]][1];

        if ((0 <= ii) && (ii < 50) && (0 <= jj) && (jj < 50) && (use[t[ii][jj]] == 0)){
            flg++;
            ans += p[ii][jj];
            use[t[ii][jj]] = 1;
            arr.push_back(L[h]);
            
            DFS(ii,jj);
            
            ans -= p[ii][jj];
            use[t[ii][jj]] = 0;
            arr.pop_back();
            if(stop >= 1){
                stop--;
                return;
            }
            
        }
    }
    if((flg == 0) && (stop == 0)){
        if(arr.size() >= 10){
            stop = 2;
        }

    }
}


int main(void)
{
    t0 = clock();
    cin>>si;
    cin>>sj;
    t.resize(50);
    rep(i,0,50){
        t[i].resize(50);
        rep(j,0,50){
            cin>>t[i][j];
        }
    }
    p.resize(50);
    rep(i,0,50){
        p[i].resize(50);
        rep(j,0,50){
            cin>>p[i][j];
        }
    }
    use[t[si][sj]] = 1;

    DFS(si,sj);

}
