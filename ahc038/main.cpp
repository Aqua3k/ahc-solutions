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
#include <cstdint>
#include <functional>
#include <unordered_set>
#include <tuple>
#include <memory>
#include <utility>
#include <string>
#include <ctime>

using namespace std;

// clang-format off
/* accelration */
// 高速バイナリ生成
#pragma GCC target("avx")
#pragma GCC optimize("O3")
#pragma GCC optimize("unroll-loops")

using i8 = int8_t;
using i16 = int16_t;
using i32 = int32_t;
using i64 = int64_t;

using u8 = uint8_t;
using u16 = uint16_t;
using u32 = uint32_t;
using u64 = uint64_t;

#define TIME_LIMIT  (2.9)
#define DEBUG       0

clock_t start_time;

random_device rd;
mt19937 gen(rd());
 
i16 random(i16 low, i16 high)
{
    uniform_int_distribution<> dist(low, high);
    return dist(gen);
}

enum class RotateOperate {
    RIGHT = 0,
    LEFT = 1,
    NOT_ROTATE = 2
};

string rotate_to_string(RotateOperate rotate) {
    switch (rotate) {
        case RotateOperate::RIGHT:
            return "R";
        case RotateOperate::LEFT:
            return "L";
        case RotateOperate::NOT_ROTATE:
            return ".";
    }
    assert(false);
    return "";
}

i8 rotate_to_angle(RotateOperate rotate) {
    switch (rotate) {
        case RotateOperate::RIGHT:
            return 1;
        case RotateOperate::LEFT:
            return -1;
        case RotateOperate::NOT_ROTATE:
            return 0;
    }
    assert(false);
    return 0;
}

i8 rotate_to_angle_reverse(RotateOperate rotate) {
    switch (rotate) {
        case RotateOperate::RIGHT:
            return -1;
        case RotateOperate::LEFT:
            return 1;
        case RotateOperate::NOT_ROTATE:
            return 0;
    }
    assert(false);
    return 0;
}

enum class MoveOperate {
    NOT_MOVE = 0,
    RIGHT = 1,
    LEFT = 2,
    DOWN = 3,
    UP = 4
};

string move_to_string(MoveOperate move) {
    switch (move) {
        case MoveOperate::NOT_MOVE:
            return ".";
        case MoveOperate::RIGHT:
            return "R";
        case MoveOperate::LEFT:
            return "L";
        case MoveOperate::UP:
            return "U";
        case MoveOperate::DOWN:
            return "D";
    }
    assert(false);
    return "";
}

pair<i8, i8> move_to_coordinate(MoveOperate move) {
    switch (move) {
        case MoveOperate::NOT_MOVE:
            return {0, 0};
        case MoveOperate::RIGHT:
            return {0, 1};
        case MoveOperate::LEFT:
            return {0, -1};
        case MoveOperate::UP:
            return {-1, 0};
        case MoveOperate::DOWN:
            return {1, 0};
    }
    assert(false);
    return {0, 0};
}

pair<i8, i8> move_to_coordinate_reverse(MoveOperate move) {
    switch (move) {
        case MoveOperate::NOT_MOVE:
            return {0, 0};
        case MoveOperate::RIGHT:
            return {0, -1};
        case MoveOperate::LEFT:
            return {0, 1};
        case MoveOperate::UP:
            return {1, 0};
        case MoveOperate::DOWN:
            return {-1, 0};
    }
    assert(false);
    return {0, 0};
}

enum class CatchOperate {
    CATCH_OR_RELEASE = 0,
    NOT_OPERATE = 1
};

string catch_to_string(CatchOperate move) {
    switch (move) {
        case CatchOperate::CATCH_OR_RELEASE:
            return "P";
        case CatchOperate::NOT_OPERATE:
            return ".";
    }
    assert(false);
    return "";
}

class Operation {
public:
    MoveOperate move;
    vector<RotateOperate> rotate;
    vector<CatchOperate> catch_operate;

    Operation(MoveOperate move, const vector<RotateOperate>& rotate, const vector<CatchOperate>& catch_operate)
        : move(move), rotate(rotate), catch_operate(catch_operate) {}

