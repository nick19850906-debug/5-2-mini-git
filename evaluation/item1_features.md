# 항목 1: 핵심 기능 동작 상세 답변 (6문항)

> 실제 구현 기준: `minigit/repository.py`, `minigit/traversal.py`, `minigit/index.py`, `minigit/sorting.py`

---

## - [ ] INIT `<user_name>` 실행 후 main 브랜치/HEAD/현재 사용자 설정이 정상적으로 초기화되어 있는가?

- **💡 쉬운 비유:** 새 공책을 펼치고 기본 목차(`main`), 현재 위치 책갈피(`HEAD = main`), 주인 이름(`current_user`)을 적고 기존 메모를 모두 비우는 단계입니다.
- **📌 상세 답변:**
  - `minigit/repository.py`의 `MiniGitRepository.init(user_name)`이 실행됩니다.
  - 먼저 `user_name.strip()`으로 빈 문자열 여부를 검증하고(빈 값이면 `"Invalid args"` 반환), 통과하면 다음 6가지 상태를 한 번에 초기화합니다.
    1. `self.initialized = True`: 초기화 완료 플래그 활성화 (미초기화 상태에서 다른 명령을 입력하면 `"Repository not initialized"` 안내)
    2. `self.current_user = user`: 현재 커밋 작성자 설정
    3. `self.current_branch = "main"`: `HEAD`가 `main` 브랜치를 가리키도록 설정
    4. `self.branches = {"main": None}`: `main` 브랜치 생성 (아직 커밋이 없으므로 최신 커밋 해시는 `None`)
    5. `self.graph = CommitGraph()` / `self.index = InvertedIndex()`: 기존 커밋 그래프와 역색인을 새로 비워 재초기화 시 이전 데이터가 섞이지 않도록 보장
  - 실행 결과로 `Initialized repository. / Current branch: main / Current user: <user>`를 출력합니다.

---

## - [ ] BRANCH `<name>` 생성 후 SWITCH `<name>` 로 전환되며, 이후 COMMIT 이 해당 브랜치에 반영되는가?

- **💡 쉬운 비유:** 현재 페이지에 새 색깔 책갈피를 하나 더 꽂고(`BRANCH`), 그 책갈피로 이동한 뒤(`SWITCH`) 새 글을 쓰면(`COMMIT`) 원래 책갈피는 그대로 두고 새 책갈피만 한 칸 앞으로 움직입니다.
- **📌 상세 답변:**
  - **`BRANCH <name>` (`branch()`):** 브랜치명 중복을 검사(`Branch already exists`)한 뒤 `self.branches[name] = self.head_commit_hash()`를 실행합니다. 커밋을 복사하지 않고(복사 수 0개) 현재 `HEAD` 커밋 해시를 가리키는 이름표만 추가합니다.
  - **`SWITCH <name>` (`switch()`):** `name in self.branches`를 검증(`Unknown branch`)한 뒤 `self.current_branch = name`으로 `HEAD` 포인터만 전환합니다.
  - **`COMMIT <message>` (`commit()` → `_create_commit()`):** 현재 전환된 브랜치의 최신 커밋(`head_commit_hash()`)을 부모(`parents = [head]`, 첫 커밋이면 `[]`)로 새 `Commit`을 생성하고, `self.graph.add_commit(commit)` 후 **`self.branches[self.current_branch] = h`** 만 갱신합니다. 따라서 이전 브랜치(`main`) 포인터는 변하지 않고 전환한 브랜치에만 반영됩니다.

---

## - [ ] LOG 가 "부모 커밋이 자식 커밋보다 먼저" 출력되도록 동작하는가?

- **💡 쉬운 비유:** 족보에서 할아버지 → 아버지 → 나 순서로, 어떤 갈래가 있더라도 부모가 먼저 나와야 자식이 나올 수 있게 줄 세우는 것입니다.
- **📌 상세 답변:**
  - 옵션 없는 기본 `LOG`는 `minigit/traversal.py`의 `topological_sort_commits(self.graph)`를 호출합니다.
  - **Kahn's Algorithm(진입차수 기반 위상 정렬)** 을 적용해, 각 커밋의 `in_degree`를 "그래프 안에 존재하는 부모 커밋 수"로 초기화합니다.
  - `in_degree == 0`인 루트 커밋부터 꺼내 출력하고, 그 커밋의 자식들의 `in_degree`를 1씩 줄입니다.
  - 브랜치 분기나 2-부모 `MERGE` 커밋이 있어도 **모든 부모가 먼저 출력되어 `in_degree`가 0이 된 순간에만** 자식이 대기열에 들어가므로 부모가 항상 자식보다 먼저 출력됩니다.
  - 대기열 동률 순서는 직접 구현한 `merge_sort`로 `(seq, hash)` 오름차순 정렬하여 실행마다 결정적 결과를 보장합니다.

