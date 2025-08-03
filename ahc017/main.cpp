#include <iostream>
#include <stdlib.h>
#include <stdio.h>
#include <algorithm>
#include <iomanip>
#include <vector>
#include <map>
#include <queue>
#include <stack>
#include <set>
#include <chrono>
#include <cmath>
#include <cassert>
#include <random>

using namespace std;

// clang-format off
/* accelration */
// 高速バイナリ生成
#pragma GCC target("avx")
#pragma GCC optimize("O3")
#pragma GCC optimize("unroll-loops")

using ll = long long;

#define TIME_LIMIT      (5.9)
#define DEBUG               0
#define NUM_OF_POINTS       4
#define PI  (3.141592653589793)


class Graph{

public:

    ll N,M;
    vector<ll> nodes[3010];
    vector<ll> weights[3010];
    vector<ll> edge_index[3010];
    Graph(ll n, ll m, ll edges[][3]){
        N = n;
        M = m;
        for (int32_t i=0; i<M; i++){
            ll u = edges[i][0];
            ll v = edges[i][1];
            ll w = edges[i][2];
            nodes[u].push_back(v);
            nodes[v].push_back(u);
            weights[u].push_back(w);
            weights[v].push_back(w);
            edge_index[u].push_back(i);
            edge_index[v].push_back(i);
        }
    }
    void dijkstra(ll start, ll *dist);
    bool both_ends_bfs(ll u, ll v);
    bool can_erase_edge(ll idx, ll u, ll v, ll w);
    void erase_edge(ll u, ll v, ll w);
    void add_edge(ll idx, ll u, ll v, ll w);
    vector<ll> revert_route(ll *dists, ll start, ll end);
};

void Graph::dijkstra(ll start, ll *dist){
    priority_queue <pair<ll,ll>, vector<pair<ll,ll>>, greater<pair<ll,ll>> > pq;
    for (int i=0;i<N;i++){
        dist[i] = 1<<30;
    }
    dist[start] = 0;
    pq.push(make_pair(dist[start], start));
    
    while (!pq.empty()){
        ll cur = pq.top().second;
        pq.pop();
        for (int i=0;i<weights[cur].size();i++){
            ll nxt = nodes[cur][i];
            if (dist[nxt] > dist[cur] + weights[cur][i]){
                dist[nxt] = dist[cur] + weights[cur][i];
                pq.push(make_pair(dist[nxt], nxt));
            }
        }
    }
}

bool Graph::both_ends_bfs(ll u, ll v){
    set<ll> use1;
    set<ll> use2;
    deque<ll> q1;
    deque<ll> q2;

    use1.insert(u);
    use2.insert(v);

    q1.push_back(u);
    q2.push_back(v);

    while (q1.size() >= 1 && q2.size() >= 1){
        ll x = q1.front();
        q1.pop_front();
        for (int32_t i=0; i<nodes[x].size(); i++){
            ll to = nodes[x][i];
            if (use2.count(to) != 0){
                return true;
            }
            if (use1.count(to) == 0){
                q1.push_back(to);
                use1.insert(to);
            }
        }
        ll y = q2.front();
        q2.pop_front();
        for (int32_t i=0; i<nodes[y].size(); i++){
            ll to = nodes[y][i];
            if (use1.count(to) != 0){
                return true;
            }
            if (use2.count(to) == 0){
                q2.push_back(to);
                use2.insert(to);
            }
        }
    }
    return false;
}

bool Graph::can_erase_edge(ll idx, ll u, ll v, ll w){

    erase_edge(u,v,w);
    bool ret = both_ends_bfs(u, v);
    add_edge(idx,u,v,w);
    return ret;
}

void Graph::erase_edge(ll u, ll v, ll w){
    ll idx1 = 1<<30;
    for (int32_t i=0; i<nodes[u].size(); i++){
        if (nodes[u][i] == v){
            idx1 = i;
            break;
        }
    }

    nodes[u].erase(nodes[u].begin() + idx1);
    weights[u].erase(weights[u].begin() + idx1);
    edge_index[u].erase(edge_index[u].begin() + idx1);

    ll idx2 = 1<<30;
    for (int32_t i=0; i<nodes[v].size(); i++){
        if (nodes[v][i] == u){
            idx2 = i;
            break;
        }
    }

    nodes[v].erase(nodes[v].begin() + idx2);
    weights[v].erase(weights[v].begin() + idx2);
    edge_index[v].erase(edge_index[v].begin() + idx2);
}

