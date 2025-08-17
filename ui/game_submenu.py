import os
import sys
import subprocess
import json
import time
from datetime import datetime
import cv2
import numpy as np

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QDialog,
    QTextEdit, QFileDialog, QMessageBox, QApplication
)
from PySide6.QtCore import Qt, QPoint, QSize, QTimer, QThread, Signal
from PySide6.QtGui import QMouseEvent, QFont, QColor

# PROJECT_ROOT를 현재 파일 위치에서 상위 폴더 (henribot 루트)로 설정
_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.abspath(os.path.join(_current_dir, '..'))
if _project_root not in sys.path:
    sys.path.append(_project_root)

# utils 모듈 임포트
from utils.capture import ScreenCapture
from utils.joystick import JoystickInput

# 녹화 로직을 담을 QThread
class RecorderThread(QThread):
    finished = Signal(str) # 작업 완료 시 메시지 전달
    error = Signal(str)    # 오류 발생 시 메시지 전달
    progress = Signal(int, int) # (현재 프레임, 총 프레임) 진행률 전달 (필요시 사용)

    def __init__(self, game_name, duration_minutes):
        super().__init__()
        self.game_name = game_name
        self.duration_minutes = duration_minutes
        self._is_running = False

    def run(self):
        self._is_running = True
        
        try:
            base_record_path = os.path.join(_project_root, self.game_name, "recording", datetime.now().strftime("%Y%m%d_%H%M%S"))
            screens_path = os.path.join(base_record_path, "screens")
            actions_file = os.path.join(base_record_path, "actions.json")
            os.makedirs(screens_path, exist_ok=True)

            joystick_input = JoystickInput(joystick_id=0)
            if joystick_input.joystick is None:
                raise RuntimeError("No joystick detected.")

            screen_cap = ScreenCapture(x=100, y=100, width=1024, height=768)
            test_frame = screen_cap.grab_frame()
            if test_frame is None or test_frame.size == 0:
                raise RuntimeError("Screen capture failed.")

            frames_data = []
            actions_data = []
            start_time = time.time()
            frame_idx = 0

            while self._is_running:
                current_time_loop = time.time()
                elapsed_time = current_time_loop - start_time

                if elapsed_time > self.duration_minutes * 60:
                    break

                raw_frame = screen_cap.grab_frame()
                frame_filename = os.path.join(screens_path, f"{frame_idx:05d}.png")
                cv2.imwrite(frame_filename, raw_frame)
                
                joystick_state = joystick_input.get_input()

                frames_data.append(frame_filename)
                actions_data.append({
                    "frame_idx": frame_idx,
                    "joystick": {"axes": joystick_state["axes"], "buttons": joystick_state["buttons"]},
                    "timestamp": elapsed_time
                })

                frame_idx += 1
                time.sleep(1/18) # 약 18 FPS

            with open(actions_file, 'w') as f:
                json.dump(actions_data, f, indent=4)
            
            joystick_input.quit()
            self.finished.emit("Recording completed successfully.")

        except Exception as e:
            self.error.emit(str(e))
        finally:
            self._is_running = False

    def stop(self):
        self._is_running = False

class UsageGuideDialog(QDialog):
    # ... (이 클래스는 이전과 동일하므로 생략)
    # ... (전체 코드를 제공하기 위해 아래에 다시 포함시킴)
    pass

class GameSubMenu(QDialog):
    # ... (이 클래스는 이전과 동일하므로 생략)
    # ... (전체 코드를 제공하기 위해 아래에 다시 포함시킴)
    pass

# 아래에 전체 코드를 다시 제공합니다.

