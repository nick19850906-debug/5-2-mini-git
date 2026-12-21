# 항목 2: 설계 및 코드 구조 이해 상세 답변 (5문항)

> 실제 구현 기준: `minigit/commit.py`, `minigit/graph.py`, `minigit/index.py`, `minigit/traversal.py`, `minigit/repository.py`, `minigit/parser.py`

---

## - [ ] 커밋 저장소/브랜치/HEAD/사용자 정보를 어떤 구조로 분리했고, 각 책임을 설명할 수 있는가?

- **💡 쉬운 비유:** 도서관에서 **책 1권 규격(`Commit`)**, **책 창고(`CommitGraph`)**, **찾아보기 서랍(`InvertedIndex`)**, **대출 데스크 사서(`MiniGitRepository`)**, **주문서 해석기(`parser`)** 로 책임을 분리했습니다.
- **📌 상세 답변:** 단일 책임 원칙(SRP)에 따라 상태와 알고리즘을 독립 모듈로 분리했습니다.
  1. **`Commit` (`minigit/commit.py`):** 커밋 1개의 `@dataclass` 모델. 필수 5개 필드(`hash`, `message`, `author`, `timestamp`, `parents`) + 보조 필드(`seq`, `branch`)와 `is_merge_commit()`, `generate_unique_hash()`를 책임집니다.
  2. **`CommitGraph` (`minigit/graph.py`):** 커밋 저장소 전담. `commits: Dict[str, Commit]`(`O(1)` 조회), `children: Dict[str, List[str]]`(부모→자식 인접 리스트), `_seq_counter`를 관리하며 중복 해시·부모 미존재·DAG 사이클을 차단합니다.
  3. **`InvertedIndex` (`minigit/index.py`):** `keyword_index`, `author_index` 2종의 역색인 저장·갱신·검색 전담.
  4. **`MiniGitRepository` (`minigit/repository.py`):** 저장소 상태 파사드. `branches: Dict[str, Optional[str]]`(브랜치명→최신 커밋 해시), `current_branch`(HEAD), `current_user`(현재 작성자), `initialized` 상태를 관리하며 `graph`와 `index`를 조율합니다.
  5. **`traversal.py` / `sorting.py` / `diff.py` / `parser.py`:** 그래프 탐색 순수 함수, 직접 구현 정렬 3종, LCS Diff, 따옴표 CLI 파싱을 각각 독립 모듈로 분리해 결합도를 낮췄습니다.

---

## - [ ] 커밋 hash로 빠르게 조회하기 위해 어떤 키-값 구조를 사용했고, 중복/충돌을 어떻게 방지했는지 설명할 수 있는가?

- **💡 쉬운 비유:** 사물함 1만 개를 1번부터 열어보지 않고 번호표(해시)로 단번에 여는 해시맵 구조이며, 번호표 발급소(`commit.py`)와 사물함 관리자(`graph.py`) 양쪽에서 겹치는 번호를 이중 차단합니다.
- **📌 상세 답변:**
  - **키-값 구조:** `CommitGraph.commits: Dict[str, Commit]` (Python `dict` 해시 테이블)를 사용해 해시(`str`)로 `Commit` 객체를 **평균 `O(1)`** 에 조회합니다(`has_commit()`, `get_commit()`). 만약 리스트(`list`)였다면 매 조회가 `O(N)`이고, `N`개 커밋 생성 시 중복 검사가 누적되어 `O(N²)`가 됩니다.
  - **2중 중복·충돌 방지:**
    1. **생성 단계 방어 (`commit.py` `generate_unique_hash()`):** `f"{seq}|{nonce}|{author}|{timestamp}|{parent_part}|{message}"`를 UTF-8 인코딩 후 SHA-1 16진수 앞 6자리를 추출합니다. 같은 초·같은 메시지라도 단조 증가하는 `seq`로 중복을 방지하고, 우연히 앞 6자리가 기존 해시(`existing_hashes: Set[str]`)와 겹치면 `while True` 루프에서 **`nonce`를 1씩 증가시켜 재해싱**해 세션 내 100% 유일성을 보장합니다.
    2. **저장 단계 방어 (`graph.py` `add_commit()`):** 이미 존재하는 해시가 들어오면 `ValueError(f"Duplicate commit hash: {commit.hash}")`로 2차 차단합니다.

