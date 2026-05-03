# OMX Repair Plan: VRPTW feasible=False 원인 분석 및 수정 계획

## 1. 현재 문제 요약

현재 프로젝트는 하계 학회 논문용 VRPTW 경량 배차 최적화 예비 실험으로, `Nearest Neighbor`, `Clarke-Wright Savings`, `Proposed Constraint-aware Heuristic` 3개 알고리즘만 비교한다. `python3 src/run_experiment.py --scenario all` 실행 결과는 정상 생성되었지만, `results/all_results.csv` 기준 Scenario A/B의 모든 행이 `feasible=False`이다.

핵심 관찰은 다음과 같다.

| 항목 | 현재 상태 | 의미 |
|---|---:|---|
| 고객 총 수요 | 24 | `data/customers_base.csv`의 C1~C10 demand 합계 |
| 차량 총 용량 | 24 | `data/vehicles.csv`의 차량 3대 × capacity 8 |
| 용량 여유 | 0 | 이론상 딱 맞지만 greedy 배정에는 매우 취약 |
| Scenario A | 시간창 위반 0, 미방문 1~2 | 완화 시간창에서도 주된 실패 원인은 미방문 |
| Scenario B | 시간창 위반 1~4, 미방문 1~2 | 미방문 + 시간창 위반이 함께 발생 |

현재 결과의 미방문 고객은 다음과 같다.

| Scenario | Algorithm | 미방문 고객 | 현재 route load |
|---|---|---|---|
| A/B | Nearest Neighbor | C10 | [7, 8, 6] |
| A/B | Clarke-Wright Savings | C8, C10 | [6, 6, 5] |
| A | Proposed | C9 | [8, 7, 7] |
| B | Proposed | C9 | [8, 7, 7] |

따라서 Scenario A를 논문용 결과표로 쓰려면 최소한 `모든 고객 방문 여부`와 `시간창 위반 여부`를 분리해 해석할 수 있어야 한다. 특히 Scenario A는 시간창이 완화되어 있으므로, 현재 `feasible=False`는 시간창 때문이 아니라 용량/배정 로직 때문에 발생한 결과로 보는 것이 타당하다.

## 2. 원인 가설

### 2.1 차량 capacity가 너무 타이트하다

- 전체 고객 수요 합계가 24이고 전체 차량 용량 합계도 24이다.
- 차량 3대가 각각 capacity 8이므로 전체 여유가 0이다.
- 이론상 모든 고객 방문이 가능하더라도, greedy 경로 생성에서는 남은 용량이 차량별로 조각나면 마지막 고객이 들어갈 차량이 없어진다.
- 예: Nearest Neighbor는 C10 demand 3을 남겼지만 기존 route load가 [7, 8, 6]이어서 남은 용량은 [1, 0, 2]로 분산된다. 총 잔여 용량은 3이지만 단일 차량 잔여 용량 3이 없어 C10을 추가할 수 없다.

### 2.2 미방문 고객은 시간창 때문이 아니라 후보 선택/차량 수 제한 때문에 발생한다

- NN과 Proposed는 후보 선택 시 `demand <= remaining_capacity`만 통과시키고, 후보가 없으면 해당 차량 경로를 종료한다.
- 이 방식은 전역 재배치나 후처리 없이 다음 차량으로 넘어가므로 마지막에 남은 고객이 어느 차량에도 들어가지 못할 수 있다.
- Savings는 모든 고객을 단독 route로 시작하지만, 병합 후 route 수가 차량 수보다 많으면 route 길이 기준으로 상위 3개만 선택하고 나머지 route를 버린다. 이 과정에서 C8, C10이 미방문으로 남는다.

### 2.3 시간창은 현재 hard constraint로 경로 생성을 막지 않는다

