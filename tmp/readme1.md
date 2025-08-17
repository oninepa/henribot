README.md (프로젝트 설명 문서)
henribot 루트 폴더에 README.md 파일을 생성하고 아래 내용을 저장해 주세요.
code
Markdown
# AutoBot - Henri-JJ: 게임 AI 개발 프레임워크

![AutoBot_UI_Preview](https://i.imgur.com/your_ui_screenshot.png) <!-- 여기에 실제 UI 스크린샷 이미지 링크를 넣어주세요 -->

## 1. 프로젝트 개요 (Project Overview)

AutoBot - Henri-JJ는 스팀 게임을 대상으로 **고도화된 AI 봇을 개발**하기 위한 파이썬 기반 프레임워크입니다. 이 프로젝트는 인간의 조이스틱 플레이 데이터를 활용하고, 강화 학습(Reinforcement Learning)을 통해 AI가 스스로 게임 플레이 전략을 습득하고 발전시키는 것을 목표로 합니다. 사용자 친화적인 그래픽 사용자 인터페이스(GUI)를 제공하여 AI 개발의 복잡한 과정을 시각적으로 쉽게 제어할 수 있도록 돕습니다.

**주요 목표:**
*   **인간 플레이 모방**: 사용자의 플레이 데이터를 수집하여 AI의 초기 행동 기반을 마련합니다.
*   **지능형 보상 설계**: YAML 파일을 통해 게임 내 특정 조건에 대한 보상 규칙을 유연하게 정의합니다.
*   **자율 학습**: 강화 학습 알고리즘(PPO)을 적용하여 AI가 게임 환경에서 스스로 최적의 전략을 찾아내도록 합니다.
*   **쉬운 공유**: 최종 학습된 AI 모델을 실행 파일(`.exe`) 형태로 패키징하여 쉽게 배포하고 공유할 수 있도록 합니다.

## 2. 개발 환경 및 필수 라이브러리 (Development Environment & Libraries)

*   **운영체제**: Windows (화면 캡처 및 조이스틱 통합에 최적화)
*   **Python 버전**: 3.9 ~ 3.11 권장
*   **주요 입력**: Xbox 360 Controller (조이스틱)
*   **핵심 라이브러리**:
    *   `PySide6`: 강력한 GUI 개발 프레임워크.
    *   `gymnasium`: 강화 학습 환경 표준 인터페이스.
    *   `opencv-python`: 이미지 처리 및 전처리.
    *   `mss`: 고속 화면 캡처.
    *   `pygame`: 조이스틱 입력 감지 및 처리.
    *   `torch`: 딥러닝 모델 구축 (Stable-Baselines3 백엔드).
    *   `stable-baselines3`: PPO 등 강화 학습 알고리즘 구현체.
    *   `tensorboard`: 학습 과정 시각화.
    *   `pyautogui`: (향후) 마우스/키보드 자동화 (선택 사항).
    *   `pyinstaller`: (최종) `.exe` 패키징.

## 3. 설치 및 환경 설정 (Installation & Setup)

1.  **프로젝트 클론**: (GitHub에 프로젝트가 올라간 후)
    ```bash
    git clone https://github.com/your-username/henribot.git
    cd henribot
    ```
2.  **가상 환경 생성 및 활성화**:
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```
3.  **필수 라이브러리 설치**:
    ```bash
    pip install PySide6 gymnasium numpy opencv-python mss pygame torch stable-baselines3 tensorboard pyautogui
    ```
4.  **조이스틱 연결**: Xbox 360 컨트롤러를 PC에 연결하고 정상 작동하는지 확인합니다.
5.  **게임 준비**: 대상 스팀 게임 (Journey, King of Clabs, Sky: Children of the Light 등)을 설치하고, **창 모드(Windowed) 또는 테두리 없는 창 모드(Borderless)로 1024x768 해상도에 (X=100, Y=100) 위치**에 고정하여 실행합니다. (전체 화면은 화면 캡처가 불가능합니다.)

## 4. 사용자 인터페이스 (GUI) 설명

PySide6로 개발된 GUI는 AI 봇 개발의 각 단계를 직관적으로 제어할 수 있도록 설계되었습니다.

*   **메인 창 (`AutoBot -Henri-JJ`)**:
    *   항상 위에 고정 (토글 가능), 드래그 이동 가능.
    *   [SKY], [Journey], [KoC] 버튼을 통해 각 게임별 서브 메뉴에 접근.
*   **게임별 서브 메뉴 (`[게임이름] - Menu`)**:
    *   독립적인 창으로 항상 위에 고정, 드래그 이동 가능.
    *   **Human Recording**:
        *   `Start Record`: 사용자의 조이스틱 플레이를 화면 캡처와 함께 녹화합니다. 녹화 데이터는 `henribot/[게임이름]/recording/` 폴더에 저장됩니다. (새로운 콘솔 창에서 진행되며, `q` 키로 수동 종료 가능).
        *   `Stop Record (Auto)`: 현재는 자동 종료 또는 'q' 키 수동 종료만 지원합니다. 일시정지 기능은 구현되지 않습니다.
    *   **Bot Recording (Human-in-the-loop)**: (미구현) 인간 개입형 봇 녹화 (인간의 긍정적 개입에 보상).
    *   **Bot Solo Play**: (미구현) AI 봇의 완전 자율 플레이 시작.
    *   **Preprocess Data**:
        *   녹화된 원본 데이터를 AI 학습에 적합한 형식 (84x84 그레이스케일, 정규화, `.npz` 파일)으로 전처리합니다.
        *   폴더 선택 다이얼로그를 통해 전처리할 특정 녹화 세션 폴더(`YYYYMMDD_HHMMSS`)를 직접 선택합니다.
    *   **Train Model**: (미구현) Behavioral Cloning 및 강화 학습 시작.
    *   **Edit YAML Config**:
        *   게임별 `config.yaml` 파일을 메모장으로 열어 AI의 보상 함수 규칙을 직접 정의합니다.
        *   파일이 없으면 기본 템플릿이 생성됩니다. 수정 후 메모장에서 `Ctrl+S`로 저장합니다.
    *   **Usage Guide**:
        *   현재 GUI의 사용 방법과 각 기능에 대한 상세 설명을 스크롤 가능한 새 창에서 제공합니다.
        *   내용을 직접 수정하고 저장(`Save Usage Guide` 버튼)할 수 있습니다. (`henribot/[게임이름]/usage_guide.txt` 파일로 저장/로드).

## 5. 학습 방식 (Learning Methodology)

AutoBot은 다단계 학습 방식을 채택하여 효율적이고 고도화된 AI 봇을 목표로 합니다.

1.  **인간 플레이 녹화 (Human Play Recording)**: AI의 초기 '교과서'가 될 원본 데이터를 수집합니다.
    *   **입력**: 사용자의 조이스틱 입력과 게임 화면 캡처.
    *   **도구**: `pygame`, `mss`.
2.  **데이터 전처리 (Data Preprocessing)**: 수집된 원본 데이터를 AI 모델이 이해하기 쉬운 형태로 변환합니다.
    *   **입력**: 원본 이미지 (1024x768 RGB) 및 조이스틱/버튼 데이터.
    *   **변환**: 리사이징 (84x84), 그레이스케일 변환, 픽셀 값 정규화 (0.0~1.0), 조이스틱 연속값 유지.
    *   **도구**: `OpenCV`, `numpy`.
    *   **출력**: `preprocessed_data_84x84.npz` (화면, 축 입력, 버튼 입력 배열 포함).
3.  **Behavioral Cloning (행동 모방)**: 전처리된 인간 플레이 데이터를 사용하여 AI의 '기본 실력'을 만듭니다.
    *   **알고리즘**: 지도 학습 (Supervised Learning).
    *   **도구**: `PyTorch`, `stable-baselines3` (PPO의 CNN Policy 초기화에 활용될 수 있음).
    *   **출력**: `bc_model.zip` (초기 정책 모델).
4.  **YAML 기반 보상 설계 (Reward Shaping)**: `config.yaml` 파일에 명시된 규칙에 따라 게임 내 특정 이벤트에 대한 보상을 정의합니다. 이는 AI가 원하는 행동을 더 빠르게 학습하도록 돕는 '힌트' 역할을 합니다.
    *   **도구**: `OpenCV` (화면 분석), `Tesseract OCR` (점수 등 텍스트 인식, 필요시).
5.  **Human-in-the-loop Reinforcement Learning (인간 개입 강화 학습)**: (향후 구현) AI가 플레이하는 도중 인간이 개입하면, 그 개입을 '좋은 선택'으로 간주하여 추가적인 보상을 제공함으로써 AI의 탐색(exploration) 문제를 해결하고 학습 효율을 높입니다.
6.  **자율 강화 학습 (Autonomous Reinforcement Learning)**: `Gymnasium` 커스텀 환경에서 PPO(Proximal Policy Optimization) 알고리즘을 사용하여 AI가 스스로 게임을 플레이하며 최적의 전략을 학습합니다.
    *   **알고리즘**: PPO (`stable-baselines3`).
    *   **환경**: `Gymnasium` 커스텀 환경 (게임 화면, 조이스틱 입력, 보상 로직 통합).
    *   **출력**: `final_model.zip`.

## 6. 폴더 구조 (Project Structure)
henribot/
│
├── venv/ # Python 가상 환경 (숨김 처리 권장)
│
├── journey/ # Journey 게임 관련 파일
│ ├── environment.py # Gymnasium 환경 정의 (미구현)
│ ├── record.py # 인간 플레이 녹화 스크립트
│ ├── preprocess.py # 녹화 데이터 전처리 스크립트
│ ├── train_bc.py # Behavioral Cloning 학습 스크립트 (미구현)
│ ├── train_rl.py # 강화 학습 (PPO) 스크립트 (미구현)
│ ├── config.yaml # 보상 규칙 정의 파일
│ ├── usage_guide.txt # 게임별 사용 가이드 텍스트 파일
│ ├── recording/ # 인간 플레이 녹화 데이터 저장
│ │ ├── screens/ # 캡처된 원본 이미지 (.png)
│ │ ├── actions.json # 조이스틱 입력 및 메타데이터 (.json)
│ │ └── preprocessed_data_84x84.npz # 전처리된 학습 데이터 (.npz)
│ └── models/ # 학습된 AI 모델 저장
│ ├── bc_model.zip # Behavioral Cloning 모델
│ └── final_model.zip # 최종 강화 학습 모델
│
├── king_of_claws/ # King of Claws (koc) 게임 관련 파일 (journey와 동일 구조)
│ └── ... (동일 구조)
│
├── sky_children/ # Sky: Children of the Light 게임 관련 파일 (journey와 동일 구조)
│ └── ... (동일 구조)
│
├── utils/ # 공용 유틸리티 모듈
│ ├── capture.py # 화면 캡처 및 이미지 전처리 함수
│ └── joystick.py # 조이스틱 입력 처리 함수
│
├── run.py # 메인 GUI 애플리케이션 실행 파일
├── check_install.py # 라이브러리 설치 확인 스크립트
└── README.md # 현재 프로젝트 설명 문서
code
Code
## 7. 사용 방법 (How to Use)

1.  **환경 설정**: 위에 설명된 '설치 및 환경 설정' 단계를 완료합니다.
2.  **AutoBot 실행**:
    ```bash
    .\venv\Scripts\activate
    python run.py
    ```
3.  **게임 선택**: 메인 창에서 플레이할 게임 버튼 (예: `KoC`)을 클릭하여 해당 게임의 서브 메뉴를 엽니다.
4.  **인간 플레이 녹화**:
    *   선택한 게임의 `record.py`가 새 콘솔 창에서 실행됩니다.
    *   게임을 조이스틱으로 플레이합니다.
    *   녹화는 설정된 시간(기본 30초) 후에 자동으로 종료되거나, 콘솔 창에서 `q` 키를 눌러 수동으로 종료할 수 있습니다.
    *   녹화된 데이터는 `henribot/[게임이름]/recording/YYYYMMDD_HHMMSS/` 폴더에 저장됩니다.
5.  **데이터 전처리**:
    *   `Preprocess Data` 버튼을 클릭합니다.
    *   폴더 선택 다이얼로그에서 **방금 녹화한 `YYYYMMDD_HHMMSS` 형식의 녹화 세션 폴더를 선택**하고 '폴더 선택' 버튼을 클릭합니다.
    *   새 콘솔 창에서 전처리 진행 상황이 표시되며, 완료 후 선택한 세션 폴더 안에 `preprocessed_data_84x84.npz` 파일이 생성됩니다.
6.  **Usage Guide 및 YAML 편집**:
    *   `Usage Guide` 버튼으로 UI 사용법을 확인하고 필요시 수정/저장합니다.
    *   `Edit YAML Config` 버튼으로 보상 규칙 파일을 편집합니다. (메모장에서 `Ctrl+S`로 저장)

## 8. 기여 (Contributing)

이 프로젝트는 지속적으로 발전할 예정입니다. 기능 추가, 버그 수정, 문서 개선 등 모든 형태의 기여를 환영합니다.