    string to_string() const {
        ostringstream oss;
        oss << move_to_string(move);
        for (const auto& r : rotate) {
            oss << rotate_to_string(r);
        }
        for (const auto& c : catch_operate) {
            oss << catch_to_string(c);
        }
        return oss.str();
    }
};

i8 angle_ratio_list_x[4] = {0, 1, 0, -1};
i8 angle_ratio_list_y[4] = {1, 0, -1, 0};

class RobotArmNode {
public:
    i16 parent;
    i16 length;

    RobotArmNode(i16 p, i16 l) : parent(p), length(l) {}
};

class Position {
public:
    i16 x;
    i16 y;

    Position(i16 x_coord, i16 y_coord) : x(x_coord), y(y_coord) {}

    bool is_in_range(i16 n) const {
        return (0 <= x && x < n) && (0 <= y && y < n);
    }

    void assert_in_range(i16 n) const {
#if !DEBUG
        assert(0 <= x && x < n);
        assert(0 <= y && y < n);
#endif
    }

    Position operator+(const Position& other) const {
        return Position(x + other.x, y + other.y);
    }

    Position operator-(const Position& other) const {
        return Position(x - other.x, y - other.y);
    }
};


class RobotArm {
public:
    i16 n;
    i16 v;
    vector<RobotArmNode> nodes;
    vector<i16> angles;
    vector<Position> positions;
    vector<i16> catched;
    vector<vector<pair<i16, i16>>> graph;
    vector<vector<i16>> subtrees;
    vector<bool> can_catch;
    vector<i16> catch_list;

    // コンストラクタ
    RobotArm(i16 n, i16 v, const vector<RobotArmNode>& nodes) : n(n), v(v), nodes(nodes) {
#if !DEBUG
        assert(nodes.size() == v - 1);
#endif
        angles.resize(v, 0);
        positions.resize(v, Position(0, 0));
        catched.resize(v, 0);
        graph = _construct_graph(nodes);
        subtrees = _get_subtrees();
        set_position(Position(0, 0));
        can_catch.resize(v);
        for (i16 i = 0; i < v; ++i) {
            can_catch[i] = graph[i].empty();
            if (can_catch[i]) {
                catch_list.push_back(i);
            }
        }
    }

    // コピーコンストラクタ
    RobotArm copy() const {
        RobotArm replica(n, v, nodes);  // ノード情報のコピー

        // 角度の深いコピー
        replica.angles = vector<i16>(angles.begin(), angles.end());

        // 位置情報の深いコピー
        replica.positions.reserve(positions.size());
        for (const Position& p : positions) {
            replica.positions.emplace_back(p.x, p.y);  // Positionのコピー
        }

        // 機械のキャッチ状態の深いコピー
        replica.catched = vector<i16>(catched.begin(), catched.end());

        return replica;
    }

    // サブツリーを取得する
    vector<i16> _get_subtree(i16 index) {
        vector<i16> subtree;
        // functionを使ってdfsを宣言
        function<void(i16)> dfs = [&](i16 v) {
            subtree.push_back(v);
            for (const auto& [vertex, _] : graph[v]) {
                dfs(vertex);
            }
        };
        dfs(index);
        return subtree;
}

    // 全てのサブツリーを取得する
    vector<vector<i16>> _get_subtrees() {
        vector<vector<i16>> subtrees;
        for (i16 i = 0; i < v; ++i) {
            subtrees.push_back(_get_subtree(i));
        }
        return subtrees;
    }

    // 再帰的に位置を設定する
    void _set_position_recursive(i16 index, i16 x, i16 y) {
        positions[index] = Position(x, y);
        for (const auto& next : graph[index]) {
            i16 angle = angles[next.first];
            assert(0 <= angle && angle < 4);
            _set_position_recursive(
                next.first,
                x + next.second * angle_ratio_list_x[angle],
                y + next.second * angle_ratio_list_y[angle]
            );
        }
    }

    // 位置を設定する
    void set_position(const Position& pos) {
        pos.assert_in_range(n);
        _set_position_recursive(0, pos.x, pos.y);
    }

    // 回転させる
    void rotate(const vector<i8>& angles) {
#if !DEBUG
        assert(angles.size() == v - 1);
#endif
        for (size_t index = 0; index < angles.size(); ++index) {
            for (i16 v_index : subtrees[index + 1]) {
                this->angles[v_index] += angles[index] + 4;
                this->angles[v_index] %= 4; // 角度を0〜3の範囲に保つ
            }
        }
        set_position(positions[0]);
    }

