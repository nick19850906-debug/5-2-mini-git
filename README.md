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
log --sort-by=date
log --sort-by=author
search "login"
search --author=Bob
diff docs/samples/v1.txt docs/samples/v2.txt
benchmark 100 500 2000
quit
```

> `log`에 출력된 해시로 `path <h1> <h2>`, `ancestors <머지해시>`도 바로 시연할 수 있습니다.

---

## 🧱 모듈 구조 (책임 분리)

| 파일 | 역할 |
| :--- | :--- |
| `main.py` | CLI 대화형 REPL 진입점 (`mini-git>`) |
| `minigit/commit.py` | 커밋 5개 필수 필드 모델 + SHA-1 6자리 유일 해시 (`seq` + `nonce`) |
| `minigit/graph.py` | `dict` 해시맵 `O(1)` 커밋 저장소 + 중복 해시·DAG 사이클 차단 |
| `minigit/traversal.py` | 공용 BFS 엔진(`bfs_traverse`)·진입차수 헬퍼(`_compute_in_degrees`) 기반 탐색 모듈 (`LOG` · `PATH` · `ANCESTORS`) |
| `minigit/index.py` | 쓰기 시점 역색인 (`keyword_index`, `author_index`) 유지·검색 |
| `minigit/sorting.py` | 직접 구현 정렬 3종 (`merge_sort`, `quick_sort`, `insertion_sort`) + 벤치마크 |
| `minigit/diff.py` | `[보너스]` LCS 동적 계획법(DP) 기반 줄 단위 텍스트 비교 |
| `minigit/repository.py` | 브랜치(`branches`) · `HEAD(current_branch)` · 현재 사용자(`current_user`) 상태 관리 및 명령어 실행 (`parser.py` 연동) |

---

## 🧠 핵심 원리 요약

- **DAG 커밋 그래프 & 이력 불변성(Immutability):** 커밋은 생성 시점의 부모 해시(`parents`)와 메타데이터를 묶어 SHA-1 해시를 계산하는 **불변(Immutable) 스냅샷**입니다. 과거 커밋은 수정할 수 없고 이미 존재하는 과거 부모만 참조하므로 순환(사이클)이 불가능하며, `MERGE` 커밋은 부모가 2개 이상이라 트리가 아닌 **DAG(방향 비순환 그래프)** 입니다. 만약 과거 커밋을 변경하면 해시가 바뀌어 후손 커밋과의 참조 무결성(이력 불변성)이 깨지고, 사이클이 생기면 ① `LOG` 위상 정렬 불가(`in_degree=0` 없음), ② `ANCESTORS` 무한 루프, ③ 해시 인과관계 모순이 발생합니다.
- **탐색 로직 공통화 (`minigit/traversal.py`):** 큐·방문(`dist`)·거리 레벨 수집 로직을 공용 순수 함수 **`bfs_traverse(start_nodes, get_neighbors, stop_target)`** 로 추상화해 `PATH`(무방향 이웃 콜백)와 `ANCESTORS`(부모 방향 이웃 콜백)가 그대로 재사용하며, `LOG`는 공용 `_compute_in_degrees(graph)`로 진입차수를 계산합니다.
- **`LOG` (Kahn 위상 정렬):** `in_degree = 부모 수`가 0인 루트부터 꺼내며 자식 차수를 1씩 줄여 **부모가 항상 먼저** 출력됩니다. 동률 후보는 `(seq, hash)` 오름차순으로 안정적으로 결정합니다.
- **`PATH` · `ANCESTORS` (공용 BFS 재사용):** `PATH`는 무방향 `bfs_traverse`로 최단 거리(`O(V+E)`)를 구하고, 동률 시 거리 레이어별 DP로 `hash1->hash2->...` 사전순 최소 경로를 선택하며 도달 불가 시 `No path`를 출력합니다. `ANCESTORS`는 부모 방향 `bfs_traverse`로 머지 다이아몬드 중복 없이 가까운 조상부터 전부 출력합니다.
- **`SEARCH` (역색인):** 커밋 추가 즉시(Write-time) 메시지를 공백 분리·소문자 정규화·중복 제거해 `keyword_index`와 `author_index`(소문자 정규화)에 등록합니다. 커밋 10,000건 기준 전체 순회 `O(N×L)` 대비 **`O(1+K)`** 로 즉시 조회합니다.

### 직접 구현 정렬 3종 & 실측 성능 (Python 3.12)

| 알고리즘 | 평균 | 최악 | 안정 정렬 | `N=1,000` | `N=2,000` | `N=5,000` | 역할 |
| :--- | :---: | :---: | :---: | ---: | ---: | ---: | :--- |
| **Merge Sort** | `O(N log N)` | `O(N log N)` | ✅ (`<=`) | 1.97 ms | 5.07 ms | 12.33 ms | `LOG --sort-by=date\|author` 기본 엔진 |
| **Quick Sort** | `O(N log N)` | `O(N²)` | ❌ | 1.70 ms | 3.36 ms | 9.77 ms | 3-way + median-of-3 성능 비교 |
| **Insertion Sort** | `O(N²)` | `O(N²)` | ✅ | 24.68 ms | **101.38 ms** | skipped (>3000) | 성능 대조군 |

> - `--sort-by=date` 키: `(timestamp, seq, hash)` / `--sort-by=author` 키: `(author.lower(), author, seq, hash)` — 안정 병합 정렬로 동점자 기존 순서 유지.  
> - `skipped (>3000)`은 `O(N²)` 삽입 정렬의 시연 지연을 막기 위한 의도적 안전장치입니다.

---

## 📈 규모 확장(커밋 10배 이상) 시 구조별 병목 예측 및 개선 방향

데이터가 수만~수십만 건으로 10배 이상 커질 때 먼저 느려지는 구조별 병목과 자료구조·알고리즘 개선 전략입니다.

| 영역 (모듈) | 현재 구현의 병목 지점 | 예상 시간복잡도 병목 | 개선 방향 (자료구조 / 알고리즘) |
| :--- | :--- | :--- | :--- |
| **`LOG` 위상 정렬** (`traversal.py`) | `ready.pop(0)`(`O(V)`) + 후보 추가마다 `merge_sort(ready)` 반복 | 넓은 분기 그래프에서 최악 `O(V² log V)` | 직접 구현한 **최소 힙(Min-Heap)** 으로 교체 → **`O((V + E) log V)`** |
| **`PATH` 최단 경로** (`traversal.py`) | 호출마다 `build_undirected_adjacency()` 전체 재구축 + DP 경로 문자열 복사 | 호출당 `O(V + E)` 재구축 + 경로 메모리 증가 | `add_commit()` 시 **무방향 인접 리스트 점진적 유지** + **양방향 BFS & `prev` 포인터 역추적** |
| **`SEARCH` 역색인** (`index.py`) | 다중 키워드 검색 시 입력 순서대로 교집합 수행 + 단일 메모리 딕셔너리 집중 | 첫 단어 포스팅이 길면 불필요한 비교 증가 | **가장 짧은 포스팅 리스트(후보 적은 단어)부터 교집합**, 대규모 시 **샤딩/인덱스 분산 및 압축 포스팅 리스트** 적용 |
| **해시 충돌** (`commit.py`) | 6자리 16진수(`16⁶ ≈ 1,677만`)에서 수만 건 이상 시 생일 역설로 `nonce` 재시도 증가 | 충돌 빈도 상승 | 해시 길이를 **8~12자리(또는 40자리 전체 SHA-1)** 로 확장 |

---

## 🔑 해시 생성 방식 비교: 카운터 기반 ↔ 난수 기반 (테스트 · 재현성 · 디버깅)

| 비교 관점 | 카운터 기반 (결정적, Deterministic) | 난수 기반 (비결정적, Non-deterministic) |
| :--- | :--- | :--- |
| **테스트 용이성** | 동일 시나리오에서 해시가 항상 같아 고정 문자열 `assert` 단위 테스트 작성이 매우 쉬움 | 실행마다 해시가 달라져 고정값 비교 불가 → 시드(seed) 주입·모킹(mock) 또는 형식·관계 검증으로 테스트 재설계 필요 |
| **재현성** | `PATH` 최단 거리 동률 시 **사전순 선택 결과까지 100% 동일하게 재현** 가능 | 해시 대소 관계가 매 실행마다 바뀌어 `PATH` 동률 결과나 특정 경로 버그 재현이 까다로움 |
| **디버깅** | 생성 순서(`1, 2, 3...`)가 예측 가능해 로그 추적·원인 분석이 직관적 | 해시만으로 생성 순서를 알 수 없어 타임스탬프·별도 순번 로그에 의존해야 함 |
| **분산 환경 충돌** | 중앙 카운터 없이 여러 PC에서 동시 커밋 시 번호 충돌 위험 큼 | 중앙 조율 없이도 분산 환경 충돌 확률이 극도로 낮음 |

> **5-2 구현의 절충 전략 (`minigit/commit.py`):** 단조 증가 순번(`seq`)과 커밋 메타데이터(`author`, `timestamp`, `parents`, `message`)를 SHA-1 해싱하고, 충돌 시 `nonce`를 1씩 증가시키는 **결정적 해시 + 충돌 회피** 방식을 채택했습니다. 테스트 시 고정 `timestamp`를 주입하면 100% 재현되면서도 실제 Git과 유사한 6자리 유일 해시를 보장합니다.

---

## 📖 평가 대비 문서

- [📘 통합 스터디 가이드 (Git 원리 · Big-O · 꼬리질문 6선)](docs/integrated-study-guide.md)
- [🎤 1:1 라이브 시연 대본](docs/evaluation-script.md)
- 평가 20문항 상세 답변: [항목 1](evaluation/item1_features.md) · [항목 2](evaluation/item2_structure.md) · [항목 3](evaluation/item3_algorithms.md) · [항목 4](evaluation/item4_advanced.md)