- `src/nearest_neighbor.py`는 거리와 용량만 보고 후보를 고르며 시간창을 고려하지 않는다.
- `src/savings.py`도 savings와 capacity만 보고 병합하며 시간창을 고려하지 않는다.
- `src/proposed_heuristic.py`는 `lateness`, `waiting`, `urgency`를 점수에 반영하지만, `arrival > tw_end` 후보를 금지하지 않는다.
- 따라서 시간창은 경로 생성의 hard constraint가 아니라, 주로 평가 단계의 위반 지표로 처리되고 있다.

### 2.4 feasible 정의가 논문 예비 실험 목적에는 너무 엄격하다

현재 `src/evaluator.py`의 `feasible`은 다음 조건을 모두 요구한다.

```text
unvisited_customers == 0
AND time_window_violations == 0
AND used_vehicles <= len(vehicles)
```

이 정의는 strict feasibility에는 적절하지만, 논문 예비 실험표에서 “모든 고객을 서비스했는가”와 “시간창 위반이 얼마나 발생했는가”를 분리해 보여주기에는 너무 압축적이다. 특히 시간창을 soft 평가 지표로 해석하려는 예비 실험에서는 `feasible=False` 하나만 있으면 실패 원인이 미방문인지, 시간창 위반인지, 차량 초과인지 구분되지 않는다.

### 2.5 evaluator.py의 time_window_violations 계산 방식

`src/evaluator.py`는 각 route에서 depot 출발 후 누적 시간을 계산하고, 고객 도착 시각이 `tw_end`보다 크면 `time_window_violations += 1`을 수행한다. 조기 도착은 `tw_start`까지 waiting을 추가한다.

이 방식의 특징은 다음과 같다.

- 늦은 도착 고객 수를 violation count로 센다.
- 위반 정도, 즉 몇 분/거리 단위만큼 늦었는지는 기록하지 않는다.
- 늦어도 고객은 `visited`에 추가된다.
- depot 복귀 시간이 차량 `end_time`을 넘는지는 현재 feasible 조건에 반영되지 않는다.
- route load가 vehicle capacity를 넘는지 evaluator에서 독립 검증하지 않는다.

따라서 `time_window_violations`는 “고객 미방문 사유”가 아니라 “방문한 고객 중 시간창 위반 수”로 해석해야 한다.

## 3. 파일별 점검 대상

| 파일 | 점검 대상 | 현재 판단 | 수정 방향 |
|---|---|---|---|
| `data/vehicles.csv` | capacity 8 × 3 | 총 용량 24로 수요 24와 동일, slack 없음 | 논문용 예비 실험에서는 capacity 10 검토 |
| `data/customers_base.csv` | demand 합계 | C1~C10 합계 24 | 유지, 단 capacity와 함께 표에 명시 |
| `data/scenario_a_time_windows.csv` | 완화 시간창 | 현재 A는 violation 0 | A는 “soft TW 위반 없음” 기준 결과표 확보 대상 |
| `data/scenario_b_time_windows.csv` | 엄격 시간창 | violation 발생 | B는 엄격 조건 스트레스 시나리오로 해석 |
| `src/evaluator.py` | feasible, TW violation, capacity 검증 | feasible이 strict하고 capacity_feasible 별도 없음 | `served_all`, `capacity_feasible`, `strict_feasible` 분리 계획 |
| `src/run_experiment.py` | 결과 CSV 컬럼 | feasible 단일 컬럼 중심 | 신규 지표 컬럼 추가 계획 |
| `src/nearest_neighbor.py` | 후보 선택 | 용량 가능 후보 중 nearest, TW 무시 | capacity 10 후 모든 고객 방문 여부 검증; TW는 지표로 유지 |
| `src/savings.py` | 병합/차량 제한 | route 초과 시 일부 route 삭제 | route 삭제가 미방문 원인임을 문서화하고 후처리 검토 |
| `src/proposed_heuristic.py` | 후보 점수 | lateness penalty는 있으나 hard 배제 아님, capacity_penalty=0 | soft TW 평가 의도 명시, capacity slack 확보 후 비교 |
| `results/*.csv` | 결과표 | 모든 feasible False | 수정 후 새 컬럼과 성공 기준으로 재생성 |
| `docs/result_summary.md` | 논문용 요약 | 현재는 실패 결과 요약 | 수정 후 결과표/해석 갱신 |