    // 移動する
    void move(i16 dx, i16 dy) {
#if !DEBUG
        assert(0 <= positions[0].x + dx && positions[0].x + dx < n);
        assert(0 <= positions[0].y + dy && positions[0].y + dy < n);
#endif
        for (i16 i = 0; i < v; ++i) {
            positions[i].x += dx;
            positions[i].y += dy;
        }
    }

    // 機械をキャッチする
    void catch_machine(i16 index) {
        catched[index] = 1;
    }

    // 機械を解放する
    void release_machine(i16 index) {
        catched[index] = 0;
    }

    // キャッチしたか確認する
    bool has_catched_machine(i16 index) const {
        return static_cast<bool>(catched[index]);
    }

    // キャッチ可能か確認する
    bool can_catch_machine(i16 index) const {
        return static_cast<bool>(can_catch[index]);
    }

    // グラフを構築する
    vector<vector<pair<i16, i16>>> _construct_graph(const vector<RobotArmNode>& nodes) {
        vector<vector<pair<i16, i16>>> g(v);
        for (size_t i = 0; i < nodes.size(); ++i) {
            const RobotArmNode& node = nodes[i];
            i16 idx = static_cast<i16>(i) + 1;
            g[node.parent].emplace_back(idx, node.length);
        }
        return g;
    }
};


class Simulator {
public:
    unique_ptr<RobotArm> robot_arm;
    i16 n, m, v;
    set<pair<i16, i16>> machine_positions, goal_positions;
    vector<Operation> operations;


    // コンストラクタ
    Simulator(i16 n, i16 m, i16 v, 
            const set<pair<i16, i16>>& machine_positions, 
            const set<pair<i16, i16>>& goal_positions)
        : n(n), m(m), v(v), 
        machine_positions(machine_positions.begin(), machine_positions.end()),
        goal_positions(goal_positions.begin(), goal_positions.end()),
        operations() 
    {
        robot_arm = nullptr;
    }

    // コピーコンストラクタ
    Simulator(const Simulator& other)
        : n(other.n), m(other.m), v(other.v), 
        machine_positions(other.machine_positions),
        goal_positions(other.goal_positions),
        operations(other.operations) {
        if (other.robot_arm) {
            robot_arm = make_unique<RobotArm>(*other.robot_arm);  // 深いコピー
        } else {
            robot_arm = nullptr;
        }
    }

    // コピー代入演算子
    Simulator& operator=(const Simulator& other) {
        if (this != &other) {
            n = other.n;
            m = other.m;
            v = other.v;

            // 深いコピー
            machine_positions = set<pair<i16, i16>>(other.machine_positions.begin(), other.machine_positions.end());
            goal_positions = set<pair<i16, i16>>(other.goal_positions.begin(), other.goal_positions.end());
            operations = vector<Operation>(other.operations.begin(), other.operations.end());

            // robot_armの処理
            if (other.robot_arm) {
                robot_arm = make_unique<RobotArm>(*other.robot_arm);  // 深いコピー
            } else {
                robot_arm.reset();  // nullptrにする
            }
        }
        return *this;
    }

    Simulator copy() const {
    Simulator replica(n, m, v, 
                      set<pair<i16, i16>>(machine_positions),  // 深いコピー
                      set<pair<i16, i16>>(goal_positions));    // 深いコピー
        replica.operations = vector<Operation>(operations.begin(), operations.end());
        if (robot_arm) {
            replica.robot_arm = make_unique<RobotArm>(*robot_arm); // 深いコピー
        }
        return replica;
    }

    bool operator==(const Simulator& other) const {
        return true;
    }

    void set_robot_arm(const vector<RobotArmNode>& nodes, i16 x, i16 y) {
        robot_arm = make_unique<RobotArm>(n, nodes.size() + 1, nodes);
        robot_arm->set_position(Position(x, y));
    }

