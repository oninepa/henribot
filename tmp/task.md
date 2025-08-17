TASK.md (업데이트)
henribot 루트 폴더에 있는 TASK.md 파일을 열고, 기존의 모든 내용을 삭제한 후 아래 내용으로 전체 교체해 주세요.
code
Markdown
# AutoBot - Henri-JJ 프로젝트 계획 및 진행 상황

## 1. 프로젝트 취지 (Project Purpose)

어려운 스팀 게임 (예: Journey, King of Clabs, Sky: Children of the Light)에서 인간의 조이스틱 플레이와 보상 함수를 기반으로 한 **고도화된 AI 봇을 개발**하여 게임을 자율적으로 플레이하게 만드는 것이 목표입니다. 이 봇은 초기에는 인간의 플레이를 모방하고, 점진적으로 강화 학습을 통해 스스로 게임 플레이 전략을 고도화할 것입니다.

## 2. 최종 목표 (Ultimate Goal)

*   사용자 친화적인 GUI (PySide6)를 통해 봇 개발의 전 과정을 쉽게 제어.
*   조이스틱 입력을 포함한 인간 플레이 데이터를 정확히 녹화 및 전처리.
*   녹화된 데이터로 Behavioral Cloning(모방 학습)을 통해 초기 AI 모델 생성.
*   YAML 기반의 보상 함수 설계를 통해 AI 학습에 전략적 가이드 제공.
*   Stable-Baselines3 (PPO 알고리즘)를 활용한 강화 학습으로 AI 성능 최적화.
*   TensorBoard를 통한 학습 과정 시각화 및 모니터링.
*   최종 AI 모델을 .exe 실행 파일로 패키징하여 쉽게 공유.

## 3. 전체 워크플로우 (7단계)

1.  **UI 생성**: 사용자 인터페이스 (PySide6) 설계 및 구현.
2.  **환경 준비**: Python, 가상 환경, 필요한 라이브러리 설치 및 검증.
3.  **게임 설정**: 스팀 게임 (창 모드, 해상도, 위치) 고정.
4.  **입력 감지 & 조이스틱 통합**: `pygame`으로 조이스틱 및 버튼 입력 기록.
5.  **인간 플레이 녹화 & 전처리**: `mss`, `OpenCV`로 화면 캡처, 전처리, 데이터셋 구축.
6.  **학습**: Behavioral Cloning, YAML 보상, 인간 개입 RL, 자율 RL (PPO) 진행.
7.  **평가 & 공유**: 학습된 모델 평가, TensorBoard 시각화, .exe 패키징.

## 4. 기술 요소 및 진행 상황 (Task Breakdown)

### ✅ **완료된 Task**

*   **폴더 구조 생성**: `henribot/`, `journey/`, `koc/`, `sky/`, `utils/` 등 기본 디렉토리 생성 완료.
*   **개발 환경 준비**:
    *   Python 3.11 가상 환경 (`venv`) 생성 및 활성화 확인.
    *   필수 라이브러리 (`PySide6`, `gymnasium`, `numpy`, `opencv-python`, `mss`, `pygame`, `torch`, `stable-baselines3`, `tensorboard`, `pyautogui`) 설치 및 버전 확인 완료.
    *   `check_install.py`를 통한 라이브러리 동작 검증 완료.
*   **공용 유틸리티 모듈 구현 (`utils/`)**:
    *   `utils/capture.py`: `mss` 기반 화면 캡처 및 `OpenCV` 기반 기본 전처리 (`grab_frame`, `preprocess`) 기능 구현. (해상도 1024x768, 위치 100x100 고정)
    *   `utils/joystick.py`: `pygame` 기반 Xbox 360 컨트롤러 입력 감지 (`get_input`) 기능 구현.
*   **인간 플레이 녹화 프로그램 구현 (`game_name/record.py`)**:
    *   `koc/record.py` (및 `journey/record.py`, `sky/record.py` 용) 스크립트 구현 완료.
    *   `utils` 모듈을 활용하여 화면 캡처 및 조이스틱 입력 동시 기록.
    *   데이터를 `screens/` 폴더에 이미지 (`.png`)로, `actions.json`에 입력 데이터로 저장.
    *   UI에서 `subprocess`를 통해 새 콘솔 창에서 실행 가능하도록 구현.
    *   녹화 자동 종료 시간 및 'q' 키 수동 종료 기능 구현.
    *   **⚠️ 일시정지 기능은 복잡성으로 인해 현재 계획에서 제외.**