void Graph::add_edge(ll idx, ll u, ll v, ll w){
    nodes[u].push_back(v);
    nodes[v].push_back(u);

    weights[u].push_back(w);
    weights[v].push_back(w);

    edge_index[u].push_back(idx);
    edge_index[v].push_back(idx);
}

vector<ll> Graph::revert_route(ll *dists, ll start, ll end){
    vector<ll> edges;
    ll now = end;

    while (now != start){
        for (int32_t i=0; i<nodes[now].size(); i++){
            ll to = nodes[now][i];
            ll cost = weights[now][i];
            if (dists[to] == dists[now] - cost){
                edges.push_back(edge_index[now][i]);
                now = to;
                break;
            }
        }
    }
    return edges;
}

class Game{

public:
    clock_t  start_time;
    ll N, M, D, K;
    ll edges[3010][3];
    ll vertexs[1010][2];
    ll days_of_erase_edge[3010];
    vector<ll> searched_points;
    vector<Graph> graphs;
    ll evaluate_values[35];
    ll min_dists[35];
    ll sum_of_evaluate_value = 0;
    ll best_answer[3010];
    ll erased_num[35] = {0};
    
    Game(){
        start_time = clock();
        scanf("%lld %lld %lld %lld", &N, &M, &D, &K);
        for(int32_t i; i < M; i++){
            ll u, v, w;
            scanf("%lld %lld %lld", &u, &v, &w);
            u--;v--;
            edges[i][0] = u;
            edges[i][1] = v;
            edges[i][2] = w;
        }

        for(int32_t i; i < N; i++){
            ll x, y;
            scanf("%lld %lld", &x, &y);
            vertexs[i][0] = x;
            vertexs[i][1] = y;
        }
        for (int32_t i=0; i<D+1; i++){
            Graph g(N, M, edges);
            graphs.push_back(g);
        }

    }
    void search_points();
    ll get_dist(ll x1, ll y1, ll x2, ll y2);
    ll get_nearest_point(ll x, ll y);
    void make_initial_answer();
    void output_answer();
    ll evaluate_dist(ll day);
    void init_evaluate_value();
    bool is_timelimit();
    void save_best_score();
    void simulated_annealing(double T, double rate);
    void operate(ll day1, ll day2, ll edge1, ll edge2);
    void undo_operate(ll day1, ll day2, ll edge1, ll edge2);
    void allocate_edges();
    void operate2(vector<ll> erase_edges, vector<ll> days, ll day);
    void undo_operate2(vector<ll> erase_edges, vector<ll> days, ll day);
    void sa2();
    void get_random_point(ll* a, ll* b, ll edge_limit = 1<<30, ll dist_limit = 1<<30);
};

ll Game::get_dist(ll x1, ll y1, ll x2, ll y2){
    return (x1-x2)*(x1-x2) + (y1-y2)*(y1-y2);
}
ll Game::get_nearest_point(ll x, ll y){
    ll min_dist = 1<<30;
    ll ret = 0;
    for (int32_t i=0; i < N; i++){
        ll xp = vertexs[i][0];
        ll yp = vertexs[i][1];
        ll dist = get_dist(x, y, xp, yp);

        if (dist < min_dist){
            min_dist = dist;
            ret = i;
        }
    }
    return ret;
}

void Game::search_points(){

    ll diameter = 1000;
    ll center_of_cercle = 500;

    ll used[3010] = {0};

    searched_points.push_back(get_nearest_point(center_of_cercle, center_of_cercle));

    double piece = 2*PI/NUM_OF_POINTS;
    for (int32_t i=0; i<NUM_OF_POINTS; i++){
        ll x = center_of_cercle + center_of_cercle * cos(piece * i);
        ll y = center_of_cercle + center_of_cercle * sin(piece * i);
        searched_points.push_back(get_nearest_point(x, y));
    }
}

random_device rd;
mt19937 gen(rd());
 
int random(int low, int high)
{
    uniform_int_distribution<> dist(low, high);
    return dist(gen);
}

void Game::allocate_edges(){

    deque<ll> edge_idx;
    deque<ll> erase_day;
    for (int32_t i=0; i<M; i++){
        edge_idx.push_back(i);
        erase_day.push_back(i%D);
    }

    while (0 < edge_idx.size()){
        ll i = edge_idx.front();
        edge_idx.pop_front();
        ll day = erase_day.front();
        erase_day.pop_front();
        ll u,v,w;
        u = edges[i][0];
        v = edges[i][1];
        w = edges[i][2];
        if (erased_num[day] < K && graphs[day].can_erase_edge(i,u,v,w)){
            days_of_erase_edge[i] = day;
            graphs[day].erase_edge(u,v,w);
            erased_num[day]++;
        }
        else{
            ll r = random(0, D-1);
            edge_idx.push_back(i);
            erase_day.push_back(r);
        }
    }
    save_best_score();
}