    i64 get_evaluated_value() {
        i64 score = 0;
        vector<u16> vertexes1(robot_arm->v, n * 2);
        vector<u16> vertexes2(robot_arm->v, n * 2);

        // 機械を持っていない頂点に対するペナルティ
        // 一番近いゴールまでの距離
        for (const auto& [i, j] : machine_positions) {
            if (goal_positions.find({i, j}) == goal_positions.end()) {
                score += 10000000000000LL; // 10^13
                for (auto k: robot_arm->catch_list) {
                    if (!robot_arm->has_catched_machine(k)) {
                        auto pos = robot_arm->positions[k];
                        auto diff = Position(i, j) - pos;
                        auto pos0 = robot_arm->positions[0];
                        auto vec = pos0 + diff;
                        if (vec.is_in_range(n)) {
                            u16 dist = abs(diff.x) + abs(diff.y);
                            vertexes1[k] = min(vertexes1[k], dist);
                        }
                    }
                }
            }
        }


        // 機械を持っている頂点に対するペナルティ
        // 一番近い(ゴールに置かれていない)機械までの距離
        u16 c = 0;
        for (const auto& [i, j] : goal_positions) {
            if (machine_positions.find({i, j}) == machine_positions.end()) {
                ++c;
                for (auto k: robot_arm->catch_list) {
                    if (robot_arm->has_catched_machine(k)) {
                        auto pos = robot_arm->positions[k];
                        auto diff = Position(i, j) - pos;
                        auto pos0 = robot_arm->positions[0];
                        auto vec = pos0 + diff;
                        if (vec.is_in_range(n)) {
                            u16 dist = abs(diff.x) + abs(diff.y);
                            vertexes2[k] = min(vertexes2[k], dist);
                        }
                    }
                }
            }
        }

        for (auto k: robot_arm->catch_list) {
            if (robot_arm->has_catched_machine(k)) {
                score += 10000000000LL; // 10^10
                if (vertexes2[k] != n * 2) {
                    score += 100LL * vertexes2[k] * vertexes2[k];
                } else {
                    auto r = random(2 * n, 4 * n);
                    score += 100LL * r * r; // 適当な範囲のランダム数
                }
            } else {
                if (machine_positions.size() == 0) {continue;}
                if (vertexes1[k] != n * 2) {
                    score += 100000LL * vertexes1[k] * vertexes1[k];
                } else {
                    auto r = random(2 * n, 4 * n);
                    score += 100000LL * r * r; // 適当な範囲のランダム数
                }
            }
        }
        score += random(0, 20);

        score += operations.size();

        if (c == 0) {
            score = 0;
        }
        assert(0 <= score);

        return score;
    }

    tuple<Operation, i64> query_dryrun(MoveOperate move, const vector<RotateOperate>& rotate) {
        assert(rotate.size() == robot_arm->v - 1);

        auto [dx, dy] = move_to_coordinate(move);
        robot_arm->move(dx, dy);

        vector<i8> angles;
        for (auto r : rotate) {
            angles.push_back(rotate_to_angle(r));
        }
        robot_arm->rotate(angles);

        auto [catch_op, score] = dryrun_and_get_score();
        Operation operation(move, rotate, catch_op);

        auto [rev_dx, rev_dy] = move_to_coordinate_reverse(move);
        robot_arm->move(rev_dx, rev_dy);

        vector<i8> reverse_angles;
        for (auto r : rotate) {
            reverse_angles.push_back(rotate_to_angle_reverse(r));
        }
        robot_arm->rotate(reverse_angles);

        return {operation, score};
    }

    pair<vector<CatchOperate>, i64> dryrun_and_get_score() {
        vector<CatchOperate> catch_operates(robot_arm->v, CatchOperate::NOT_OPERATE);
        vector<vector<i16>> operations;

        for (i16 i = 0; i < robot_arm->v; ++i) {
            if (!robot_arm->can_catch_machine(i)) {
                continue;
            }

            // 既に持っている場合 → 置いていい場所なら置く
            if (robot_arm->has_catched_machine(i)) {
                Position pos = robot_arm->positions[i];
                if (!pos.is_in_range(n)) {
                    continue;
                }
                if (machine_positions.count({pos.x, pos.y}) == 0 &&
                    goal_positions.count({pos.x, pos.y}) > 0) {
                    catch_operates[i] = CatchOperate::CATCH_OR_RELEASE;
                    operate(i, pos.x, pos.y);
                    operations.push_back({i, pos.x, pos.y});
                }
            }
            // まだ持っていない場合 → 持っていい場所なら持つ
            else {
                Position pos = robot_arm->positions[i];
                if (!pos.is_in_range(n)) {
                    continue;
                }
                if (goal_positions.count({pos.x, pos.y}) == 0 &&
                    machine_positions.count({pos.x, pos.y}) > 0) {
                    catch_operates[i] = CatchOperate::CATCH_OR_RELEASE;
                    operate(i, pos.x, pos.y);
                    operations.push_back({i, pos.x, pos.y});
                }
            }
        }

        i64 score = get_evaluated_value();
        for (auto it = operations.rbegin(); it != operations.rend(); ++it) {
            operate((*it)[0], (*it)[1], (*it)[2]);
        }

        return {catch_operates, score};
    }

