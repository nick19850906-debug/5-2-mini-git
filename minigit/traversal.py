# -*- coding: utf-8 -*-
"""그래프 탐색 알고리즘: 공용 BFS 헬퍼 + 위상 정렬(LOG), 최단 경로(PATH), 조상 탐색(ANCESTORS)."""

from typing import Callable, Dict, Iterable, List, Optional, Set, Tuple

from minigit.commit import Commit
from minigit.graph import CommitGraph
from minigit.sorting import merge_sort


def bfs_traverse(
    start_nodes: Iterable[str],
    get_neighbors: Callable[[str], Iterable[str]],
    stop_target: Optional[str] = None,
) -> Tuple[List[str], Dict[str, int], List[List[str]]]:
    """PATH와 ANCESTORS가 공유하는 공용 큐·방문(BFS) 탐색 엔진.

    Args:
        start_nodes: 탐색을 시작할 초기 노드 해시 목록.
        get_neighbors: 현재 노드 해시에서 이웃 노드 해시들을 반환하는 콜백 함수.
        stop_target: 지정 시 해당 노드의 최단 거리에 도달하면 더 깊은 레벨 탐색을 중단한다.

    Returns:
        (방문 순서 리스트, 노드별 최단 거리 dict, 거리 레벨별 노드 리스트)
    """
    visited_order: List[str] = []
    dist: Dict[str, int] = {}
    levels: List[List[str]] = []
    queue: List[str] = []

    for node in start_nodes:
        if node not in dist:
            dist[node] = 0
            if not levels:
                levels.append([])
            levels[0].append(node)
            queue.append(node)

    head = 0
    while head < len(queue):
        curr = queue[head]
        head += 1
        visited_order.append(curr)
        curr_d = dist[curr]

        if stop_target is not None and stop_target in dist and curr_d >= dist[stop_target]:
            continue

        for nb in get_neighbors(curr):
            if nb not in dist:
                next_d = curr_d + 1
                dist[nb] = next_d
                while len(levels) <= next_d:
                    levels.append([])
                levels[next_d].append(nb)
                queue.append(nb)

    return visited_order, dist, levels


def _compute_in_degrees(graph: CommitGraph) -> Dict[str, int]:
    """DAG 내 각 커밋의 진입차수(그래프에 존재하는 부모 커밋 수)를 계산하는 공용 헬퍼."""
    commits = graph.commits
    return {
        h: len([p for p in c.parents if p in commits])
        for h, c in commits.items()
    }


def topological_sort_commits(graph: CommitGraph) -> List[Commit]:
    """Kahn's Algorithm 위상 정렬: 부모 커밋이 항상 자식 커밋보다 먼저 출력된다.

    동률(동시에 in_degree == 0인 후보)은 직접 구현한 merge_sort로 (seq, hash) 오름차순 선택한다.
    """
    commits = graph.commits
    if not commits:
        return []

    in_degree = _compute_in_degrees(graph)
    ready = merge_sort(
        [h for h, deg in in_degree.items() if deg == 0],
        key=lambda h: (commits[h].seq, h),
    )

    ordered: List[Commit] = []
    while ready:
        curr_hash = ready.pop(0)
        ordered.append(commits[curr_hash])

        newly_ready: List[str] = []
        for child_hash in graph.children.get(curr_hash, []):
            in_degree[child_hash] -= 1
            if in_degree[child_hash] == 0:
                newly_ready.append(child_hash)

        if newly_ready:
            ready.extend(newly_ready)
            ready = merge_sort(ready, key=lambda h: (commits[h].seq, h))

    if len(ordered) != len(commits):
        raise ValueError("Cycle detected: commit graph is not a valid DAG")
    return ordered


def shortest_path(
    graph: CommitGraph,
    start_hash: str,
    end_hash: str,
) -> Optional[List[str]]:
    """공용 bfs_traverse(무방향) + 거리 레벨별 DP로 최단 경로를 찾는다.

    - 도달 불가 시 None 반환 (CLI에서 'No path' 출력)
    - 최단 경로 동률 시 'hash1->hash2->...' 문자열 사전순 최소 경로를 선택한다.
    """
    if not graph.has_commit(start_hash):
        raise KeyError(f"Unknown commit: {start_hash}")
    if not graph.has_commit(end_hash):
        raise KeyError(f"Unknown commit: {end_hash}")
    if start_hash == end_hash:
        return [start_hash]

    adj = graph.build_undirected_adjacency()
    _, dist, levels = bfs_traverse(
        [start_hash],
        lambda h: adj.get(h, []),
        stop_target=end_hash,
    )

    if end_hash not in dist:
        return None

    best_str: Dict[str, str] = {start_hash: start_hash}
    best_nodes: Dict[str, List[str]] = {start_hash: [start_hash]}
    for d in range(dist[end_hash]):
        for u in levels[d]:
            for v in adj.get(u, []):
                if dist.get(v) == d + 1:
                    cand = f"{best_str[u]}->{v}"
                    if v not in best_str or cand < best_str[v]:
                        best_str[v] = cand
                        best_nodes[v] = best_nodes[u] + [v]
    return best_nodes[end_hash]


def get_ancestors(graph: CommitGraph, commit_hash: str) -> List[Commit]:
    """공용 bfs_traverse(부모 방향)로 도달 가능한 모든 조상 커밋을 중복 없이 가까운 순으로 수집한다."""
    start = graph.get_commit(commit_hash)
    if start is None:
        raise KeyError(f"Unknown commit: {commit_hash}")

    initial_parents = [p for p in start.parents if graph.has_commit(p)]
    if not initial_parents:
        return []

    def parent_neighbors(h: str) -> List[str]:
        commit = graph.get_commit(h)
        if commit is None:
            return []
        return [p for p in commit.parents if graph.has_commit(p)]

    visited_order, _, _ = bfs_traverse(initial_parents, parent_neighbors)
    return [graph.commits[h] for h in visited_order if h in graph.commits]
