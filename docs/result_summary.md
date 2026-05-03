# Result Summary

실행 결과는 `results/` 폴더에 다음 파일로 저장되었습니다.

- `results/scenario_a_results.csv`
- `results/scenario_b_results.csv`
- `results/all_results.csv`
- `results/scenario_a_routes.json`
- `results/scenario_b_routes.json`

## 실험 조건 및 지표 정의

- 차량 3대의 적재 용량은 각 10으로 설정하였다(`data/vehicles.csv`). 총 차량 용량은 30, 고객 총 수요는 24이다.
- `served_all`은 모든 고객 방문 여부를 나타낸다.
- `capacity_feasible`은 각 경로의 적재량이 해당 차량 용량을 초과하지 않았는지를 나타낸다.
- `feasible`은 `served_all AND capacity_feasible`로 정의한다.
- `time_window_violations`는 별도 성능 지표로만 해석한다.
- `strict_feasible`은 `served_all AND capacity_feasible AND time_window_violations == 0`으로, 시간창 위반까지 없는 엄격한 기준이다.

## 결과 표

| Scenario | Algorithm | Total Distance | Used Vehicles | TW Violations | Unvisited | Served All | Capacity Feasible | Strict Feasible | Feasible |
|---|---|---:|---:|---:|---:|---|---|---|---|
| A | NN | 411.63 | 3 | 1 | 0 | True | True | False | True |
| A | Savings | 372.25 | 3 | 0 | 0 | True | True | True | True |
| A | Proposed | 420.59 | 3 | 0 | 0 | True | True | True | True |
| B | NN | 411.63 | 3 | 3 | 0 | True | True | False | True |
| B | Savings | 372.25 | 3 | 3 | 0 | True | True | False | True |
| B | Proposed | 420.59 | 3 | 0 | 0 | True | True | True | True |

## 간단한 해석

- 세 알고리즘(NN, Savings, Proposed)은 모든 시나리오에서 모든 고객을 방문했고, 차량 용량도 초과하지 않았다.
- Scenario A에서는 Savings와 Proposed가 시간창 위반 없이 `strict_feasible=True`를 달성했다. NN은 모든 고객을 서비스했지만 시간창 위반 1건으로 `strict_feasible=False`이다.
- Scenario B에서는 엄격한 시간창 조건에서 Proposed만 시간창 위반 없이 `strict_feasible=True`를 달성했다.
- Savings는 두 시나리오 모두에서 가장 낮은 총 이동 거리를 보였지만, Scenario B에서는 시간창 위반이 3건 발생했다.
- Proposed는 이동 거리는 더 길지만 시간창 위반을 줄이는 경향을 보였다.

## 결론

본 예비 실험은 NN, Savings, Proposed를 동일한 소규모 VRPTW 가상 데이터 조건에서 비교했다. 차량 용량을 10으로 완화하고 평가 지표를 분리한 결과, 모든 알고리즘에서 고객 미방문과 용량 초과 없이 경로가 생성되었다. 따라서 소규모 가상 시나리오에서 적용 가능성을 예비적으로 확인하였다. 다만 데이터 규모와 현실 제약이 제한적이므로 향후 실제 데이터 기반 검증이 필요하다.