    void query(const Operation& operate) {
        // 移動と回転の操作を実行
        auto [dx, dy] = move_to_coordinate(operate.move);
        robot_arm->move(dx, dy);
        vector<i8> angles;
        for (auto r : operate.rotate) {
            angles.push_back(rotate_to_angle(r));
        }
        robot_arm->rotate(angles);

        // キャッチ操作の処理
        for (size_t i = 0; i < operate.catch_operate.size(); ++i) {
            CatchOperate c = operate.catch_operate[i];
            if (c == CatchOperate::CATCH_OR_RELEASE) {
                if (robot_arm->has_catched_machine(i)) {
                    Position pos = robot_arm->positions[i];
                    if (!pos.is_in_range(n)) {
                        assert(0);
                        return;
                    }
                    if (machine_positions.count({pos.x, pos.y}) > 0) {
                        assert(0);
                        return;
                    }
                    robot_arm->release_machine(i);
                    if (goal_positions.count({pos.x, pos.y}) == 0) {
                        machine_positions.insert({pos.x, pos.y});
                    } else {
                        goal_positions.erase({pos.x, pos.y});
                    }
                } else {
                    Position pos = robot_arm->positions[i];
                    if (!pos.is_in_range(n)) {
                        assert(0);
                        return;
                    }
                    if (machine_positions.count({pos.x, pos.y}) == 0) {
                        assert(0);
                        return;
                    }
                    robot_arm->catch_machine(i);
                    machine_positions.erase({pos.x, pos.y});
                }
            }
        }
        operations.push_back(operate);
    }

    vector<string> get_operations_string() const {
        vector<string> result;
        for (const auto& ope : operations) {
            result.push_back(ope.to_string());
        }
        return result;
    }

    bool operator<(const Simulator& other) const {
        return true;
    }

private:
    bool is_valid_move(i16 dx, i16 dy) const {
        return (0 <= robot_arm->positions[0].x + dx && robot_arm->positions[0].x + dx < n) &&
               (0 <= robot_arm->positions[0].y + dy && robot_arm->positions[0].y + dy < n);
    }

    bool is_valid_position(const Position& pos) const {
        return (0 <= pos.x && pos.x < n) && (0 <= pos.y && pos.y < n);
    }

    void operate(i16 i, i16 x, i16 y) {
        if (machine_positions.count({ x, y }) != 0) {
            robot_arm->catch_machine(i);
            machine_positions.erase({ x, y });
        } else {
            robot_arm->release_machine(i);
            machine_positions.insert({ x, y });
        }
    }
};

class BeamSearchSuggester {
private:
    vector<i16> rotate_group;
    vector<vector<RotateOperate>> initial_rotate_operations;
    vector<vector<RotateOperate>> common_rotation_list;
    vector<double> time_list;
    vector<i64> score_list;
    bool initializing;
    i16 beam_search_width;

public:
    vector<RobotArmNode> robot_arm_nodes;
    BeamSearchSuggester(const vector<RobotArmNode>& nodes, const vector<i16>& group, const vector<vector<RotateOperate>>& initial_ops)
        : robot_arm_nodes(nodes), rotate_group(group), initial_rotate_operations(initial_ops), initializing(true), beam_search_width(1) {
        assert(robot_arm_nodes.size() == rotate_group.size());
        common_rotation_list = construct_search_rotation_list();
    }

    vector<vector<RotateOperate>> get_rotation_list() {
        if (initial_rotate_operations.empty()) {
            return common_rotation_list;
        } else {
            return { initial_rotate_operations[0] };
        }
    }

