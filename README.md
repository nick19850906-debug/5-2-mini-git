# 🌳 Mini Git (코디세이 미션 5-2)

Python 내장 정렬(`sorted`, `list.sort`)과 외부 그래프 라이브러리 없이 직접 구현한 **CLI 기반 Mini Git**입니다.  
DAG 커밋 그래프 · Kahn 위상 정렬 · 무방향 BFS 최단 경로 · 역색인 검색 · 정렬 3종 · 보너스(`DIFF`·`MERGE`·`BENCHMARK`)를 표준 라이브러리만으로 구현했습니다.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![stdlib only](https://img.shields.io/badge/dependencies-stdlib%20only-success)
![evaluate](https://img.shields.io/badge/evaluate--mission-6%2F6%20PASS-brightgreen)
![tests](https://img.shields.io/badge/unittest-7%20passed-brightgreen)

---

## 🚀 실행 및 검증 (Windows CMD)

```cmd
cd C:\Users\domod\5-2-
python main.py
```

| 목적 | 명령어 | 기대 결과 |
| :--- | :--- | :--- |
| ✅ 자동 채점 (AST 금지 API 포함) | `python scripts\evaluate-mission.py` | `TOTAL: 6/6 PASSED` |
| 🧪 단위 테스트 | `python -m unittest discover -s tests -v` | `Ran 7 tests ... OK` |
| 📊 정렬 성능 비교 (보너스) | `python scripts\benchmark_sort.py` | Merge / Quick / Insertion 비교표 |

---

## 🎬 라이브 시연 명령어 (`mini-git>`)

```text
init "Alice"
commit "Initial commit"
branch feature
switch feature
commit "Add login feature"
user "Bob"
commit "Fix login bug"
switch main
commit "Add payment feature"
merge feature
log
log --sort-by=author
search "login"
search --author=Bob
diff docs/samples/v1.txt docs/samples/v2.txt
benchmark 100 500 2000
quit
```

> `log`에 출력된 해시로 `path <h1> <h2>`, `ancestors <머지해시>`도 바로 시연할 수 있습니다.

---

## 🧱 모듈 구조

| 파일 | 역할 |
| :--- | :--- |
| `main.py` | CLI 대화형 REPL 진입점 (`mini-git>`) |
| `minigit/commit.py` | 커밋 5개 필수 필드 모델 + SHA-1 6자리 유일 해시 (`seq` + `nonce`) |
| `minigit/graph.py` | `dict` 해시맵 `O(1)` 커밋 저장소 + 중복 해시·DAG 사이클 차단 |
| `minigit/traversal.py` | 순수 함수 탐색 도구함 (`LOG` 위상 정렬 · `PATH` 무방향 BFS · `ANCESTORS` 부모 BFS) |
| `minigit/index.py` | 쓰기 시점 역색인 (`keyword_index`, `author_index`) 유지·검색 |
| `minigit/sorting.py` | 직접 구현 정렬 3종 (`merge_sort`, `quick_sort`, `insertion_sort`) + 벤치마크 |
| `minigit/diff.py` | `[보너스]` LCS 동적 계획법(DP) 기반 줄 단위 텍스트 비교 |
| `minigit/repository.py` | 브랜치 · `HEAD` · 현재 사용자 상태 관리 및 명령어 실행 (`parser.py` 연동) |

---

## 🧠 핵심 원리 요약

- **DAG 커밋 그래프:** 커밋은 과거 부모만 참조해 사이클이 없고, `MERGE` 커밋은 부모가 2개라 트리가 아닌 DAG입니다.
- **`LOG` (Kahn 위상 정렬):** `in_degree = 부모 수`가 0인 루트부터 꺼내며 자식 차수를 1씩 줄여 **부모가 항상 먼저** 출력됩니다.
- **`PATH` · `ANCESTORS` (BFS):** `PATH`는 무방향 BFS(`O(V+E)`)로 브랜치 간 최단 경로를 찾고(동률 시 사전순 최소, 불가 시 `No path`), `ANCESTORS`는 부모 방향 BFS + `visited`로 머지 다이아몬드 중복을 막습니다.
- **`SEARCH` (역색인):** 커밋 추가 즉시 단어·작성자를 해시맵에 등록해 전체 순회 `O(N×L)` 대신 **`O(1+K)`** 로 조회합니다.

### 직접 구현 정렬 3종 & 실측 성능 (Python 3.12)

| 알고리즘 | 평균 | 최악 | 안정 정렬 | `N=1,000` | `N=2,000` | `N=5,000` | 역할 |
| :--- | :---: | :---: | :---: | ---: | ---: | ---: | :--- |
| **Merge Sort** | `O(N log N)` | `O(N log N)` | ✅ | 1.97 ms | 5.07 ms | 12.33 ms | `LOG --sort-by` 기본 엔진 |
| **Quick Sort** | `O(N log N)` | `O(N²)` | ❌ | 1.70 ms | 3.36 ms | 9.77 ms | 3-way + median-of-3 |
| **Insertion Sort** | `O(N²)` | `O(N²)` | ✅ | 24.68 ms | **101.38 ms** | skipped (>3000) | 성능 대조군 |

> `skipped (>3000)`은 `O(N²)` 삽입 정렬의 시연 지연을 막기 위한 의도적 안전장치입니다.

---

## 📖 평가 대비 문서

- [📘 통합 스터디 가이드 (Git 원리 · Big-O · 꼬리질문 6선)](docs/integrated-study-guide.md)
- [🎤 1:1 라이브 시연 대본](docs/evaluation-script.md)
- 평가 20문항 상세 답변: [항목 1](evaluation/item1_features.md) · [항목 2](evaluation/item2_structure.md) · [항목 3](evaluation/item3_algorithms.md) · [항목 4](evaluation/item4_advanced.md)