*   **UI 생성 및 개선 (`run.py` - PySide6 기반)**:
    *   메인 창 (`DraggableWindow`): 'AutoBot -Henri-JJ' 타이틀, 프레임리스, 드래그 이동, 'Always On Top' 토글, 'X' 닫기 버튼 구현.
    *   게임 선택 버튼 ([SKY], [Journey], [KoC]) 수평 정렬.
    *   각 게임별 서브 메뉴 창 (`GameSubMenu`): 독립적인 창, 드래그 이동, 'X' 닫기 버튼 구현.
    *   **UI 디자인/가시성 개선 완료**:
        *   'Always ON/OFF' 버튼 글씨 크기 조정 (적절한 크기로).
        *   메인/서브 메뉴 'X' 버튼 글씨 'X' 흰색으로 명확하게 보이도록 수정 완료.
        *   상단 바와 게임 버튼 간 간격 최소화 완료.
        *   서브 메뉴 배경 전체 노란색, 내부 모든 라벨/버튼 글씨 검정색으로 통일 (상단 바 제목 제외) 완료.
        *   주요 버튼 글씨 진하게/색깔 적용 완료.
    *   UI에서 `record.py` 실행 시 `game_name`과 `duration` 인자 전달 구현.
    *   `Edit YAML Config` 버튼 클릭 시 해당 게임의 `config.yaml` 파일 메모장으로 열기 기능 구현 (파일 없으면 템플릿 생성).
    *   **`Usage Guide` 기능 대폭 개선 및 외부 파일화**: `run.py` 코드에서 분리된 `henribot/[게임이름]/usage_guide.txt` 파일을 읽고 쓰는 `QTextEdit` 기반의 스크롤 및 수정/저장 가능한 새 다이얼로그로 구현 완료. (UI에서 직접 수정/저장 가능)
    *   **`Preprocess Data` 버튼 클릭 시 폴더 선택 다이얼로그 연동 및 사용자 안내 메시지 추가 완료.**

### 🔜 **앞으로 할 Task (Next Steps)**

*   **5단계: 인간 플레이 녹화 & 전처리** (완성 - 데이터 전처리 부분)
    *   **[✅ 진행 중/확인 필요] 데이터 전처리 모듈 (`game_name/preprocess.py`) 구현 및 `run.py` 연동 완료.**
        *   **현재 이 기능의 동작을 최종적으로 확인 중입니다.** UI에서 `Preprocess Data` 클릭 시 올바른 녹화 세션 폴더를 선택하여 전처리가 정상적으로 완료되고 `preprocessed_data_84x84.npz` 파일이 생성되는지 확인해야 합니다.
*   **6단계: 학습 워크플로우 구현**
    *   **Behavioral Cloning (`game_name/train_bc.py`)**: 전처리된 데이터셋을 이용하여 초기 AI 모델(`bc_model.zip`)을 학습시키는 지도 학습 (Supervised Learning) 스크립트 구현.
    *   **YAML 보상 함수 통합**: `config.yaml`에 정의된 보상 규칙을 Gymnasium 환경 또는 학습 루프에 적용하는 로직 구현. (OpenCV를 이용한 화면 분석 및 조건 감지)
    *   **Gymnasium 커스텀 환경 정의 (`game_name/environment.py`)**: 게임 화면 캡처, 액션 적용, 보상 계산을 담당하는 Gym 환경 클래스 구현.
    *   **강화 학습 (`game_name/train_rl.py`)**: `stable-baselines3` (PPO) 알고리즘을 사용하여 Behavioral Cloning 모델을 초기 정책으로 활용하고, 커스텀 Gym 환경에서 학습을 진행하여 최종 모델(`final_model.zip`) 생성.
    *   **인간 개입 RL**: 학습 과정 중 인간의 조이스틱 입력이 감지되면 추가 보상을 주는 Human-in-the-loop 로직 구현.
    *   **TensorBoard 연동**: 학습 과정의 보상 곡선, 손실 값 등을 시각화할 수 있도록 `tensorboard_log` 설정.
    *   UI(`run.py`)의 `Train Model` 버튼과 연동.
*   **7단계: 평가 & 공유**
    *   **모델 평가 및 재생**: 학습된 모델을 로드하여 실제 게임 플레이를 시뮬레이션하고 성능을 평가하는 기능 구현.
    *   **PyInstaller를 이용한 .exe 패키징**: 전체 애플리케이션을 하나의 실행 파일로 만들어 배포할 수 있도록 설정.