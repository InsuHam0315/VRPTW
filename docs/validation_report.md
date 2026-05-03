# Validation Report

## 1. 실행 성공 여부

다음 명령 모두 정상적으로 실행되었습니다.

- `python3 src/run_experiment.py --scenario A`
- `python3 src/run_experiment.py --scenario B`
- `python3 src/run_experiment.py --scenario all`

모든 실행에서 결과 파일이 생성되었으며, 추가적인 에러는 발생하지 않았습니다.

## 2. 생성된 파일 목록

- `results/scenario_a_results.csv`
- `results/scenario_b_results.csv`
- `results/all_results.csv`
- `results/scenario_a_routes.json`
- `results/scenario_b_routes.json`
- `docs/result_summary.md`

## 3. Scenario A 결과 요약

| Algorithm | Total Distance | Used Vehicles | Time Window Violations | Unvisited Customers | Feasible |
|---|---|---|---|---|---|
| Nearest Neighbor | 381.75 | 3 | 0 | 1 | False |
| Clarke-Wright Savings | 314.11 | 3 | 0 | 2 | False |
| Proposed Constraint-aware Heuristic | 388.64 | 3 | 0 | 1 | False |

시나리오 A에서는 시간창 위반은 없었으나, 모든 알고리즘에서 한두 명의 고객이 미방문 상태였습니다.

## 4. Scenario B 결과 요약

| Algorithm | Total Distance | Used Vehicles | Time Window Violations | Unvisited Customers | Feasible |
|---|---|---|---|---|---|
| Nearest Neighbor | 381.75 | 3 | 4 | 1 | False |
| Clarke-Wright Savings | 314.11 | 3 | 1 | 2 | False |
| Proposed Constraint-aware Heuristic | 419.08 | 3 | 1 | 1 | False |

시나리오 B에서는 시간창 제약이 더 엄격해졌고, 특히 Nearest Neighbor에서 시간창 위반이 많이 발생했습니다.

## 5. feasible=False가 발생한 원인 분석

`evaluator.py`에서 `feasible`는 다음 세 가지가 모두 참일 때만 `True`가 됩니다.

- `unvisited_customers == 0`
- `time_window_violations == 0`
- `used_vehicles <= len(vehicles)`

따라서 시나리오 A/B 모두 `feasible=False`인 이유는 주로 `unvisited_customers > 0`이거나 `time_window_violations > 0`이기 때문입니다. 실제로 사용 차량 수는 모두 3대로 제한 이하였으므로, `used_vehicles` 조건은 문제되지 않았습니다.

## 6. 미방문 고객 발생 원인 분석

### 원인 요약

- 전체 고객 수요 합계는 24이고, 전체 차량 용량 합계도 24입니다.
- 즉, 차량 용량이 전체 수요를 딱 맞추며 여유가 전혀 없습니다.
- 알고리즘은 Greedy 또는 합병 방식으로 경로를 구성하므로, 운행 순서에 따라 특정 고객이 마지막에 배정되지 못할 수 있습니다.

### 구체적 상황

- `Nearest Neighbor`는 경로마다 남은 용량을 고려하지만, 후속 고객 배치를 전역적으로 최적화하지 않기 때문에 마지막 고객이 용량 부족으로 남습니다.
- `Clarke-Wright Savings`는 병합 후 용량 초과를 막지만, 병합 전략으로 인해 일부 고객이 별도 경로로 분리되어 차량 수 3대 내에 모두 수용되지 못할 수 있습니다.
- `Proposed Constraint-aware Heuristic`도 용량 초과 고객을 후보에서 제외하고 있지만, 초기 경로 세팅이 잘못되면 일부 고객을 포함할 수 있는 여유를 남기지 못합니다.

### 결과 확인

시나리오 A/B 모두에서 생성된 경로는 9개 고객만 할당되고, 1~2개 고객이 미방문 상태였습니다. 이는 용량 합계가 딱 맞는 상황에서 경로 구성 순서에 민감한 설계 때문입니다.

## 7. 시간창 처리 방식 분석

