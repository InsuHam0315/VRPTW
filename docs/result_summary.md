# Result Summary

실행 결과는 `results/` 폴더에 다음 파일로 저장되었습니다.

- `results/scenario_a_results.csv`
- `results/scenario_b_results.csv`
- `results/all_results.csv`
- `results/scenario_a_routes.json`
- `results/scenario_b_routes.json`

## 결과 표

| Scenario | Algorithm | Total Distance | Used Vehicles | Time Window Violations | Unvisited Customers | Runtime (sec) | Feasible |
|---|---|---|---|---|---|---|---|
| A | Nearest Neighbor | 381.75 | 3 | 0 | 1 | 0.0001 | False |
| A | Clarke-Wright Savings | 314.11 | 3 | 0 | 2 | 0.0001 | False |
| A | Proposed Constraint-aware Heuristic | 388.64 | 3 | 0 | 1 | 0.0001 | False |
| B | Nearest Neighbor | 381.75 | 3 | 4 | 1 | 0.0001 | False |
| B | Clarke-Wright Savings | 314.11 | 3 | 1 | 2 | 0.0001 | False |
| B | Proposed Constraint-aware Heuristic | 419.08 | 3 | 1 | 1 | 0.0001 | False |

## 간단한 해석

- 모든 알고리즘은 세 대의 차량을 사용했지만, 시나리오 A와 B 모두에서 완전한 `feasible` 해를 찾지 못했다.
- 시나리오 A에서는 시간창 위반 없이 일부 고객이 미방문 상태였고, 시나리오 B에서는 시간창 제약이 더욱 엄격해지며 위반 횟수가 증가했다.
- Clarke-Wright Savings는 두 시나리오 모두에서 상대적으로 낮은 총 이동 거리를 보였지만, 미방문 고객 수가 더 많았다.
- 제안된 휴리스틱은 시간창 제약을 부분적으로 고려하여 일부 경우에서 위반을 줄였으나, 전체적으로 완전한 해를 보장하지는 못했다.

## 결론

이 예비 실험은 소규모 가상 시나리오에서 세 가지 경량 알고리즘을 동일 기준으로 비교할 수 있음을 보여준다. 결과는 제한된 조건에서 특정 경향을 보였으며, 향후 실제 데이터 기반 검증과 추가적인 제약 처리 개선이 필요하다.