void Game::operate2(vector<ll> erase_edges, vector<ll> days, ll day){

    for (int32_t i=0; i<erase_edges.size(); i++){
        // days[i]に消していた辺をdayに消すようにする
        ll idx = erase_edges[i];
        graphs[days[i]].add_edge(idx, edges[idx][0], edges[idx][1], edges[idx][2]);
        graphs[day].erase_edge(edges[idx][0], edges[idx][1], edges[idx][2]);
    }
}

void Game::undo_operate2(vector<ll> erase_edges, vector<ll> days, ll day){

    for (int32_t i=0; i<erase_edges.size(); i++){
        // dayに消していた辺をdays[i]に消すようにする
        ll idx = erase_edges[i];
        graphs[day].add_edge(idx, edges[idx][0], edges[idx][1], edges[idx][2]);
        graphs[days[i]].erase_edge(edges[idx][0], edges[idx][1], edges[idx][2]);
    }
}

void Game::get_random_point(ll* a, ll* b, ll edge_limit, ll dist_limit){
    *a = random(0, N-1);
    *b = *a;
    while (*a == *b || dist_limit * dist_limit < 
            get_dist( vertexs[*a][0], vertexs[*a][1], vertexs[*b][0], vertexs[*b][1] ) ){
        *b = random(0, N-1);
    }
    if (*b < *a){
        ll tmp = *a;
        *a = *b;
        *b = tmp;
    }
}

void Game::sa2(){
    init_evaluate_value();
    ll best_score = sum_of_evaluate_value;
    ll iteration = 0;
    ll swapped_num = 0;

    while (!(4.5 <  (double)(clock() - start_time) / CLOCKS_PER_SEC)){
        ll day = random(0, D-1);
        ll a, b;
        bool need_update[35] = {false};
        need_update[day] = true;
        ll update_value[35] = {0};
        get_random_point(&a, &b);

        ll dist[1010];
        graphs[D].dijkstra(a, dist);
        vector<ll> e = graphs[D].revert_route(dist, a, b);
        vector<ll> days;
        ll c = 0;
        for (int32_t i=0; i<e.size(); i++){
            days.push_back(days_of_erase_edge[e[i]]);
            if (days_of_erase_edge[e[i]] == day){c++;}
            need_update[days_of_erase_edge[e[i]]] = true;
        }
        if (K < erased_num[day] + e.size() - c){
            continue;
        }

        operate2(e, days, day);

        ll score_aft = best_score;
        for (int32_t i=0; i<D; i++){
            if (need_update[i]){
                ll score = evaluate_dist(i);
                update_value[i] = score;
                score_aft += score - evaluate_values[i];
            }
        }
        if (score_aft < best_score){
            swapped_num++;
            best_score = score_aft;
            for (int32_t i=0; i<e.size(); i++){
                erased_num[days[i]]--;
                days_of_erase_edge[e[i]] = day;
                erased_num[day]++;
            }
            for (int32_t i=0; i<D; i++){
                if (need_update[i]){
                    evaluate_values[i] = update_value[i];
                }
            }
        }
        else{
            undo_operate2(e, days, day);
        }
        iteration++;
    }
    //cout << iteration << " " << swapped_num << " " << best_score << endl;
    save_best_score();
}

void Game::make_initial_answer(){
    const ll REPEAT_NUM = 5000;

    ll dists[1010][1010];
    set<ll> use;

    for (int32_t i=0; i<M; i++){
        days_of_erase_edge[i] = i%D;
    }
    deque<ll> not_erased_edge;
    for (int32_t i=0; i<M; i++){
        not_erased_edge.push_back(i);
    }

    for (int32_t i=0; i<REPEAT_NUM; i++){
        ll a = random(0, N-1);
        ll b = a;
        while (a == b){
            b = random(0, N-1);
        }
        if (a < b){
            ll tmp = a;
            a = b;
            b = tmp;
        }
        ll dist[1010];
        graphs[D].dijkstra(a, dist);
        vector<ll> e = graphs[D].revert_route(dist, a, b);
        for (int32_t j=0; j<e.size(); j++){
            days_of_erase_edge[e[j]] = i%D;
        }
    }

    while (not_erased_edge.size()){
        ll idx = not_erased_edge.front();
        not_erased_edge.pop_front();
        ll day = days_of_erase_edge[idx];

        ll u,v,w;
        u = edges[idx][0];
        v = edges[idx][1];
        w = edges[idx][2];
        if (erased_num[day] < K && graphs[day].can_erase_edge(idx,u,v,w)){
            graphs[day].erase_edge(u,v,w);
            erased_num[day]++;
        }
        else{
            ll r = random(0, D-1);
            not_erased_edge.push_back(idx);
            days_of_erase_edge[idx] = r;
        }
    }
    save_best_score();
}