## 4. 수정 계획

### 원칙

1. 알고리즘 범위는 확장하지 않는다: NN / Savings / Proposed 3개만 유지한다.
2. 외부 최적화 솔버나 메타휴리스틱은 추가하지 않는다.
3. 시간창 위반은 고객 미방문 사유가 아니라 평가 지표로 기록한다.
4. `feasible`은 논문 표에서 해석 가능한 하위 지표로 분해한다.
5. Scenario A는 최소한 모든 고객 방문과 capacity feasible을 만족하는 결과표를 목표로 한다.

### RALPLAN-DR 요약

#### Principles

- 최소 수정: 데이터/평가 정의/결과 컬럼 중심으로 고친다.
- 해석 가능성: `feasible=False`를 단일 실패 플래그로 방치하지 않는다.
- 논문 재현성: 명령어와 성공 기준을 문서화한다.
- 비교 공정성: 세 알고리즘에 동일한 차량 조건과 동일 evaluator를 적용한다.

#### Decision Drivers

1. Scenario A를 논문 예비 결과표로 사용할 수 있어야 한다.
2. 미방문 고객과 시간창 위반을 분리해 설명할 수 있어야 한다.
3. 알고리즘 범위 확장 없이 짧은 기간 내 재실행 가능해야 한다.

#### Viable Options

| 옵션 | 내용 | 장점 | 단점 | 판단 |
|---|---|---|---|---|
| A | 차량 capacity를 8에서 10으로 완화하고 feasible 지표 분리 | 가장 작고 재현 쉬운 수정, greedy 미방문 완화 가능 | 용량 조건이 완화되므로 논문에 명시 필요 | 1순위 |
| B | capacity 8 유지 + 후처리 재배치 로직 추가 | 타이트 용량 실험 유지 | 사실상 알고리즘 개선 폭이 커지고 범위 확장 논란 | 보류 |
| C | 시간창을 hard constraint로 후보 배제 | strict VRPTW에 가까움 | Scenario A/B 모두 방문 실패가 더 늘 수 있음 | 현재 목적에는 부적합 |
| D | feasible 정의만 바꾸고 route 생성은 유지 | 표 해석은 쉬워짐 | 미방문 문제가 해결되지 않음 | 단독 적용 불가 |

### 구체 수정 순서

1. **데이터 조건 완화 검토**
   - `data/vehicles.csv`의 capacity를 8에서 10으로 조정하는 안을 우선 검토한다.
   - 총 차량 용량은 30, 고객 총 수요는 24가 되어 slack 6이 생긴다.
   - 이 변경은 알고리즘 추가가 아니라 실험 시나리오 파라미터 조정으로 문서화한다.

2. **평가 지표 분리**
   - `src/evaluator.py`에서 다음 지표를 추가하는 계획을 세운다.
     - `served_all = (unvisited_customers == 0)`
     - `capacity_feasible = 모든 route load <= 해당 vehicle capacity`
     - `strict_feasible = served_all AND capacity_feasible AND time_window_violations == 0`
     - `feasible = served_all AND capacity_feasible`
   - 이때 `time_window_violations`는 feasible 실패 원인이 아니라 별도 평가 지표로 둔다.
   - 기존 `feasible`의 의미가 바뀌므로 `strict_feasible`을 함께 제공해 기존 strict 해석도 보존한다.

3. **capacity 검증 명시화**
   - 현재 알고리즘은 capacity 초과를 대체로 생성 단계에서 막지만, evaluator가 독립 검증하지 않는다.
   - 결과표 신뢰성을 위해 evaluator에서 route별 load와 capacity 초과 여부를 재계산하도록 계획한다.
   - 추가 후보 컬럼: `max_route_load`, `capacity_violations` 또는 `capacity_feasible`.