    vector<vector<RotateOperate>> construct_search_rotation_list() {
        vector<RotateOperate> angles_list = { RotateOperate::RIGHT, RotateOperate::LEFT, RotateOperate::NOT_ROTATE };
        set<i16> unique_rotate_group(rotate_group.begin(), rotate_group.end());
        i16 t = unique_rotate_group.size();

        vector<vector<RotateOperate>> ret;
        for (i32 i = 0; i < pow(3, t); ++i) {
            vector<RotateOperate> rotations;
            i32 p = i;
            for (i16 j = 0; j < t; ++j) {
                rotations.push_back(angles_list[p % 3]);
                p /= 3;
            }

            vector<RotateOperate> out;
            for (const i16 k : rotate_group) {
                out.push_back(rotations[k]);
            }
            assert(out.size() == robot_arm_nodes.size());
            ret.push_back(out);
        }
        return ret;
    }

    u16 determine_beam_search_width() {
        return beam_search_width;
    }

    void update_beam_search_width() {
        return;
        if (initializing) {
            return;
        }
        u16 old_width = beam_search_width;

        // 直近のスコアの減り方と時間のかかり方からビームサーチ幅を調整する
        if (score_list.size() < 2) {
            return;
        }
        i64 score_diff = score_list[score_list.size() - 2] - score_list[score_list.size() - 1];
        double time_diff = -(time_list[time_list.size() - 2] - time_list[time_list.size() - 1]) / CLOCKS_PER_SEC;

        double rest_time = TIME_LIMIT - (double)(clock() - start_time) / CLOCKS_PER_SEC;

        //cerr << score_diff << " " << time_diff << " " << rest_time << endl;

        // 全然減ってなかったら多めに探索する
        if (score_diff == 0) {
            beam_search_width = 5;
            return;
        }

        // スコアの傾きから、後何ターンで計算が終わるか予想
        double expected_rest_turn = static_cast<double>(score_list.back()) / score_diff;
        cerr << score_list.back() << " " << score_diff << " " << expected_rest_turn << endl;

        // double x = rest_time / (expected_rest_turn * time_diff);

        // デバッグ出力
        // cerr << "turn: " << time_list.size() << endl;
        // cerr << "rest time: " << rest_time << endl;
        // cerr << "expected rest turn: " << expected_rest_turn << endl;
        // cerr << "beam search width: " << beam_search_width << endl;
        // cerr << "score diff: " << score_diff << endl;
        // cerr << "x: " << x << endl;
    }

    void step_forward() {
        if (initializing) {
            initial_rotate_operations.erase(initial_rotate_operations.begin());
        }
    }

    void notify_score(i64 score) {
        time_list.push_back(clock());
        score_list.push_back(score);
        update_beam_search_width();

        if (initial_rotate_operations.empty()) {
            initializing = false;
        }
    }
};

class BeamSearch {
private:
    BeamSearchSuggester beam_search_suggester;
    i64 min_score;
    u16 iter;
    u16 k; // kの値を定義
    i64 INF = 1e18;

public:
    BeamSearch(BeamSearchSuggester& suggester) 
        : beam_search_suggester(suggester), min_score(1e18), iter(0), k(1) {}

    vector<pair<Simulator, i64>> step(Simulator& simulator) {
        auto pos = simulator.robot_arm->positions[0];
        vector<tuple<Operation, i64>> scores;

        for (MoveOperate move : { MoveOperate::NOT_MOVE, MoveOperate::RIGHT, MoveOperate::LEFT, MoveOperate::DOWN, MoveOperate::UP }) {
            auto [dx, dy] = move_to_coordinate(move);
            if (!(0 <= pos.x + dx && pos.x + dx < simulator.n)) continue;
            if (!(0 <= pos.y + dy && pos.y + dy < simulator.n)) continue;

            for (const auto& angles : beam_search_suggester.get_rotation_list()) {
                auto [operation, score] = simulator.query_dryrun(move, angles);
                scores.emplace_back(operation, score);
            }
        }

        sort(scores.begin(), scores.end(), [](const auto& lhs, const auto& rhs) {
            return get<1>(lhs) < get<1>(rhs);
        });

        vector<pair<Simulator, i64>> result;
        for (i16 i = 0; i < k; i++) {
            if (scores.size() <= i) {
                break;
            }
            auto& [q, score] = scores[i];
            min_score = min(min_score, score);
            auto next = simulator.copy();
            next.query(q);
            result.emplace_back(next, score);
        }

        return result;
    }

