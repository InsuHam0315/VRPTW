# VRPTW Lightweight Experiment: 예비 실험 계획서

## 1. 연구 목적

본 예비 실험의 목적은, 지역 중소 물류회사의 배차 업무 특성을 반영한 경량 VRPTW(시간창 수용 경로 계획) 비교 프레임워크의 적용 가능성을 확인하는 것이다. 알고리즘의 절대적 우수성을 입증하기보다, 동일한 가상 물류 데이터를 기준으로 여러 경량 알고리즘이 어떻게 비교될 수 있는지 예비적으로 평가한다.

- 동일 가상 물류 데이터(10개 고객, 3대 차량) 사용
- 현업 데이터 미확보 상황에서도 프레임워크가 실행 가능하고 비교 결과를 제공하는지 확인
- 간단한 규칙 기반 알고리즘과 제안 기법 간의 성능 차이를 동일 평가 지표로 분석

## 2. 입력 데이터 구조

실험 데이터는 `data/` 폴더 아래에서 관리한다.

### 2.1 customers_base.csv

- customer_id: 고객 식별자
- x, y: 좌표
- demand: 수요량
- service_time: 서비스 소요 시간
- ready_time: 차량 도착 허용 시작 시간
- due_time: 차량 도착 허용 종료 시간
- depot_flag: 기지점 여부(0/1)

### 2.2 vehicles.csv

- vehicle_id: 차량 식별자
- capacity: 적재용량
- start_depot: 출발 기지점 ID
- end_depot: 도착 기지점 ID
- max_work_time: 최대 운행 시간

### 2.3 scenario_a_time_windows.csv, scenario_b_time_windows.csv

각 시나리오별로 시간창만을 변경한 데이터셋이다.

- customer_id: 고객 식별자
- ready_time: 시나리오에 따른 허용 시작 시간
- due_time: 시나리오에 따른 허용 종료 시간

## 3. 알고리즘별 구현 규칙

모든 알고리즘은 `src/` 아래에 독립 모듈로 구현한다. 공통 입력은 `data_loader.py`와 `distance_matrix.py`를 통해 제공하며, `evaluator.py`로 동일하게 평가한다.

### 3.1 Nearest Neighbor

- 시작점은 출발 기지점(depot)
- 현재 위치에서 서비스 가능한 고객 중 가장 가까운 고객을 선택
- 선택 시 시간창과 차량 적재용량을 검증
- 더 이상 방문 가능한 고객이 없으면 해당 차량 경로 종료 후 다음 차량 배정
- 남은 고객이 존재하면 unvisited_customers 카운트

### 3.2 Clarke-Wright Savings

- 초기에는 각 고객을 개별 경로로 생성
- 경로 합병 조건은 다음과 같다:
  - 두 경로의 결합이 차량 적재용량을 초과하지 않아야 함
  - 결합 후 시간창이 모두 충족되어야 함
  - 시작과 종료는 지정된 depot 기준으로 유지
- 비용 절감값(savings)을 `거리(i, depot) + 거리(depot, j) - 거리(i, j)`로 계산
- 가장 큰 savings 순으로 합병 시도
- 비합병 경로는 단독 경로로 유지, 최종적으로 사용 가능한 차량 범위 내에서 배치

### 3.3 Proposed Constraint-aware Heuristic

- 기본 구조는 탐욕적 삽입 방식의 확장
- 고객 선택 시 다음 제약을 동시에 고려
  - 거리 최소화
  - 남은 시간창 여유도
  - 잔여 용량
  - 차량의 잔여 운행 시간
- 제한된 연산량으로 경량화를 목표로 함
- 반목 구조 반복을 최대 `n`회로 제한하여 실행 시간을 통제

## 4. Proposed Constraint-aware Heuristic 점수식

제안 기법의 우선순위 점수는 다음과 같이 정의한다.

Score(customer j | current route r) =

- `α * normalized_distance(j)`
- `+ β * normalized_time_window_slack(j)`
- `+ γ * normalized_capacity_penalty(j)`
- `+ δ * normalized_remaining_work_time_penalty(r)`

### 4.1 구성 요소

- normalized_distance(j): 현재 위치에서 고객 j까지 거리 / 최대 거리
- normalized_time_window_slack(j): 고객 j 시간창 여유도(도착 예정 시간이 due_time보다 얼마나 여유 있는지) 정규화
- normalized_capacity_penalty(j): 현재 적재량 + demand(j)가 capacity를 초과할 가능성에 대한 페널티
- normalized_remaining_work_time_penalty(r): 현재 경로가 남은 운행 시간 임계치에 가까울수록 증가하는 페널티