4. **미방문 원인 방지 최소 조치**
   - capacity 10 조정 후 NN/Proposed는 후보 여유가 늘어 모든 고객 방문 가능성이 높다.
   - Savings는 route 수가 차량 수보다 많을 때 route를 삭제하는 현 구현 때문에, capacity 10만으로도 병합이 충분한지 재검증해야 한다.
   - capacity 10으로도 Savings 미방문이 남으면, 알고리즘 범위 확장이 아닌 “남은 단독 route를 기존 route에 capacity 내 삽입 가능한지 확인하는 후처리”를 Plan B로 둔다.

5. **시간창 해석 정리**
   - NN/Savings는 시간창 미고려 baseline으로 유지한다.
   - Proposed는 시간창-aware scoring heuristic으로 유지하되, hard constraint 알고리즘이라고 쓰지 않는다.
   - 논문 표에서는 `time_window_violations` 또는 `strict_feasible`로 시간창 품질을 비교한다.

6. **결과표 컬럼 갱신**
   - 최소 결과 컬럼 후보:
     - `scenario`
     - `algorithm`
     - `total_distance`
     - `used_vehicles`
     - `served_all`
     - `capacity_feasible`
     - `time_window_violations`
     - `strict_feasible`
     - `feasible`
     - `unvisited_customers`
     - `runtime_sec`
   - 논문 본문에서는 `feasible`을 “모든 고객 방문 및 차량 용량 만족”으로 정의하고, 시간창은 별도 위반 지표와 `strict_feasible`로 해석한다.

## 5. 실행 검증 명령

수정 단계에서 사용할 검증 명령은 다음과 같다.

```bash
# 1. 전체 실험 재실행
python3 src/run_experiment.py --scenario all

# 2. 결과 CSV 확인
cat results/all_results.csv
cat results/scenario_a_results.csv
cat results/scenario_b_results.csv

# 3. route JSON 확인
cat results/scenario_a_routes.json
cat results/scenario_b_routes.json

# 4. 고객 수요와 차량 용량 합계 재확인
python3 - <<'PY'
import pandas as pd
customers = pd.read_csv('data/customers_base.csv')
vehicles = pd.read_csv('data/vehicles.csv')
print('total_demand =', customers.loc[customers.customer_id != 'D0', 'demand'].sum())
print('total_capacity =', vehicles['capacity'].sum())
print('vehicle_capacity =', vehicles['capacity'].tolist())
PY

# 5. 논문용 성공 기준 자동 점검 예시
python3 - <<'PY'
import pandas as pd
r = pd.read_csv('results/scenario_a_results.csv')
required = {'served_all', 'capacity_feasible', 'strict_feasible', 'feasible'}
print('columns_ok =', required.issubset(r.columns))
print(r[['algorithm', 'unvisited_customers', 'time_window_violations', 'served_all', 'capacity_feasible', 'strict_feasible', 'feasible']])
print('scenario_a_paper_ready =', (r['served_all'].all() and r['capacity_feasible'].all()))
PY
```

## 6. 논문용 결과표 성공 기준

Scenario A를 논문용 예비 결과표로 사용하기 위한 최소 성공 기준은 다음과 같다.

1. **모든 고객 방문**
   - Scenario A의 모든 알고리즘에서 `unvisited_customers == 0`.
   - 또는 적어도 Proposed가 `unvisited_customers == 0`이고, baseline의 미방문은 한계로 명확히 표기한다. 단, 논문 표의 안정성을 위해 세 알고리즘 모두 0을 목표로 한다.

2. **차량 용량 초과 없음**
   - 모든 route load가 해당 vehicle capacity 이하.
   - `capacity_feasible == True`.

3. **feasible 해석 가능**
   - `feasible = served_all AND capacity_feasible`로 정의한다.
   - `strict_feasible = served_all AND capacity_feasible AND time_window_violations == 0`를 별도로 둔다.

4. **시간창 위반은 별도 지표로 제시**
   - Scenario A는 완화 조건이므로 `time_window_violations == 0` 또는 매우 낮은 값을 기대한다.
   - Scenario B는 엄격 시간창 스트레스 시나리오로 보고, 위반 수를 알고리즘 비교 지표로 해석한다.