    void forward() {
        beam_search_suggester.step_forward();
        iter++;
        if (iter % 10 == 0) {
            cerr << min_score << endl;
        }
    }

    bool terminate() {
        return min_score < 1e4 || iter > 1000;
    }

    vector<string> solve(Simulator root_status) {
        vector<pair<i64, Simulator>> paths;
        paths.emplace_back(-INF, root_status);
        make_heap(paths.begin(), paths.end());

        beam_search_suggester.notify_score(root_status.machine_positions.size());

        while (!terminate()) {
            k = beam_search_suggester.determine_beam_search_width();
            priority_queue<pair<i64, Simulator>> top_paths;

            for (auto& [_, path] : paths) {
                auto ret = step(path);
                for (const auto& [extend_path, score] : ret) {
                    if (top_paths.size() < k) {
                        top_paths.emplace(score, extend_path);
                    } else {
                        top_paths.emplace(score, extend_path);
                        if (top_paths.size() > k) {
                            top_paths.pop();
                        }
                    }
                }
            }
            paths.clear();
            while (!top_paths.empty()) {
                paths.push_back(top_paths.top());
                top_paths.pop();
            }

            forward();
            beam_search_suggester.notify_score(min_score / 10000000000000LL);
        }

        vector<Simulator> result_paths;
        for (const auto& [_, path] : paths) {
            result_paths.push_back(path);
        }

        return result_paths[0].get_operations_string();
    }
};

class Solver {
public:
    Solver(i16 n, i16 m, i16 v, const vector<vector<i16>>& s, const vector<vector<i16>>& t)
        : n(n), m(m), v(v), s(s), t(t) {}

    void query_output_tree(const vector<RobotArmNode>& robot_arm_nodes, int x, int y) {
        cout << robot_arm_nodes.size() + 1 << endl;
        for (const auto& node : robot_arm_nodes) {
            cout << node.parent << " " << node.length << endl;
        }
        cout << x << " " << y << endl;
    }

    void query_output_moves(const vector<string>& operations) {
        for (const auto& operation : operations) {
            cout << operation << endl;
        }
        clock_t  t = clock() - start_time;
        double elapsed_time = (double)(clock() - start_time) / CLOCKS_PER_SEC;
        cerr << "SCORE = " << operations.size() << endl;
        cerr << "TIME = " << elapsed_time << fixed << setprecision(3) << endl;
        cerr << "TIME / TURN = " << fixed << setprecision(3) << (elapsed_time / operations.size()) << endl;
    }

