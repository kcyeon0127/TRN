# 드론-위성 기반 자세·위치 추정 리서치 스캐폴드

드론 영상과 위성·지도 데이터를 결합해 드론의 자세(roll/pitch/yaw), 위치(lat/lon/alt 또는 UTM/ENU), 그리고 속도를 추정·평가하기 위한 연구용 프로젝트 골격입니다. 센서·알고리즘 모듈을 교체하며 실험할 수 있도록 디렉터리 구조, 설정 파일, 스크립트를 표준화했습니다.

## 1. 프로젝트 개요
- 드론 영상·텔레메트리 데이터를 표준 포맷(Parquet 등)으로 정리
- 위성 정사영상, DEM, SAR, 벡터 맵을 공통 좌표계로 변환해 활용
- 영상 정합(PnP, 호모그래피)과 VO/SfM 기반 상대 자세 추정
- EKF/Factor Graph 등 융합 백엔드로 다중 센서 결합
- 정량 평가(ATE·RPE·각도 오차)와 지도 시각화 자동화

## 2. 디렉터리 구조
```
project-root/
├─ configs/                # 파이프라인 설정 YAML
├─ data/                   # raw → interim → processed 파이프라인
├─ notebooks/              # 실험·검증 노트북
├─ outputs/                # 결과물(GeoJSON, 플롯, 리포트)
├─ scripts/                # 단계별 실행 스크립트
├─ src/                    # 파이썬 패키지 모듈
├─ tests/                  # 단위/통합 테스트
├─ Makefile                # 반복 작업 단축 명령
├─ pyproject.toml          # Poetry 패키징 설정
├─ requirements.txt        # pip 기본 의존성 목록
├─ environment.yml         # Conda 환경 정의(선택)
└─ .env.example            # 환경 변수 템플릿
```

## 3. 예제 데이터 세팅
저장소에는 `competition_data/`의 예제 자료를 `data/raw/` 아래로 복사한 상태입니다.

| 구분 | 원본 위치 | 목적 폴더 | 비고 |
| --- | --- | --- | --- |
| 드론 영상 (MP4) | `competition_data/data/2025_video/GNU.mp4` | `data/raw/drone/video/GNU.mp4` | 필요 시 `scripts/11_extract_frames.py`로 프레임 추출 |
| 드론 이미지 샘플 | `competition_data/data/images/` | `data/raw/drone/images/` | PNG 8장 + JPG 20장 샘플 |
| 텔레메트리 CSV | `competition_data/data/2025_video/output_20250807_073438.csv` | `data/raw/drone/telemetry.csv` | `Timestamp` 열이 `mm:ss.s` 형식 |
| 위성 RGB | `competition_data/TIFF+SAR/TRN_3Band.tif` | `data/raw/satellite/rgb/scene.tif` | |
| DEM | `competition_data/TIFF+SAR/TRN_DEM.tif` | `data/raw/satellite/dem/dem.tif` | |
| SAR | `competition_data/TIFF+SAR/TRN_NURA_SAR.tif` | `data/raw/satellite/sar/sar.tif` | |

`.env`를 복사해 경로·API 키를 명시하면 외부 자원(지도 API 등) 연동을 쉽게 확장할 수 있습니다. 추가 데이터셋을 사용하려면 동일한 디렉터리 규칙을 따라 `data/raw/` 하위에 배치한 뒤, `configs/dataset_local.yaml`을 수정하세요.

## 4. 의존성 설치
필수 패키지는 `requirements.txt`에 정리되어 있습니다. 대역폭이 넉넉한 환경이라면 다음 명령으로 빠르게 세팅할 수 있습니다.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

의존성 분류는 다음과 같습니다.

- **수치/데이터**: `numpy`, `scipy`, `pandas`, `pyarrow`, `polars`
- **지리공간**: `pyproj`, `rasterio`, `rioxarray`, `shapely`, `geopandas`, `folium`
- **비전/ML**: `opencv-python`, `kornia`, `torch`
- **시각화/리포트**: `matplotlib`, `plotly`
- **유틸리티**: `pyyaml`, `loguru`
- **검증/품질(선택)**: `pytest`, `pytest-cov`, `ruff`, `black`, `pre-commit`

Poetry를 사용하는 경우 `pyproject.toml`의 의존성 정의를 그대로 활용하면 되며, `make env` 명령이 자동으로 Poetry 또는 Conda를 감지해 설치합니다.

## 5. 파이프라인 흐름
1. **인제스트**: `scripts/10_ingest_csv.py`, `11_extract_frames.py`
2. **정사영상 정리**: CRS 통일·리샘플링 (`scripts/20_register_ortho.py`)
3. **영상-지도 정합**: 특징 매칭, 호모그래피, PnP (`scripts/30_match_image_map.py`)
4. **시퀀스 추정**: VO 또는 SfM (`scripts/40_run_vo.py` 등)
5. **센서 융합**: EKF 또는 Factor Graph (`scripts/50_run_fusion_ekf.py`, `51_run_factor_graph.py`)
6. **평가·시각화**: 정량 지표, 지도/웹맵 (`scripts/60_evaluate.py`, `70_visualize.py`)