### 4.2 가중치 설정

가중치는 실험 단계에서 고정값으로 설정한다.

- α: 거리 중심성
- β: 시간창 준수 우선도
- γ: 적재 용량 안전도
- δ: 운행 시간 여유도

실험 계획서에는 대표값 예시(예: α=0.5, β=0.3, γ=0.1, δ=0.1)를 명시하고, 논문 본문에서 민감도 분석은 제외한다.

## 5. 평가 지표 정의

모든 알고리즘은 동일한 `src/evaluator.py`를 통해 다음 지표를 계산한다.

- total_distance: 배차 경로에서 차량들이 이동한 총 거리
- used_vehicles: 실제로 사용된 차량 수
- time_window_violations: 도착 시간이 due_time 이후가 된 횟수 또는 누적 시간
- unvisited_customers: 방문하지 못한 고객 수
- runtime_sec: 알고리즘 실행 시간(초)
- feasible: 제약 조건을 모두 만족하는 경우 `True`, 아니라면 `False`
- routes: 각 차량별 할당 경로 리스트

### 5.1 평가 원칙

- `feasible`가 `False`면 해당 결과는 주요 비교에서 최우선으로 패널티 처리
- 동일 시나리오에서 `unvisited_customers=0` 및 `time_window_violations=0`을 우선 고려
- `total_distance`와 `used_vehicles`는 그 다음 비교 요소
- `runtime_sec`는 경량성 확인을 위한 보조 지표

## 6. 실행 명령

실험은 `src/run_experiment.py`를 통해 수행한다. 기본 실행 명령과 옵션은 다음과 같다.

```bash
python src/run_experiment.py --scenario scenario_a_time_windows.csv
python src/run_experiment.py --scenario scenario_b_time_windows.csv
```

옵션 예시:

- `--scenario`: 사용할 시간창 시나리오 파일 이름
- `--output`: 결과 저장 경로 또는 파일 이름
- `--algorithms`: 비교할 알고리즘 목록

실험 결과는 `results/` 폴더에 CSV 또는 JSON 형태로 저장한다.

## 7. 검증 기준

실험 검증은 다음 항목으로 진행한다.

1. 동일 데이터셋에서 세 알고리즘이 모두 실행되어 비교 결과를 생성할 수 있는가?
2. `evaluator.py`가 동일 지표를 계산하여 알고리즘 간 비교를 가능하게 하는가?
3. 최소 한 시나리오에서 제약 조건을 만족하는 해가 도출되는가?
4. 시간창을 다르게 설정한 `scenario_a`와 `scenario_b`에 대해 알고리즘 성능 차이가 관찰되는가?
5. 결과 저장 파일이 `results/`에 적절히 생성되는가?

## 8. 이번 논문에서 제외하는 범위

본 예비 실험에서는 다음 항목을 제외한다.

- 상용 또는 오픈소스 고성능 솔버 사용 금지
- OR-Tools, PyVRP 등 라이브러리 기반 해법 사용 금지
- 강화학습(DRL) 및 학습 기반 경로 최적화 제외
- 외부 실시간 교통 API 연동 제외
- 유전 알고리즘(GA) 및 메타휴리스틱 기반 탐색 제외
- 대규모 실데이터 검증 제외
- 복합 제약(예: 다중 창고, 배송 우선순위, 동적 주문 변경) 제외

## 9. 논문에서 사용할 수 있는 안전한 표현

- "본 연구는 동일 가상 물류 데이터를 기준으로 세 가지 경량 VRPTW 알고리즘의 비교 프레임워크 적용 가능성을 예비적으로 확인한다."
- "실제 데이터가 확보되지 않은 상황에서, 제한된 고객 수와 차량 수를 가진 시뮬레이션 환경에서도 알고리즘 비교가 가능한지 평가한다."
- "본 연구는 알고리즘의 절대적 최적성을 입증하는 것이 아니라, 경량 비교 프레임워크의 타당성을 검증하는 데 중점을 둔다."
- "제안하는 Constraint-aware Heuristic은 시간창과 용량 제약을 동시에 고려하는 간단한 규칙 기반 기법으로, 기존 Nearest Neighbor 및 Clarke-Wright Savings와 비교된다."
- "본 실험은 예비 연구 단계로서, 제안 프레임워크의 확장 가능성을 확인하는 데 목적이 있다."

---

이 계획서는 코드 구현 이전에 실험의 범위, 데이터 구조, 알고리즘 규칙, 평가지표, 검증 방법을 명확히 정리하기 위한 문서이다.