    BeamSearchSuggester get_suggester() {
        BeamSearchSuggester setup5(
            {
                RobotArmNode(0, n / 3),
                RobotArmNode(1, 1),
                RobotArmNode(1, 1),
                RobotArmNode(1, 1),
            },
            {0, 1, 1, 1},
            {
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::LEFT,
                },
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                },
            }
        );

        BeamSearchSuggester setup6(
            {
                RobotArmNode(0, n / 3),
                RobotArmNode(1, n / 4),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
            },
            {0, 1, 2, 2, 2},
            {
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::LEFT,
                },
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                },
            }
        );

        BeamSearchSuggester setup7(
            {
                RobotArmNode(0, n / 3),
                RobotArmNode(1, n / 4),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
            },
            {0, 1, 2, 2, 2, 2},
            {
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::LEFT,
                    RotateOperate::NOT_ROTATE,
                },
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                },
            }
        );

        BeamSearchSuggester setup8(
            {
                RobotArmNode(0, n / 3),
                RobotArmNode(1, n / 4),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(1, 1),
            },
            {0, 1, 2, 2, 2, 2, 3},
            {
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::LEFT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                },
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                },
            }
        );

        BeamSearchSuggester setup9(
            {
                RobotArmNode(0, n / 3),
                RobotArmNode(1, n / 4),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(1, 1),
                RobotArmNode(1, 1),
            },
            {0, 1, 2, 2, 2, 2, 3, 3},
            {
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::LEFT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                },
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                },
            }
        );

        BeamSearchSuggester setup10(
            {
                RobotArmNode(0, n / 3),
                RobotArmNode(1, n / 4),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(0, n / 4),
                RobotArmNode(7, 1),
                RobotArmNode(7, 1),
            },
            {0, 1, 2, 2, 2, 2, 3, 4, 4},
            {
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::LEFT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                },
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                },
            }
        );

        BeamSearchSuggester setup11(
            {
                RobotArmNode(0, n / 3),
                RobotArmNode(1, n / 4),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(0, n / 4),
                RobotArmNode(7, 1),
                RobotArmNode(7, 1),
                RobotArmNode(7, 1),
            },
            {0, 1, 2, 2, 2, 2, 3, 4, 4, 4},
            {
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::LEFT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::LEFT,
                    RotateOperate::NOT_ROTATE,
                },
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                },
            }
        );

        BeamSearchSuggester setup12(
            {
                RobotArmNode(0, n / 3),
                RobotArmNode(1, n / 4),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(2, 1),
                RobotArmNode(0, n / 4),
                RobotArmNode(7, 1),
                RobotArmNode(7, 1),
                RobotArmNode(7, 1),
                RobotArmNode(7, 1),
            },
            {0, 1, 2, 2, 2, 2, 3, 4, 4, 4, 4},
            {
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::LEFT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::RIGHT,
                    RotateOperate::LEFT,
                    RotateOperate::NOT_ROTATE,
                },
                {
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::RIGHT,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                    RotateOperate::NOT_ROTATE,
                },
            }
        );

        vector<BeamSearchSuggester> setup_list = {
            setup5, // 0
            setup5, // 1
            setup5, // 2
            setup5, // 3
            setup5, // 4
            setup5, // 5
            setup6, // 6
            setup7, // 7
            setup8, // 8
            setup9, // 9
            setup10, // 10
            setup11, // 11
            setup12, // 12
            setup12, // 13
            setup12, // 14
            setup12, // 15
        };

        assert(v < setup_list.size());
        return setup_list[v];
    }

    Simulator construct_simulator(const BeamSearchSuggester& suggester) {
        set<pair<i16, i16>> machine_positions;
        set<pair<i16, i16>> goal_positions;

        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < n; ++j) {
                if (s[i][j] == 1) {
                    machine_positions.insert({i, j});
                }
                if (t[i][j] == 1) {
                    goal_positions.insert({i, j});
                }
            }
        }

        auto g = set<pair<i16, i16>>(goal_positions);
        for (const auto& pos : g) {
            auto t = pos;
            if (machine_positions.count(t) > 0) {
                goal_positions.erase(t);
                machine_positions.erase(t);
            }
        }

        assert(machine_positions.size() == goal_positions.size());

        Simulator simulator(n, m, v, machine_positions, goal_positions);
        simulator.set_robot_arm(suggester.robot_arm_nodes, n / 2, n / 2);
        query_output_tree(suggester.robot_arm_nodes, n / 2, n / 2);
        
        return simulator;
    }

    void solve() {
        BeamSearchSuggester suggester = get_suggester();
        Simulator simulator = construct_simulator(suggester);
        BeamSearch beam_search(suggester);
        auto result = beam_search.solve(simulator);
        query_output_moves(result);
    }

private:
    i16 n;
    i16 m;
    i16 v;
    vector<vector<i16>> s;
    vector<vector<i16>> t;
};

int main() {
    start_time = clock();
    i16 N, M, V;
    cin >> N >> M >> V;

    vector<vector<i16>> s(N, vector<i16>(N));
    vector<vector<i16>> t(N, vector<i16>(N));

    for (u16 i = 0; i < N; ++i) {
        string row;
        cin >> row;
        for (u16 j = 0; j < N; ++j) {
            s[i][j] = row[j] - '0';  // char -> u16 への変換
        }
    }

    for (u16 i = 0; i < N; ++i) {
        string row;
        cin >> row;
        for (u16 j = 0; j < N; ++j) {
            t[i][j] = row[j] - '0';  // char -> u16 への変換
        }
    }

    Solver solver(N, M, V, s, t);
    solver.solve();

    return 0;
}