각 단계의 파라미터는 `configs/` YAML에서 관리합니다.

## 6. 빠른 시작 예시
```bash
# 환경 구축(기본값은 Poetry, ENV_MANAGER=conda 설정 가능)
make env

# (선택) MP4에서 프레임 추출
python scripts/11_extract_frames.py --video data/raw/drone/video/GNU.mp4 \
  --out data/raw/drone/images --stride 5

# 텔레메트리 표준화 (Timestamp 열은 mm:ss.s 형식)
python scripts/10_ingest_csv.py --csv data/raw/drone/telemetry.csv \
  --timestamp-col Timestamp --out data/processed/telemetry.parquet

# 정사영상·DEM 좌표계 정리
python scripts/20_register_ortho.py --rgb data/raw/satellite/rgb/scene.tif \
  --dem data/raw/satellite/dem/dem.tif --sar data/raw/satellite/sar/sar.tif \
  --out data/interim/ortho/ --target-crs EPSG:32652

# 프레임-지도 정합 및 PnP 덤프
python scripts/30_match_image_map.py --frames data/raw/drone/images \
  --ortho data/interim/ortho/ortho_rgb.tif --dem data/interim/ortho/dem.tif \
  --dump data/interim/matches/ --detector orb --matcher bf

# VO 베이스라인
python scripts/40_run_vo.py --frames data/raw/drone/images --out data/interim/vo.npz

# EKF 융합 실행
python scripts/50_run_fusion_ekf.py --tele data/processed/telemetry.parquet \
  --vo data/interim/vo.npz --pnp data/interim/matches/ --cfg configs/fusion_ekf.yaml \
  --out outputs/ekf_trajectory.geojson

# 평가·시각화
python scripts/70_visualize.py --traj outputs/ekf_trajectory.geojson --ortho data/interim/ortho/ortho_rgb.tif
```

> ⚠️ **정량 평가(GT 비교)**: 현재 데이터셋에는 정답 궤적(GeoJSON)이 포함되어 있지 않습니다. `scripts/60_evaluate.py`는 `data/processed/gt.geojson`이 준비되어 있을 때만 실행하세요. 정성 평가(지도 오버레이·궤적 확인)만 수행하는 경우 `scripts/70_visualize.py`만 실행하면 충분합니다.

텔레메트리 CSV의 시간 값이 상대시간(`mm:ss.s`)인 경우, 절대시간이 필요하면 `scripts/10_ingest_csv.py`를 수정하거나 사전 전처리로 epoch 기준 나노초 열을 추가해 주세요.

## 7. 주요 설정 파일
- `configs/default.yaml`: 데이터 경로, 로그, 좌표계, 매칭/융합 기본값
- `configs/dataset_local.yaml`: 현재 예제 데이터 경로 (GNU 비행, TRN 위성 자료)
- `configs/fusion_ekf.yaml`: EKF 상태 벡터, 공정·측정 잡음 설정
- `configs/fusion_factor_graph.yaml`: GTSAM 등 그래프 최적화 하이퍼파라미터
- `configs/camera_intrinsics.yaml`: 카메라 내·외부 파라미터 및 왜곡계수
- `configs/crs.yaml`: WGS84, 투영 좌표계, 로컬 ENU 원점 정의

## 8. 테스트·검증 전략
- **단위 테스트**: CRS 왕복 오차(`tests/test_crs.py`), PnP 카메라 행렬 검증(`tests/test_pnp.py`), EKF 업데이트 등
- **통합 테스트**: 샘플 시퀀스를 준비해 end-to-end 파이프라인을 실행하고 RMSE/ATE 검사
- **재현성**: `seed` 고정, 동일 config로 동일 결과 확보, 필요 시 Docker/conda 환경 잠금

## 9. 결과 활용 예시
- `outputs/ekf_trajectory.geojson`: 추정 궤적 GeoJSON
- `outputs/plots/trajectory.png`: 정사영상 위 궤적 오버레이
- `outputs/reports/metrics.json`: ATE·RPE 등 지표 요약
- `notebooks/` 노트북: 데이터 탐색, 정합 데모, 융합 실험 기록

## 10. 라이선스·문의
프로젝트는 기본적으로 연구용 비공개를 전제로 구성했습니다. 외부 배포 시 라이선스, 데이터 출처, 사용한 오픈소스 패키지를 명시해 주세요. 협업·문의는 저장소 이슈 또는 담당자 이메일을 통해 연락 바랍니다.