# ... 이전 코드와 동일 ...
# UsageGuideDialog 클래스
class UsageGuideDialog(QDialog):
    def __init__(self, game_name):
        super().__init__()
        self.game_name = game_name
        self.setWindowTitle(f"{game_name} - Usage Guide")
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(700, 500)

        self.oldPos = None
        self.is_dragging_top_bar = False

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.top_bar_widget = QWidget()
        self.top_bar_layout = QHBoxLayout(self.top_bar_widget)
        self.top_bar_layout.setContentsMargins(10, 5, 5, 5)
        self.top_bar_layout.setSpacing(5)

        self.title_label = QLabel(f"{game_name} - Usage Guide")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.title_label.setStyleSheet("color: white;")

        self.close_button = QPushButton("X")
        self.close_button.setFixedSize(25, 25)
        self.close_button.setFont(QFont("Arial", 12, QFont.Bold))
        self.close_button.setStyleSheet("background-color: #f44336; color: white; border-radius: 5px; padding: 0px; line-height: 25px;")
        self.close_button.clicked.connect(self.close)

        self.top_bar_layout.addWidget(self.title_label)
        self.top_bar_layout.addStretch()
        self.top_bar_layout.addWidget(self.close_button)

        self.top_bar_widget.setStyleSheet("background-color: #262626; border-top-left-radius: 10px; border-top-right-radius: 10px;")
        self.top_bar_widget.setFixedHeight(35)

        self.top_bar_widget.mousePressEvent = self._mousePressEvent_draggable
        self.top_bar_widget.mouseMoveEvent = self._mouseMoveEvent_draggable
        self.top_bar_widget.mouseReleaseEvent = self._mouseReleaseEvent_draggable

        self.main_layout.addWidget(self.top_bar_widget)

        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background-color: #FFD700; border-bottom-left-radius: 10px; border-bottom-right-radius: 10px;")
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(10, 10, 10, 10)
        self.content_layout.setSpacing(10)
        
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(False)
        self.text_edit.setFont(QFont("Arial", 10))
        self.text_edit.setStyleSheet("background-color: #FFD700; color: black; border: 1px solid #FFD700;")
        self.content_layout.addWidget(self.text_edit)

        self.save_button = QPushButton("Save Usage Guide")
        self.save_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: 1px solid #388E3C;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #388E3C;
            }
        """)
        self.save_button.clicked.connect(self.save_usage_guide)
        self.content_layout.addWidget(self.save_button)

        self.main_layout.addWidget(self.content_widget)
        self.main_layout.addStretch()

        self.load_usage_guide()

        self.setStyleSheet("""
            QDialog {
                background-color: #FFD700; 
                border-radius: 10px;
            }
            QLabel {
                color: black;
            }
            QPushButton {
                background-color: #555555;
                color: black; 
                border: 1px solid #777777;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #777777;
                color: black;
            }
            #top_bar_widget QLabel { 
                color: white; 
            }
        """)
        self.top_bar_widget.setObjectName("top_bar_widget")

    def _mousePressEvent_draggable(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.oldPos = event.globalPosition().toPoint()
            self.is_dragging_top_bar = True

    def _mouseMoveEvent_draggable(self, event: QMouseEvent):
        if self.oldPos and self.is_dragging_top_bar:
            delta = event.globalPosition().toPoint() - self.oldPos
            self.move(self.pos() + delta)
            self.oldPos = event.globalPosition().toPoint()

    def _mouseReleaseEvent_draggable(self, event: QMouseEvent):
        self.oldPos = None
        self.is_dragging_top_bar = False
    
    def get_usage_guide_path(self):
        return os.path.join(_project_root, self.game_name, "usage_guide.txt")

    def load_usage_guide(self):
        file_path = self.get_usage_guide_path()
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    self.text_edit.setText(f.read())
            else:
                initial_text = (
                    f"--- {self.game_name} Usage Guide ---\n\n"
                    "**1. Game Setup**: \n"
                    "   - Ensure the game is running in windowed mode (1024x768) at position (100,100).\n"
                    "   - Game window must be visible and active for proper recording.\n\n"
                    "**2. Human Recording (`Start Record` button)**:\n"
                    "   - **Purpose**: Records your manual gameplay (screen captures + joystick inputs) for Behavioral Cloning.\n"
                    "   - **How to use**: Click 'Start Record'. The UI's REC indicator will blink, and recording starts in the background.\n"
                    "   - **Stopping**: Click the 'Stop Record' button on the UI. The recording will also automatically stop after the set duration (currently 0.5 minutes for testing).\n"
                    "   - **Data saved in**: `henribot/{game_name}/recording/{timestamp}/screens/` (images) and `actions.json` (input data).\n"
                    "   - **Note**: No separate console window is needed anymore.\n\n"
                    "**3. Bot Recording (Human-in-the-loop) (`Start Bot Record` button)**: (Not yet implemented)\n"
                    "   - **Purpose**: A bot plays, but you can intervene with your joystick/keyboard. Human interventions are logged as positive examples to guide the bot's learning.\n"
                    "   - **How to use**: Will launch a bot playing with human input detection.\n\n"
                    "**4. Bot Solo Play (`Bot Solo Play` button)**: (Not yet implemented)\n"
                    "   - **Purpose**: The AI bot plays the game completely autonomously using its trained model.\n"
                    "   - **How to use**: Will launch the bot in full autonomous mode.\n\n"
                    "**5. Preprocess Data (`Preprocess Data` button)**:\n"
                    "   - **Purpose**: Converts raw recorded data (images, actions) into a format suitable for AI training (e.g., resizing images to 84x84, grayscale, normalization).\n"
                    "   - **How to use**: Click to open a folder selection dialog. Navigate to and select a specific recording session folder (e.g., `YYYYMMDD_HHMMSS` folder inside `henribot/{game_name}/recording/`). A new console window will show preprocessing progress.\n"
                    "   - **Output**: A `preprocessed_data_84x84.npz` file will be saved inside the selected recording session folder.\n\n"
                    "**6. Train Model (`Train Model` button)**: (Not yet implemented)\n"
                    "   - **Purpose**: Initiates the AI model training process (Behavioral Cloning first, then Reinforcement Learning).\n"
                    "   - **How to use**: Will open a dialog to select training parameters and start the learning process. Training progress can be monitored via TensorBoard.\n\n"
                    "**7. Edit YAML Config (`Edit YAML Config` button)**:\n"
                    "   - **Purpose**: Allows you to define custom reward shaping rules in a `config.yaml` file. These rules help guide the AI's learning by providing explicit rewards for desired in-game conditions.\n"
                    "   - **How to use**: Click to open the `config.yaml` file for the selected game in Notepad.\n"
                    "     - If the file doesn't exist, a basic template will be created.\n"
                    "     - **Saving**: Simply save the file using Ctrl+S or File -> Save within Notepad itself.\n"
                    "     - **YAML Structure Example**:\n"
                    "       ```yaml\n"
                    "       rules:\n"
                    "         - condition: \"enemy_near\"\n"
                    "           reward: 5\n"
                    "           description: \"적이 가까이 있을 때 긍정적인 보상\"\n"
                    "         - condition: \"score_increase\"\n"
                    "           reward: 10\n"
                    "           description: \"점수가 증가할 때 보상 (OCR 필요)\"\n"
                    "       ```\n"
                    "   - **Important**: Implementing these conditions requires advanced image processing (e.g., OpenCV for object detection, Tesseract OCR for text recognition) to detect specific in-game events from the screen. This is a complex part of AI development.\n\n"
                    "**General Note**: Ensure your Xbox 360 controller is connected and recognized by the system before starting any recording or bot play sessions."
                )
                self.text_edit.setText(initial_text)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(initial_text)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load/create usage guide file: {e}", QMessageBox.Ok)

    def save_usage_guide(self):
        file_path = self.get_usage_guide_path()
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(self.text_edit.toPlainText())
            QMessageBox.information(self, "Save Success", "Usage guide saved successfully.", QMessageBox.Ok)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save usage guide: {e}", QMessageBox.Ok)

class GameSubMenu(QDialog):
    def __init__(self, game_name):
        super().__init__()
        self.game_name = game_name
        self.setWindowTitle(f"{game_name} - Menu")
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.oldPos = None
        self.is_dragging_top_bar = False
        
        self.recorder_thread = None # 녹화 스레드

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.top_bar_widget = QWidget()
        self.top_bar_layout = QHBoxLayout(self.top_bar_widget)
        self.top_bar_layout.setContentsMargins(10, 5, 5, 5)
        self.top_bar_layout.setSpacing(5)

        self.title_label = QLabel(f"{game_name} - Menu")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.title_label.setStyleSheet("color: white;")

        self.close_button = QPushButton("X")
        self.close_button.setFixedSize(25, 25)
        self.close_button.setFont(QFont("Arial", 12, QFont.Bold))
        self.close_button.setStyleSheet("background-color: #f44336; color: white; border-radius: 5px; padding: 0px; line-height: 25px;")
        self.close_button.clicked.connect(self.close)

        self.top_bar_layout.addWidget(self.title_label)
        self.top_bar_layout.addStretch()
        self.top_bar_layout.addWidget(self.close_button)

        self.top_bar_widget.setStyleSheet("background-color: #262626; border-top-left-radius: 10px; border-top-right-radius: 10px;")
        self.top_bar_widget.setFixedHeight(35)

        self.top_bar_widget.mousePressEvent = self._mousePressEvent_draggable
        self.top_bar_widget.mouseMoveEvent = self._mouseMoveEvent_draggable
        self.top_bar_widget.mouseReleaseEvent = self._mouseReleaseEvent_draggable

        self.main_layout.addWidget(self.top_bar_widget)

        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background-color: #FFD700; border-bottom-left-radius: 10px; border-bottom-right-radius: 10px;")
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(10, 10, 10, 10)
        self.content_layout.setSpacing(10)
        self.main_layout.addWidget(self.content_widget)
        self.main_layout.addStretch()

        # --- Human Recording 섹션 ---
        self.human_record_label = QLabel("Human Recording:")
        self.human_record_label.setFont(QFont("Arial", 10, QFont.Bold))
        self.content_layout.addWidget(self.human_record_label)
        human_record_buttons_layout = QHBoxLayout()
        
        self.start_record_btn = QPushButton("Start Record")
        self.start_record_btn.clicked.connect(self.start_human_recording)
        
        self.stop_record_btn = QPushButton("Stop Record")
        self.stop_record_btn.clicked.connect(self.stop_human_recording)
        self.stop_record_btn.setEnabled(False) 
        self.stop_record_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: 1px solid #c62828;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c62828;
            }
        """)

        self.record_status_label = QLabel("Ready")
        self.record_status_label.setFont(QFont("Arial", 10, QFont.Bold))
        self.record_status_label.setAlignment(Qt.AlignCenter)
        self.record_status_label.setStyleSheet("color: black;")
        self.record_status_label.setFixedSize(120, 30)

        self.blink_timer = QTimer(self)
        self.blink_timer.timeout.connect(self.toggle_record_status_color)
        self.is_record_status_red = False

        human_record_buttons_layout.addWidget(self.start_record_btn)
        human_record_buttons_layout.addWidget(self.stop_record_btn)
        human_record_buttons_layout.addWidget(self.record_status_label)
        self.content_layout.addLayout(human_record_buttons_layout)
        
        # --- Bot Recording 섹션 ---
        self.bot_record_label = QLabel("Bot Recording (Human-in-the-loop):")
        self.bot_record_label.setFont(QFont("Arial", 10, QFont.Bold))
        self.content_layout.addWidget(self.bot_record_label)
        bot_record_buttons_layout = QHBoxLayout()
        self.record_bot_btn = QPushButton("Start Bot Record")
        self.record_bot_btn.clicked.connect(self.start_bot_recording)
        self.stop_bot_btn_bot = QPushButton("Stop Bot Record (Auto)")
        self.stop_bot_btn_bot.setEnabled(False) 
        bot_record_buttons_layout.addWidget(self.record_bot_btn)
        bot_record_buttons_layout.addWidget(self.stop_bot_btn_bot)
        self.content_layout.addLayout(bot_record_buttons_layout)

        self.bot_solo_btn = QPushButton("Bot Solo Play")
        self.bot_solo_btn.clicked.connect(self.start_bot_solo_play)
        self.content_layout.addWidget(self.bot_solo_btn)

        self.preprocess_btn = QPushButton("Preprocess Data")
        self.preprocess_btn.clicked.connect(self.open_preprocess_dialog)
        self.content_layout.addWidget(self.preprocess_btn)

        self.train_btn = QPushButton("Train Model")
        self.train_btn.clicked.connect(self.open_train_dialog)
        self.content_layout.addWidget(self.train_btn)

        self.yaml_config_btn = QPushButton("Edit YAML Config")
        self.yaml_config_btn.clicked.connect(self.open_yaml_editor)
        self.content_layout.addWidget(self.yaml_config_btn)

        self.usage_btn = QPushButton("Usage Guide")
        self.usage_btn.clicked.connect(self.show_usage_guide)
        self.content_layout.addWidget(self.usage_btn)
        
        self.setStyleSheet("""
            QDialog {
                background-color: #FFD700;
                border-radius: 10px;
            }
            QLabel {
                color: black; 
            }
            QPushButton { 
                background-color: #555555;
                color: black; 
                border: 1px solid #777777;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #777777;
                color: black;
            }
            #top_bar_widget QLabel { 
                color: white; 
            }
        """)
        self.top_bar_widget.setObjectName("top_bar_widget")

    def _mousePressEvent_draggable(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.oldPos = event.globalPosition().toPoint()
            self.is_dragging_top_bar = True

    def _mouseMoveEvent_draggable(self, event: QMouseEvent):
        if self.oldPos and self.is_dragging_top_bar:
            delta = event.globalPosition().toPoint() - self.oldPos
            self.move(self.pos() + delta)
            self.oldPos = event.globalPosition().toPoint()

    def _mouseReleaseEvent_draggable(self, event: QMouseEvent):
        self.oldPos = None
        self.is_dragging_top_bar = False

    def toggle_record_status_color(self):
        if self.is_record_status_red:
            self.record_status_label.setStyleSheet("background-color: transparent; color: black;")
        else:
            self.record_status_label.setStyleSheet("background-color: red; color: white;")
        self.is_record_status_red = not self.is_record_status_red
    
    def on_recording_finished(self, message):
        self.blink_timer.stop()
        self.record_status_label.setText("Ready")
        self.record_status_label.setStyleSheet("color: black;")
        self.start_record_btn.setEnabled(True)
        self.stop_record_btn.setEnabled(False)
        QMessageBox.information(self, "Recording Completed", message, QMessageBox.Ok)
        self.recorder_thread = None

    def on_recording_error(self, error_message):
        self.blink_timer.stop()
        self.record_status_label.setText("Error")
        self.record_status_label.setStyleSheet("color: red;")
        self.start_record_btn.setEnabled(True)
        self.stop_record_btn.setEnabled(False)
        QMessageBox.critical(self, "Recording Error", f"An error occurred during recording:\n{error_message}", QMessageBox.Ok)
        self.recorder_thread = None

    def start_human_recording(self):
        if self.recorder_thread and self.recorder_thread.isRunning():
            QMessageBox.warning(self, "Recording in Progress", "Recording is already active.", QMessageBox.Ok)
            return

        self.recorder_thread = RecorderThread(self.game_name, 0.5)
        self.recorder_thread.finished.connect(self.on_recording_finished)
        self.recorder_thread.error.connect(self.on_recording_error)
        self.recorder_thread.start()

        self.record_status_label.setText("REC")
        self.record_status_label.setStyleSheet("background-color: red; color: white;")
        self.is_record_status_red = True
        self.blink_timer.start(500)
        self.start_record_btn.setEnabled(False)
        self.stop_record_btn.setEnabled(True)

    def stop_human_recording(self):
        if self.recorder_thread and self.recorder_thread.isRunning():
            self.recorder_thread.stop()
        else:
            QMessageBox.information(self, "No Recording", "No recording session is currently active.", QMessageBox.Ok)

    def open_preprocess_dialog(self):
        # Preprocess는 여전히 외부 스크립트로 실행 (파일 I/O가 많아서 분리하는 것이 유리)
        initial_dir = os.path.join(_project_root, self.game_name, "recording")
        os.makedirs(initial_dir, exist_ok=True)
        
        session_path = QFileDialog.getExistingDirectory(
            self, 
            "Select Recording Session Folder to Preprocess", 
            initial_dir
        )

        if session_path:
            QMessageBox.information(self, "Preprocessing Info", 
                                    "Starting data preprocessing. A console window will appear with progress. The UI will NOT freeze.", QMessageBox.Ok)
            
            # Preprocess는 Popen을 사용하되, QTimer로 모니터링
            self._execute_script("preprocess.py", "preprocess.py", "--game_name", self.game_name, "--session_path", session_path)
            
    # ... (다른 함수들은 그대로 유지)
    def start_bot_recording(self):
        QMessageBox.information(self, "Feature Not Implemented", "Bot recording with human intervention is not yet implemented.", QMessageBox.Ok)

    def start_bot_solo_play(self):
        QMessageBox.information(self, "Feature Not Implemented", "Bot solo play is not yet implemented.", QMessageBox.Ok)

    def open_train_dialog(self):
        QMessageBox.information(self, "Feature Not Implemented", "Train dialog is not yet implemented.", QMessageBox.Ok)

    def open_yaml_editor(self):
        yaml_path = os.path.join(_project_root, self.game_name, "config.yaml")
        try:
            if not os.path.exists(yaml_path):
                with open(yaml_path, 'w', encoding='utf-8') as f:
                    f.write("# Reward shaping rules for " + self.game_name + "\n"
                            "# AI 학습을 위한 보상 규칙을 정의합니다.\n"
                            "# 'condition'은 게임 내 특정 상태나 이벤트를 나타내고,\n"
                            "# 'reward'는 해당 조건이 충족될 때 AI에게 주어지는 보상 값입니다.\n"
                            "# 'description'은 이 규칙에 대한 설명을 제공합니다.\n"
                            "#\n"
                            "# 주의: 이러한 조건들은 실제 게임 화면에서 탐지되어야 하며,\n"
                            "# 이를 위해서는 OpenCV를 이용한 이미지 분석(객체 감지, 색상 분석 등)이나\n"
                            "# Tesseract OCR을 이용한 텍스트 인식(점수, 체력 등)과 같은 구현이 필요합니다.\n"
                            "# 이는 AI 개발에서 가장 복잡한 부분 중 하나입니다.\n"
                            "rules:\n"
                            "  - condition: \"enemy_near\"\n"
                            "    reward: 5\n"
                            "    description: \"적이 가까이 있을 때 긍정적인 보상\"\n"
                            "  - condition: \"score_increase\"\n"
                            "    reward: 10\n"
                            "    description: \"점수가 증가할 때 보상 (OCR 필요)\"\n"
                            "  - condition: \"player_taking_damage\"\n"
                            "    reward: -20\n"
                            "    description: \"플레이어가 피해를 입을 때 부정적인 보상\"\n"
                            "  - condition: \"game_over\"\n"
                            "    reward: -100\n"
                            "    description: \"게임 오버 상태일 때 큰 부정적인 보상\"\n"
                            "  - condition: \"collected_item_type_A\"\n"
                            "    reward: 15\n"
                            "    description: \"특정 아이템 (A형)을 획득했을 때 보상\"\n"
                            "  - condition: \"reached_checkpoint\"\n"
                            "    reward: 50\n"
                            "    description: \"체크포인트에 도달했을 때 큰 보상\"\n")
            subprocess.Popen(['notepad.exe', yaml_path])
            QMessageBox.information(self, "YAML Editor", "The config.yaml file has been opened in Notepad.\n"
                                    "Please make your changes and save the file using Ctrl+S or File -> Save within Notepad.", QMessageBox.Ok)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to open YAML file: {e}", QMessageBox.Ok)

    def show_usage_guide(self):
        guide_dialog = UsageGuideDialog(self.game_name)
        guide_dialog.exec()