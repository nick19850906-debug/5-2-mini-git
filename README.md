<div align="center">

# 🌳 Mini Git

**CLI 기반 버전 관리 프로그램 · 코디세이 미션 5-2**

내장 정렬(`sorted`, `list.sort`)과 그래프 라이브러리 없이 직접 구현한<br>
DAG 커밋 그래프 · 위상 정렬 · BFS 최단 경로 · 역색인 · 정렬 3종 · LCS Diff

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![stdlib only](https://img.shields.io/badge/dependencies-stdlib%20only-success)
![evaluate](https://img.shields.io/badge/evaluate--mission-6%2F6%20PASS-brightgreen)
![tests](https://img.shields.io/badge/unittest-7%20passed-brightgreen)
![no sorted()](https://img.shields.io/badge/sorted()%20%2F%20.sort()-0%20uses-orange)

[🚀 실행](#run) · [🎬 시연](#demo) · [🧱 구조](#structure) · [⌨️ 명령어](#commands) · [🧠 원리](#theory) · [📊 성능](#benchmark)

</div>

---

<a id="run"></a>

## 🚀 실행 방법 (Windows CMD)

```cmd
cd C:\Users\domod\5-2-
python main.py
```

| 목적 | 명령어 | 기대 결과 |
| :--- | :--- | :--- |
| ✅ 자동 채점 | `python scripts\evaluate-mission.py` | `TOTAL: 6/6 PASSED` |
| 🧪 단위 테스트 | `python -m unittest discover -s tests -v` | `Ran 7 tests ... OK` |
| 📊 정렬 성능 비교 | `python scripts\benchmark_sort.py` | Merge / Quick / Insertion 표 |

---

<a id="demo"></a>

## 🎬 30초 시연 한눈에 보기

`mini-git>` 프롬프트에 아래 명령을 차례로 입력하면 **브랜치 분기 → 작업 → 병합**이 만들어집니다.

```text
init "Alice"                 commit "Initial commit"
branch feature               switch feature
commit "Add login feature"   user "Bob"
commit "Fix login bug"       switch main
commit "Add payment feature" merge feature
```

만들어진 커밋 그래프 (`MERGE`로 부모가 2개인 커밋이 생겨 **트리가 아닌 DAG**가 됩니다):

```mermaid
gitGraph
  commit id: "Initial commit"
  branch feature
  checkout feature
  commit id: "Add login feature"
  commit id: "Fix login bug"
  checkout main
  commit id: "Add payment feature"
  merge feature id: "Merge feature"
```

<details>
<summary><b>▶ 실제 출력 펼쳐보기</b> (해시는 실행 시각에 따라 달라집니다)</summary>

```text
mini-git> log
commit 787692 (Alice, 2026-12-19 12:26:38) [main]
Initial commit
commit 53ad43 (Alice, 2026-12-19 12:26:38) [feature]
Add login feature
commit b3ce5e (Bob, 2026-12-19 12:26:38) [feature]
Fix login bug
commit cbb13c (Bob, 2026-12-19 12:26:38) [main]
Add payment feature
commit ca9917 (Bob, 2026-12-19 12:26:38) [main] (merge: cbb13c + b3ce5e)
Merge branch 'feature' into main

mini-git> search "login"
Found 2 commits:
- 53ad43: Add login feature (Alice, 2026-12-19 12:26:38)
- b3ce5e: Fix login bug (Bob, 2026-12-19 12:26:38)

mini-git> status
Current user: Bob
Current branch: main
HEAD commit: ca9917
Total commits: 5
    feature -> b3ce5e
  * main -> ca9917
```

</details>

---

<a id="structure"></a>

## 🧱 프로젝트 구조

```mermaid
flowchart LR
  CLI["main.py<br/>CLI REPL"] --> REPO["repository.py<br/>브랜치 · HEAD · 사용자<br/>명령 실행 엔진"]
  REPO --> PARSER["parser.py<br/>따옴표 인식 파서"]
  REPO --> GRAPH["graph.py<br/>DAG 저장소<br/>dict O(1) 조회"]
  REPO --> INDEX["index.py<br/>역색인"]
  REPO --> TRAV["traversal.py<br/>위상 정렬 · BFS"]
  REPO --> SORT["sorting.py<br/>Merge · Quick · Insertion"]
  REPO --> DIFF["diff.py<br/>LCS Diff"]
  TRAV --> GRAPH
  TRAV --> SORT
  GRAPH --> COMMIT["commit.py<br/>Commit 5필드<br/>SHA-1 유일 해시"]
  INDEX --> COMMIT
```

<details>
<summary><b>📁 폴더 트리 펼쳐보기</b></summary>

```text
5-2-/
├── main.py                 # CLI REPL 진입점 (mini-git> 프롬프트)
├── minigit/
│   ├── commit.py           # Commit 모델(5개 필수 필드) 및 SHA-1 기반 유일 해시 생성
│   ├── graph.py            # DAG 커밋 저장소 (dict O(1) 조회 + 사이클/중복 차단)
│   ├── traversal.py        # 위상 정렬(Kahn), 최단 경로(무방향 BFS+DP), 조상 탐색(BFS)
│   ├── index.py            # 역색인 (keyword -> hashes, author -> hashes)
│   ├── sorting.py          # 직접 구현 정렬 3종 (Merge / Quick / Insertion) + 벤치마크
│   ├── diff.py             # [보너스 1] LCS DP 기반 줄 단위 텍스트 Diff
│   ├── parser.py           # Windows 경로 안전 따옴표 인식 CLI 파서
│   └── repository.py       # 브랜치/HEAD/사용자 상태 관리 및 명령어 실행 엔진
├── evaluation/             # 평가 항목 1~4 (20문항) 핵심 정리
│   ├── item1_features.md   # 항목 1: 기본 기능 동작 및 시연
│   ├── item2_structure.md  # 항목 2: 설계 및 모듈 책임 분리
│   ├── item3_algorithms.md # 항목 3: DAG · 위상 정렬 · BFS · 정렬 · 역색인 원리
│   └── item4_advanced.md   # 항목 4: 확장성 병목 · 방향 변경 · 우선순위 위상 정렬 · 해시 비교
├── docs/
│   ├── evaluation-script.md     # 1:1 라이브 시연 대본
│   ├── integrated-study-guide.md # 비전공자 통합 스터디 가이드 (Big-O · 꼬리질문 6선)
│   └── samples/                 # DIFF 비교용 샘플 파일 (v1.txt, v2.txt)
├── scripts/
│   ├── evaluate-mission.py  # AST 금지 API 검사 + 전체 요구사항 자동 채점기
│   └── benchmark_sort.py    # [보너스 3] 정렬 알고리즘 성능 비교 스크립트
└── tests/
    └── test_minigit.py      # 단위 테스트 + AST 제약 검증 + REPL 통합 테스트
```

</details>

---

<a id="commands"></a>

## ⌨️ 지원 명령어

> 대소문자는 구분하지 않으며, 공백이 들어간 인자는 따옴표로 감쌉니다.

| 분류 | 명령어 | 설명 | 사용 알고리즘 |
| :--- | :--- | :--- | :--- |
| 🗂️ 저장소 | `INIT <user_name>` | 저장소 초기화, `main` 브랜치·`HEAD`·작성자 설정 | — |
| 🌿 브랜치 | `BRANCH <branch_name>` | 현재 `HEAD` 커밋을 가리키는 새 브랜치 생성 | — |
| | `SWITCH <branch_name>` | `HEAD`를 지정 브랜치로 전환 | — |
| 💾 커밋 | `COMMIT <message>` | `HEAD`를 부모로 새 커밋 생성 + 역색인 갱신 | SHA-1 해시 |
| 📜 로그 | `LOG` | 부모 커밋이 항상 자식보다 먼저 출력 | Kahn 위상 정렬 |
| | `LOG --sort-by=date\|author` | 날짜 / 작성자 기준 정렬 | `merge_sort` |
| 🧭 탐색 | `PATH <commit1> <commit2>` | 무방향 최단 경로 (동률 시 사전순 최소, 없으면 `No path`) | BFS + DP |
| | `ANCESTORS <commit_hash>` | 도달 가능한 모든 조상을 중복 없이 출력 | BFS + `visited` |
| 🔎 검색 | `SEARCH <keyword>` | 키워드 검색 (다중 키워드 교집합) | 역색인 |
| | `SEARCH --author=<name>` | 작성자 검색 | 역색인 |
| 🎁 보너스 | `DIFF <file1> <file2>` | 줄 단위 비교 (`+` / `-` / ` `) | LCS DP |
| | `MERGE <branch_name>` | 두 브랜치 HEAD를 부모로 갖는 merge commit 생성 | — |
| | `BENCHMARK [n1 n2 ...]` | 정렬 3종 실행 시간 비교 | Merge · Quick · Insertion |
| ⚙️ 편의 | `USER <name>` · `STATUS` · `EXIT`/`QUIT` | 작성자 변경 · 상태 요약 · 종료 | — |

---

<a id="theory"></a>

## 🧠 핵심 원리 5가지

### 1️⃣ DAG 구조

커밋은 **과거의 부모만** 가리키므로 고리(사이클)가 생길 수 없고, 머지 커밋은 부모가 **2개**라서 트리가 아닌 **DAG(방향 비순환 그래프)**입니다.

```mermaid
flowchart BT
  B["Add login feature"] --> A["Initial commit"]
  C["Fix login bug"] --> B
  D["Add payment feature"] --> A
  M(["Merge feature<br/>부모 2개"]) --> D
  M --> C
  style M fill:#fde68a,stroke:#d97706
```

### 2️⃣ 위상 정렬 — `LOG`

`in_degree = 부모 수`로 두고, **0인 커밋부터 꺼내며** 자식들의 `in_degree`를 1씩 줄입니다 (Kahn 알고리즘).

```mermaid
flowchart LR
  S1["① in_degree 계산<br/>(= 부모 수)"] --> S2["② in_degree = 0<br/>루트를 대기열에"]
  S2 --> S3["③ 꺼내서 출력"]
  S3 --> S4["④ 자식 in_degree − 1"]
  S4 --> S5{"0이 된 자식?"}
  S5 -- 예 --> S2
  S5 -- 대기열 빔 --> S6["✅ 부모가 항상 먼저"]
```

### 3️⃣ 최단 경로 & 조상 — `PATH` · `ANCESTORS`

모든 간선 길이가 1인 **무방향** 그래프로 보고 BFS(`O(V+E)`)로 최단 경로를 찾습니다. 무방향이기 때문에 서로 다른 브랜치의 커밋도 공통 조상을 거쳐 연결됩니다.

```mermaid
flowchart LR
  B["Add login feature"] ==>|1| A["Initial commit"] ==>|2| D["Add payment feature"]
  B -.- C["Fix login bug"] -.- M["Merge"] -.- D
  style A fill:#bbf7d0,stroke:#16a34a
  style B fill:#bbf7d0,stroke:#16a34a
  style D fill:#bbf7d0,stroke:#16a34a
```

> `PATH <login> <payment>` → 굵은 선(2칸)이 점선(3칸)보다 짧아서 선택됩니다. `ANCESTORS`는 부모 방향 BFS + `visited` 집합으로 머지 다이아몬드에서도 중복 없이 모든 조상을 모읍니다.

### 4️⃣ 직접 구현 정렬

| 알고리즘 | 최선 | 평균 | 최악 | 안정 정렬 | 역할 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| 🥇 **Merge Sort** | `O(N log N)` | `O(N log N)` | `O(N log N)` | ✅ | `LOG --sort-by` 기본 엔진 |
| ⚡ Quick Sort | `O(N log N)` | `O(N log N)` | `O(N²)` | ❌ | 3-way 분할 + median-of-3 |
| 🐢 Insertion Sort | `O(N)` | `O(N²)` | `O(N²)` | ✅ | 성능 비교 대조군 |

### 5️⃣ 역색인 — `SEARCH`

커밋할 때 메시지를 공백 분리·소문자 정규화해서 `keyword_index`와 `author_index`에 바로 적어 둡니다. 책 뒤의 **찾아보기**처럼 키워드로 커밋 목록을 바로 꺼냅니다.

```mermaid
flowchart LR
  Q["SEARCH login"] --> K{{"keyword_index"}}
  K -->|"login"| H1["53ad43"]
  K -->|"login"| H2["b3ce5e"]
```

| 방식 | 시간복잡도 | 커밋이 10배 늘면 |
| :--- | :---: | :--- |
| 🐌 전체 순회 검색 | `O(N × L)` | 검색 시간도 약 10배 |
| 🚀 역색인 검색 | `O(1 + K)` | 결과 수 `K`에만 비례 |

---

## 🎁 보너스 1: `DIFF` 실행 예시

```diff
--- docs/samples/v1.txt
+++ docs/samples/v2.txt
- def greet(name):
-     message = "Hello, " + name
+ def greet(name, enthusiastic=False):
+     message = f"Hello, {name}"
+     if enthusiastic:
+         message += "!"
      print(message)
      return message
Summary: +4 added, -2 deleted, =2 unchanged
```

---

<a id="benchmark"></a>

## 📊 보너스 3: 정렬 알고리즘 성능 실측

> Python 3.12, seed=42 기준

```mermaid
xychart-beta
  title "N에 따른 실행 시간 (ms)"
  x-axis "Input N" [100, 500, 1000, 2000]
  y-axis "ms" 0 --> 110
  line [0.161, 0.926, 1.971, 5.070]
  line [0.114, 0.683, 1.695, 3.357]
  line [0.233, 6.559, 24.683, 101.383]
```

<sub>아래쪽 두 선(거의 겹침) = Merge · Quick Sort / 가파르게 치솟는 선 = Insertion Sort</sub>

| Input N | Merge Sort (ms) | Quick Sort (ms) | Insertion Sort (ms) |
| ---: | ---: | ---: | ---: |
| 100 | 0.161 | 0.114 | 0.233 |
| 500 | 0.926 | 0.683 | 6.559 |
| 1,000 | 1.971 | 1.695 | 24.683 |
| 2,000 | 5.070 | 3.357 | **101.383** |
| 5,000 | 12.325 | 9.770 | skipped (>3000) |

> [!NOTE]
> N이 1,000 → 2,000으로 **2배** 늘 때 Insertion Sort(`O(N²)`)는 약 **4.1배**, Merge·Quick Sort(`O(N log N)`)는 약 **2~2.6배** 늘어나는 데 그칩니다.

---

<div align="center">

📖 평가 대비 자료: [📘 통합 스터디 가이드](docs/integrated-study-guide.md) · [시연 대본](docs/evaluation-script.md) · [항목 1](evaluation/item1_features.md) · [항목 2](evaluation/item2_structure.md) · [항목 3](evaluation/item3_algorithms.md) · [항목 4](evaluation/item4_advanced.md)

</div>
