# VRPTW Lightweight Experiment

## 프로젝트 목적

본 프로젝트는 지역 중소 물류회사의 배차 업무 특성을 반영한 VRPTW 기반 경량 경로 최적화 비교 프레임워크의 예비 실험을 구현한다. 동일한 가상 물류 데이터를 사용하여 세 가지 휴리스틱 알고리즘을 비교하고, 제한된 조건에서 프레임워크의 적용 가능성을 확인한다.

## 설치 방법

```bash
python3 -m pip install -r requirements.txt
```

## 실행 명령

실험은 다음 명령으로 실행한다.

```bash
python3 src/run_experiment.py --scenario A
python3 src/run_experiment.py --scenario B
python3 src/run_experiment.py --scenario all
```

## 입력 데이터 설명

- `data/customers_base.csv`: 고객 ID, 좌표, 수요량, 서비스 시간 정보.
- `data/vehicles.csv`: 차량 ID, 용량, 시작/종료 시간 정보.
- `data/scenario_a_time_windows.csv`: 시나리오 A의 고객별 시간창.
- `data/scenario_b_time_windows.csv`: 시나리오 B의 고객별 시간창.

## 비교 알고리즘 설명

1. **Nearest Neighbor**: 출발지 D0에서 출발하여 현재 위치에서 가장 가까운 미방문 고객을 선택하는 단순 탐욕적 경로 생성 방식.
2. **Clarke-Wright Savings**: 각 고객을 독립 경로로 시작한 뒤 savings 기준으로 경로를 병합하는 전통적 휴리스틱.
3. **Proposed Constraint-aware Heuristic**: 거리, lateness, waiting, urgency, 용량을 고려한 점수식 기반 방문 우선순위 휴리스틱.

## 평가 지표 설명

- `total_distance`: 총 이동 거리.
- `used_vehicles`: 실제 사용된 차량 수.
- `time_window_violations`: 시간창을 위반한 방문 횟수.
- `unvisited_customers`: 방문하지 못한 고객 수.
- `served_all`: 모든 고객을 최소 1회 이상 방문했는지 여부.
- `capacity_feasible`: 각 차량 경로의 적재량이 해당 차량 용량 이하인지 여부.
- `strict_feasible`: 모든 고객 방문, 용량 준수, 시간창 위반 0건, 차량 운행 종료시간 준수를 모두 만족하는지 여부.
- `feasible`: 모든 고객 방문과 차량 용량 준수를 만족하는지 여부. 시간창 위반은 `time_window_violations`와 `strict_feasible`로 별도 해석한다.
- `runtime_sec`: 알고리즘 실행 시간.

## 논문에서 결과 해석 시 주의 표현

- 소규모 가상 시나리오에서 적용 가능성을 예비적으로 확인하였다.
- 제한된 조건에서 특정 경향을 보였다.
- 향후 실제 데이터 기반 검증이 필요하다.
