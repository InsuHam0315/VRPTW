# Paper Experiment Section Draft

## 실험 설정

본 연구는 소규모 VRPTW(Vehicle Routing Problem with Time Windows) 가상 데이터를 사용하여 세 가지 경량 배차 알고리즘을 비교하였다. 비교 대상은 NN(Nearest Neighbor), Savings(Clarke-Wright Savings), Proposed(Constraint-aware Heuristic)로 제한하였다. 고객 데이터는 공통 수요 및 좌표를 사용하고, Scenario A는 완화된 시간창, Scenario B는 상대적으로 엄격한 시간창 조건으로 구성하였다.

차량은 3대를 사용했으며, 각 차량의 적재 용량은 10으로 설정하였다. 전체 고객 수요는 24이고 총 차량 용량은 30이므로, 기존의 용량 여유가 없는 조건보다 휴리스틱 경로 생성에 필요한 최소 여유를 확보하였다.

## 평가 지표

결과 평가는 총 이동 거리, 사용 차량 수, 시간창 위반 수, 미방문 고객 수, 전체 고객 방문 여부(`served_all`), 용량 만족 여부(`capacity_feasible`), 엄격 feasibility(`strict_feasible`), 그리고 본 실험의 feasibility(`feasible`)를 사용하였다. 본 실험에서 `feasible`은 모든 고객을 방문하고 차량 용량을 초과하지 않는 경우로 정의하였다. 시간창 위반은 feasibility 실패 사유가 아니라 별도의 성능 지표로 해석하였다. 시간창 위반까지 없는 경우는 `strict_feasible`로 구분하였다.

## 실험 결과

| Scenario | Algorithm | Total Distance | Used Vehicles | TW Violations | Unvisited | Served All | Capacity Feasible | Strict Feasible | Feasible |
|---|---|---:|---:|---:|---:|---|---|---|---|
| A | NN | 411.63 | 3 | 1 | 0 | True | True | False | True |
| A | Savings | 372.25 | 3 | 0 | 0 | True | True | True | True |
| A | Proposed | 420.59 | 3 | 0 | 0 | True | True | True | True |
| B | NN | 411.63 | 3 | 3 | 0 | True | True | False | True |
| B | Savings | 372.25 | 3 | 3 | 0 | True | True | False | True |
| B | Proposed | 420.59 | 3 | 0 | 0 | True | True | True | True |

Scenario A에서는 Savings와 Proposed가 시간창 위반 없이 모든 고객을 방문하였다. NN도 모든 고객 방문과 용량 만족을 달성했으나 시간창 위반이 1건 발생하였다. Scenario B에서는 시간창 조건이 더 엄격해졌으며, NN과 Savings는 각각 3건의 시간창 위반을 보였다. Proposed는 두 시나리오 모두에서 시간창 위반 없이 `strict_feasible=True`를 달성하였다.

## 논의 및 한계

실험 결과는 Proposed가 시간창 위반을 줄이는 데 유리할 수 있음을 보여준다. 반면 Savings는 총 이동 거리 측면에서 강점을 보였으나, 엄격한 시간창 조건에서는 위반이 발생했다. 이러한 결과를 통해 소규모 가상 시나리오에서 적용 가능성을 예비적으로 확인하였다.

다만 본 실험은 제한된 크기의 가상 데이터에 기반하며, 실제 물류 현장의 주문 변동성, 차량 운영 제약, 도로 상황, 서비스 정책을 충분히 반영하지 못한다. 따라서 향후 실제 데이터 기반 검증이 필요하다.