---

## - [ ] 커밋이 추가될 때 역색인(author/keyword)을 어떤 시점에, 어떤 방식으로 갱신하도록 설계했는지 설명할 수 있는가?

- **💡 쉬운 비유:** 도서관에 새 책이 입고되는 바로 그 순간(Write-time)에 '단어 찾아보기'와 '저자 찾아보기' 수첩에 책 번호를 즉시 적어 두는 방식입니다.
- **📌 상세 답변:**
  - **갱신 시점:** `COMMIT`과 `MERGE`가 공통 호출하는 `MiniGitRepository._create_commit()` 내부에서 `self.graph.add_commit(commit)`과 `self.branches[self.current_branch] = h` 직후, **`self.index.index_commit(commit)`을 즉시 호출(쓰기 시점 갱신)** 합니다. `INIT` 시에는 `self.index = InvertedIndex()`(또는 `clear()`)로 그래프와 함께 초기화해 데이터 일관성을 유지합니다.
  - **갱신 방식 (`minigit/index.py`):**
    1. **키워드 역색인 (`keyword_index`):** `tokenize_message(commit.message)`가 메시지를 공백 분리(`split()`) → 소문자 정규화(`lower()`) → `seen` 집합으로 커밋 내 중복 단어 제거 후, 각 토큰 키에 `commit.hash`를 추가합니다(`O(W)`, `W`는 메시지 단어 수).
    2. **작성자 역색인 (`author_index`):** `commit.author.strip().lower()`를 키로 `commit.hash`를 리스트에 추가합니다(`O(1)`).

---

## - [ ] LOG, PATH, ANCESTORS 에서 사용하는 그래프 탐색 로직을 어떻게 재사용 가능하게 구성했는지 설명할 수 있는가?

- **💡 쉬운 비유:** 매니저(`repository.py`)가 탐색 코드를 직접 품지 않고, 어떤 그래프든 넣으면 결과만 돌려주는 공용 '탐색 도구함(`traversal.py`)'으로 분리했습니다.
- **📌 상세 답변:**
  - `topological_sort_commits(graph)`, `shortest_path(graph, start_hash, end_hash)`, `get_ancestors(graph, commit_hash)` 3개를 모두 **상태가 없는 순수 함수(Stateless Pure Functions)** 로 `minigit/traversal.py`에 분리했습니다.
  - 이 함수들은 `MiniGitRepository`의 브랜치·HEAD·사용자·CLI 입출력 포맷에 전혀 의존하지 않고, 오직 **`CommitGraph`의 공용 인터페이스**(`commits`, `children`, `has_commit()`, `get_commit()`, `build_undirected_adjacency()`)만 주입받아 동작합니다.
  - 따라서 CLI 실행, 단위 테스트(`tests/test_minigit.py`), 향후 다른 UI/API에서도 코드 수정 없이 그대로 재사용할 수 있습니다.

---

## - [ ] 주요 함수/클래스에 docstring/주석을 어떤 기준으로 작성했는지 설명할 수 있는가?

- **💡 쉬운 비유:** 문법을 그대로 번역하는 주석 대신, **"이 함수가 왜 존재하고, 얼마나 빠르며, 어떤 조건에서 막히는가"** 를 기록하는 설계 명세서 기준으로 작성했습니다.
- **📌 상세 답변:** 다음 **4가지 기준**으로 docstring과 주석을 작성했습니다.
  1. **단일 책임(역할) 명시:** 클래스·함수가 맡은 핵심 역할 (예: `CommitGraph` — *"해시맵(dict)으로 커밋을 O(1) 조회하고 DAG 비순환 규칙을 보장하는 그래프"*).
  2. **알고리즘 의도와 불변 조건:** 왜 이 구현을 선택했는지 (예: `merge_sort`의 `<=` 비교가 안정 정렬을 보장하는 이유, `shortest_path`의 거리 레이어별 DP 동률 처리 규칙).
  3. **시간복잡도 및 반환 계약:** `O(1)` 조회, `O(W)` 색인 갱신, 도달 불가 시 `None` 반환 등 호출자가 알아야 할 성능·반환 규칙.
  4. **예외 조건:** `add_commit()`의 중복 해시(`ValueError`), 부모 미존재(`KeyError`), 사이클 탐지(`ValueError`) 등 실패 조건 명시.