- `Nearest Neighbor`와 `Clarke-Wright Savings`는 경로 생성 단계에서 시간창을 고려하지 않습니다.
- `Proposed Constraint-aware Heuristic`는 후보 점수에 `lateness`와 `waiting`을 포함하지만, 시간창 위반 가능성을 사전 배제하지는 않습니다.
- 실제 시간창 위반 여부는 `evaluator.py`에서 평가 단계에만 계산됩니다.

따라서 현재 구현은 시간창 위반을 후보 제외 기준으로 사용하지 않으며, 결과적으로 시간창 제약을 만족하는 경로를 보장하지 않습니다.

## 8. 차량 용량 설정이 적절한지 분석

- 전체 수요와 전체 용량이 동일하므로 용량 설정은 매우 타이트합니다.
- 이 구성은 이론적으로는 가능한 배차를 만들 수 있으나, 휴리스틱 알고리즘에는 여유가 거의 없어서 미방문 고객이 발생하기 쉽습니다.
- 논문 예비 실험의 목적이라면 "용량이 타이트한 중소 물류회사 상황"을 보여주는 의도적인 설정으로 볼 수 있습니다. 그러나 결과를 논문에 사용할 때는 이 점을 명확히 해야 합니다.

## 9. 논문용 결과표로 사용하기 전에 수정해야 할 사항

- 현재 경로 생성 알고리즘이 모든 고객을 방문하지 못하는 상황이 있으므로, 결과를 그대로 논문용 비교표로 쓰기에는 적절하지 않습니다.
- 특히 `scenario_a_results.csv`와 `scenario_b_results.csv`의 `feasible` 값이 모두 `False`이므로, "적용 가능성 확인" 단계로 해석해야 합니다.
- `docs/result_summary.md`에 기술된 해석은 안전하지만, 결과표에는 "미방문 고객"과 "시간창 위반"을 함께 명시해야 합니다.
- `feasible` 정의가 매우 엄격하므로, 논문에서 이 정의를 그대로 쓸 경우 "엄격한 feasibility 기준"임을 명시하는 것이 필요합니다.

## 10. 권장 수정안

1. **미방문 고객 원인 추가 분석**
   - 현재 용량이 딱 맞는 설정에서는 차량 별 배분 순서가 결과에 큰 영향을 미칩니다.
   - 알고리즘 구현 단계에서 고객 배치 순서를 개선하거나, 마지막 차량에 남은 고객을 재조정하는 후처리 로직을 추가할 필요가 있습니다.

2. **시간창 처리 개선**
   - `Nearest Neighbor`와 `Clarke-Wright Savings`에 대해, 후보 고객 선택 시 최소한 `estimated_arrival <= tw_end` 조건을 적용하는 것이 바람직합니다.
   - 제안 휴리스틱도 `lateness`를 페널티로만 사용할 것이 아니라, 심각한 시간창 위반 후보를 배제하는 규칙을 추가하면 실제 feasibility 향상에 도움이 됩니다.

3. **평가 지표 및 feasible 정의 명시**
   - `feasible`는 현재 `unvisited_customers == 0` 및 `time_window_violations == 0`를 동시에 요구합니다.
   - 논문에서 결과를 쓸 때는 이 정의가 "완전한 경로 해"를 의미한다는 점을 분명히 해야 합니다.

4. **결과 해석 보완**
   - `docs/result_summary.md`에 "용량이 전체 수요와 동일하여 경로 구성 여유가 적음"이라는 문장을 추가하는 것을 권장합니다.
   - 또한 "본 실험은 동일 가상 데이터에서 알고리즘 비교 프레임워크의 가능성을 확인하는 예비 단계"라는 표현을 유지해야 합니다.

---

### 추가 참고

- 현재 프로젝트 구조와 파일 구성은 요구사항에 부합합니다.
- 주요 검증 결과는 `results/` 내 파일과 커맨드 실행 모두 정상입니다.
- 개선 권장안은 큰 구조 변경이 아니며, 이후 단계에서 알고리즘 로직과 feasible 조건을 조정하는 방향으로 진행할 수 있습니다.