---

## - [ ] PATH `<a>` `<b>` 가 경로가 있으면 최단 경로를, 없으면 No path 를 출력하는가?

- **💡 쉬운 비유:** 지하철 노선도에서 최소 정거장 경로를 찾고, 선로가 끊긴 섬이면 `No path`를 알려주는 기능입니다.
- **📌 상세 답변:**
  - `minigit/traversal.py`의 `shortest_path(graph, start_hash, end_hash)`가 처리합니다.
  - 두 해시의 존재를 검증하고(없으면 `KeyError` → `"Unknown commit"`), `start_hash == end_hash`이면 `[start_hash]`를 즉시 반환합니다.
  - `graph.build_undirected_adjacency()`로 부모-자식 연결을 무방향 간선으로 구성한 뒤, **BFS**로 각 노드까지의 최단 거리 `dist`와 거리별 계층 `levels`를 구합니다(`end_hash` 거리에 도달하면 더 깊은 탐색은 가지치기).
  - BFS 종료 후 `end_hash not in dist`이면 `None`을 반환해 CLI가 **`No path`** 를 출력합니다.
  - 경로가 존재하면 거리 레이어별 DP로 `f"{best_str[u]}->{v}"` 문자열을 비교해, 최단 거리 동률 시 **사전순 최소 경로**를 선택합니다.
  - **`No path` 라이브 시연:** `init "Alice"` → `branch orphan` → `commit "A"` → `switch orphan` → `commit "B"` → `path <A> <B>`

---

## - [ ] ANCESTORS `<hash>` 가 모든 조상을 빠짐없이 출력하는가?

- **💡 쉬운 비유:** 족보에서 나를 기준으로 시조까지 부모를 타고 끝까지 올라가며, 겹치는 조상은 도장을 찍어 한 번만 적고 빠짐없이 출력하는 것입니다.
- **📌 상세 답변:**
  - `minigit/traversal.py`의 `get_ancestors(graph, commit_hash)`가 담당합니다.
  - 시작 커밋의 `start.parents`를 초기 큐에 넣고, **부모 방향(`curr.parents`) BFS**를 큐가 빌 때까지 끝까지 수행해 도달 가능한 모든 조상을 수집합니다.
  - **`visited: Set[str]`** 집합으로 이미 방문한 조상 해시를 기록하므로, `MERGE` 커밋으로 인해 두 갈래가 공통 조상으로 합쳐지는 **다이아몬드 구조**에서도 중복 없이 모든 조상을 빠짐없이 출력합니다.

---

## - [ ] SEARCH `<keyword>` / SEARCH `--author=<name>` / LOG `--sort-by=date|author` 가 요구사항대로 동작하는가?

- **💡 쉬운 비유:** 검색은 책 맨 뒤 '찾아보기(역색인)'에서 쪽수를 바로 꺼내는 방식이고, 정렬은 Python 기본 기능을 쓰지 않고 직접 만든 병합 정렬기로 카드 순서를 맞추는 방식입니다.
- **📌 상세 답변:**
  - **`SEARCH <keyword>`:** `minigit/index.py`의 `search_by_keyword(query)`가 검색어를 공백 분리·소문자 정규화한 뒤 `keyword_index`에서 해시 목록을 즉시 조회합니다. 다중 단어 검색은 포스팅 리스트 **교집합**으로 후보를 좁힙니다.
  - **`SEARCH --author=<name>`:** `search_by_author(author_name)`가 작성자명을 `strip().lower()`로 정규화해 `author_index`에서 `O(1)`로 커밋 해시 목록을 조회합니다.
  - **`LOG --sort-by=date|author`:** Python 내장 `sorted()`/`.sort()` 없이 `minigit/sorting.py`에 직접 구현한 **안정 병합 정렬(`merge_sort`)** 만 사용합니다.
    - `--sort-by=date`: `(commit.timestamp, commit.seq, commit.hash)` 기준 정렬
    - `--sort-by=author`: `(commit.author.lower(), commit.author, commit.seq, commit.hash)` 기준 정렬
