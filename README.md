# 고급알고리즘 과제 2 · URL 단축기

HTTP(S) URL을 Base62 코드로 단축합니다. URL과 단축 코드의 양방향 대응은 호너 해시를 사용하는 직접 구현 테이블에 저장합니다.

## 실행

| 목적 | 명령 |
|---|---|
| 테스트 | `make test` |
| 개별 체이닝 서버 | `make serve` |
| 선형 탐지 서버 | `make serve TABLE=probe PORT=8001` |
| 체이닝만 측정 | `make experiment` |
| 두 방식 비교 CSV 재생성 | `make compare` |
| 비교 CSV 및 PNG 재생성 | `make plot` (Matplotlib 필요) |

서버 실행 뒤 `http://localhost:8000/` 또는 `http://localhost:8001/`을 엽니다. Codespaces에서는 Ports 탭의 전달된 주소로 엽니다. 단축기, 테스트, CSV 생성에는 Python 표준 라이브러리만 필요합니다.

## 충돌 재현

새로 실행한 서버의 기본 크기 16에서 아래 URL을 차례대로 등록합니다.

1. `https://example.com/a`
2. `https://example.com/q`

`/table`에서 두 URL의 홈 버킷이 같고 충돌 건수가 1인지 확인합니다. 개별 체이닝은 같은 버킷에서 두 노드를 연결합니다. 선형 탐지는 두 번째 URL을 다음 빈 칸에 둡니다. 각 행의 **호너 계산**을 누르면 문자마다 계산한 값을 확인할 수 있습니다. 코드 `1`과 `2`로 이동할 때 각각 원래 URL을 돌려줍니다.

## 실험

`experiments/results.csv`와 `experiments/results.png`에 두 방식의 비교 결과가 있습니다. 테이블 크기 4093을 고정하고 α 0.1부터 0.9까지 측정합니다. 시드 2026으로 12회 반복하며, 각 적재율과 시행에서 각 방식에 같은 삽입 키와 같은 성공·실패 조회 키를 사용합니다. 성공·실패 조회는 각각 2,000회입니다. `experiments/chaining.csv`와 `experiments/chaining.svg`는 적재율 0.25~4.0에서 체이닝만 측정한 결과입니다.