5. **재현 가능성**
   - `python3 src/run_experiment.py --scenario all`로 결과 파일이 다시 생성되어야 한다.
   - `results/all_results.csv`에 신규 컬럼이 포함되어야 한다.
   - `docs/result_summary.md` 갱신 시 feasibility 정의 변경과 capacity 변경을 명시해야 한다.

## 7. 실패 시 플랜 B

capacity를 10으로 조정하고 평가 지표를 분리했는데도 Scenario A에서 미방문 고객이 남는 경우 다음 순서로 대응한다.

1. **Savings 후처리만 최소 추가**
   - route 수가 차량 수보다 많을 때 단순히 route를 삭제하지 않는다.
   - 삭제 예정 route의 고객을 기존 route 중 capacity 내 삽입 가능한 위치에 넣을 수 있는지 확인한다.
   - 삽입 기준은 추가 거리 최소화로 제한하고, 새 알고리즘으로 포장하지 않는다.

2. **NN/Proposed의 마지막 고객 삽입 후처리**
   - greedy 종료 후 unvisited가 있으면 기존 route별 잔여 capacity를 확인한다.
   - 삽입 가능한 route가 있으면 추가 거리 최소 위치에 삽입한다.
   - capacity 초과 삽입은 금지한다.

3. **논문 해석 플랜 B**
   - 세 알고리즘 모두 완전 방문이 어렵다면, Scenario A 결과표를 “타이트 capacity 조건의 실패 분석”으로 낮춰 사용한다.
   - 본문에는 `served_all`, `capacity_feasible`, `time_window_violations`, `strict_feasible`을 모두 제시해 실패 원인을 투명하게 설명한다.
   - Proposed만 개선된 경우에는 “제안 휴리스틱의 방문 완성도 개선” 중심으로 제한적으로 주장한다.

## ADR

### Decision

우선 수정 방향은 `vehicles capacity 8 → 10` 실험 조건 완화와 evaluator 결과 지표 분리이다. 시간창 위반은 고객 미방문 사유가 아니라 별도 평가 지표로 기록하고, `feasible`과 `strict_feasible`을 분리한다.

### Drivers

- Scenario A를 논문용 예비 결과표로 사용할 수 있어야 한다.
- 미방문 고객, capacity 위반, 시간창 위반 원인을 분리해야 한다.
- 외부 솔버나 새 알고리즘 없이 현재 3개 휴리스틱 범위 안에서 해결해야 한다.

### Alternatives considered

- capacity 8 유지 후 복잡한 재배치 로직 추가: 알고리즘 범위 확장처럼 보일 수 있어 우선순위에서 제외한다.
- 시간창을 hard constraint로 후보 배제: 현재 목적은 논문용 예비 비교표 확보이며, hard 배제는 미방문을 더 늘릴 수 있어 보류한다.
- feasible 정의만 완화: 미방문 문제를 실제로 해결하지 못하므로 단독 적용하지 않는다.

### Why chosen

capacity 10 조정은 가장 작은 실험 파라미터 변경이며, 총 수요 24 대비 총 용량 30으로 실험 여유를 확보한다. 지표 분리는 결과 해석 가능성을 높이고, 기존 strict 해석은 `strict_feasible`로 보존한다.

### Consequences

- 논문에는 capacity 변경 사실과 feasible 정의를 명확히 써야 한다.
- Scenario B는 strict feasibility보다 시간창 위반 비교 지표로 해석될 가능성이 높다.
- Savings는 route 삭제 로직 때문에 capacity 완화 후에도 별도 후처리 검토가 필요할 수 있다.

### Follow-ups

- 수정 후 `results/all_results.csv` 신규 컬럼을 확인한다.
- `docs/result_summary.md`에는 capacity, `served_all`, `capacity_feasible`, `strict_feasible` 정의를 반영한다.
- 최종 논문 표에는 `feasible` 단일 컬럼보다 `served_all`, `capacity_feasible`, `time_window_violations`, `strict_feasible`을 함께 제시한다.