void Game::output_answer(){
    for (int i = 0; i < M-1; i ++){
        cout << best_answer[i] << " ";
    }
    cout << best_answer[M-1] << endl;
}

ll Game::evaluate_dist(ll day){
    ll evaluate_value = 0;
    for (int32_t i=0; i<searched_points.size(); i++){
        ll dist[1010];
        graphs[day].dijkstra(searched_points[i], dist);
        ll sum_of_dist = 0;
        for (int32_t i=0; i<N; i++){
            sum_of_dist += dist[i];
        }
        evaluate_value += sum_of_dist - min_dists[searched_points[i]];
    }
    return evaluate_value;
}

void Game::init_evaluate_value(){
    
    search_points();
    for (int32_t i=0; i<searched_points.size(); i++){
        ll dists[1010];
        graphs[D].dijkstra(searched_points[i], dists);
        ll sum = 0;
        for (int32_t j=0; j<N; j++){
            sum += dists[j];
        }
        min_dists[i] = sum;
    }
    ll sum = 0;
    for (int32_t i=0; i<D; i++){
        evaluate_values[i] = evaluate_dist(i);
        sum += evaluate_values[i];
    }
    sum_of_evaluate_value = sum;
}

bool Game::is_timelimit(){
    return (TIME_LIMIT <  (double)(clock() - start_time) / CLOCKS_PER_SEC );
}

void Game::save_best_score(){
    for(int32_t i=0; i<M; i++){
        best_answer[i] = days_of_erase_edge[i] + 1;
    }
}

void Game::operate(ll day1, ll day2, ll edge1, ll edge2){
    ll u, v, w;

    u = edges[edge1][0];
    v = edges[edge1][1];
    w = edges[edge1][2];

    graphs[day1].add_edge(edge1, u, v, w);
    graphs[day2].erase_edge(u, v, w);

    u = edges[edge2][0];
    v = edges[edge2][1];
    w = edges[edge2][2];
    
    graphs[day2].add_edge(edge1, u, v, w);
    graphs[day1].erase_edge(u, v, w);
}

void Game::undo_operate(ll day1, ll day2, ll edge1, ll edge2){
    ll u, v, w;

    u = edges[edge2][0];
    v = edges[edge2][1];
    w = edges[edge2][2];

    graphs[day1].add_edge(edge2, u, v, w);
    graphs[day2].erase_edge(u, v, w);

    u = edges[edge1][0];
    v = edges[edge1][1];
    w = edges[edge1][2];

    graphs[day2].add_edge(edge1, u, v, w);
    graphs[day1].erase_edge(u, v, w);
}

void Game::simulated_annealing(double T, double rate){
    ll day1, day2, edge1, edge2;

    init_evaluate_value();
    ll best_score = sum_of_evaluate_value;
    ll iteration = 0;
    ll swapped_num = 0;
    
    while (!is_timelimit()){
        edge1 = random(0, M-1);
        day1 = days_of_erase_edge[edge1];
        edge2 = edge1;
        day2 = day1;
        while (edge1 == edge2 || day1 == day2){
            edge2 = random(0, M-1);
            day2 = days_of_erase_edge[edge2];
        }

        operate(day1, day2, edge1, edge2);

        ll e1 = evaluate_dist(day1);
        ll e2 = evaluate_dist(day2);

        ll e_aft = sum_of_evaluate_value - evaluate_values[day1] - evaluate_values[day2]
                    + e1 + e2;
        
        if (e_aft < sum_of_evaluate_value){
            //交換成立
            swapped_num++;
            sum_of_evaluate_value = e_aft;
            evaluate_values[day1] = e1;
            evaluate_values[day2] = e2;

            days_of_erase_edge[edge1] = day2;
            days_of_erase_edge[edge2] = day1;
        }
        else{
            undo_operate(day1, day2, edge1, edge2);
        }
        iteration++;
    }
    //cout << iteration << " " << swapped_num << endl;
    save_best_score();
}

int main() {
    
    Game game;
    game.allocate_edges();
    game.sa2();
    game.simulated_annealing(1000.0, 0.995);
    game.output_answer();

    return 0;
}
