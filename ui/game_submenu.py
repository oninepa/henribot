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
    QTextEdit, QFileDialog, QMessageBox, QApplication, QProgressDialog
)
from PySide6.QtCore import Qt, QPoint, QSize, QTimer, QThread, Signal
from PySide6.QtGui import QMouseEvent, QFont, QColor

_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.abspath(os.path.join(_current_dir, '..'))
if _project_root not in sys.path:
    sys.path.append(_project_root)

from utils.capture import ScreenCapture
from utils.joystick import JoystickInput

# ... RecorderThread, PreprocessThread, TrainBCThread 클래스 정의 (위 코드와 동일) ...

class RecorderThread(QThread):
    finished = Signal(str)
    error = Signal(str)

    def __init__(self, game_name, duration_minutes):
        super().__init__()
        self.game_name = game_name
        self.duration_minutes = duration_minutes
        self._is_running = True

    def run(self):
        try:
            base_record_path = os.path.join(_project_root, self.game_name, "recording", datetime.now().strftime("%Y%m%d_%H%M%S"))
            screens_path = os.path.join(base_record_path, "screens")
            actions_file = os.path.join(base_record_path, "actions.json")
            os.makedirs(screens_path, exist_ok=True)

            joystick_input = JoystickInput(joystick_id=0)
            if joystick_input.joystick is None:
                raise RuntimeError("No joystick detected.")

            screen_cap = ScreenCapture(x=100, y=100, width=1024, height=768)
            time.sleep(0.5)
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
                actions_data.append({"frame_idx": frame_idx, "joystick": joystick_state, "timestamp": elapsed_time})
                frame_idx += 1
                time.sleep(max(0, 1/18 - (time.time() - current_time_loop)))

            with open(actions_file, 'w') as f:
                json.dump(actions_data, f, indent=4)
            joystick_input.quit()
            self.finished.emit("Recording completed successfully.")
        except Exception as e:
            if 'joystick_input' in locals() and pygame.get_init():
                joystick_input.quit()
            self.error.emit(str(e))
        finally:
            self._is_running = False

    def stop(self):
        self._is_running = False

class PreprocessThread(QThread):
    finished = Signal(str)
    error = Signal(str)
    progress = Signal(int, int)

    def __init__(self, session_path):
        super().__init__()
        self.session_path = session_path
        self._is_running = True

    def run(self):
        # ... (이전과 동일) ...
        try:
            screens_dir = os.path.join(self.session_path, "screens")
            actions_file = os.path.join(self.session_path, "actions.json")
            if not os.path.exists(screens_dir) or not os.path.exists(actions_file):
                raise FileNotFoundError("Recording session data not found.")

            with open(actions_file, 'r') as f:
                actions_data = json.load(f)

            total_frames = len(actions_data)
            preprocessed_frames = []
            preprocessed_actions = []
            screen_processor = ScreenCapture() 

            for i, action_entry in enumerate(actions_data):
                if not self._is_running:
                    self.error.emit("Preprocessing was cancelled.")
                    return

                frame_idx = action_entry["frame_idx"]
                frame_filename = os.path.join(screens_dir, f"{frame_idx:05d}.png")
                raw_frame = cv2.imread(frame_filename)
                if raw_frame is None: continue

                processed_frame = screen_processor.preprocess(raw_frame, size=(84, 84))
                preprocessed_frames.append(processed_frame)
                preprocessed_actions.append(action_entry["joystick"])
                self.progress.emit(i + 1, total_frames)

            frames_array = np.array(preprocessed_frames, dtype=np.float32)
            axes_array = np.array([a['axes'] for a in preprocessed_actions], dtype=np.float32)
            buttons_array = np.array([a['buttons'] for a in preprocessed_actions], dtype=np.int32)

            output_filename = os.path.join(self.session_path, f"preprocessed_data_84x84.npz")
            np.savez_compressed(output_filename, frames=frames_array, axes=axes_array, buttons=buttons_array)
            self.finished.emit("Preprocessing completed successfully.")
        except Exception as e:
            self.error.emit(str(e))
        finally:
            self._is_running = False
            
    def stop(self):
        self._is_running = False

class TrainBCThread(QThread):
    finished = Signal(str)
    error = Signal(str)
    progress = Signal(int, int, float) # (현재 에포크, 전체 에포크, 손실)

    def __init__(self, preprocessed_data_path, output_model_path, epochs=10, batch_size=64):
        super().__init__()
        self.preprocessed_data_path = preprocessed_data_path
        self.output_model_path = output_model_path
        self.epochs = epochs
        self.batch_size = batch_size
        self._is_running = True

    def run(self):
        try:
            # stable_baselines3-contrib 라이브러리의 BC 클래스를 사용
            # 먼저 contrib 라이브러리가 설치되어 있는지 확인
            try:
                from sb3_contrib import BC
            except ImportError:
                self.error.emit("stable-baselines3-contrib is not installed.\nPlease run: pip install sb3-contrib")
                return

            from stable_baselines3.common.utils import get_device
            from stable_baselines3.common.buffers import ReplayBuffer
            from stable_baselines3.common.vec_env import DummyVecEnv
            import torch as th
            from gymnasium import spaces
            import gymnasium as gym

            data = np.load(self.preprocessed_data_path)
            frames = data['frames']
            axes = data['axes']

            # BC 클래스를 위해 데이터 형태 변경: (N, 84, 84) -> (N, 1, 84, 84)
            frames = np.expand_dims(frames, axis=1)

            # 가짜 환경 클래스 정의
            class DummyEnv(gym.Env):
                def __init__(self):
                    super(DummyEnv, self).__init__()
                    self.observation_space = spaces.Box(low=0, high=1, shape=(1, 84, 84), dtype=np.float32)
                    self.action_space = spaces.Box(low=-1, high=1, shape=(axes.shape[1],), dtype=np.float32)
                def step(self, action): return np.zeros((1, 84, 84)), 0, False, False, {}
                def reset(self, seed=None): return np.zeros((1, 84, 84)), {}
                def render(self, mode='human'): pass
                def close(self): pass

            # VecEnv 형태로 래핑
            dummy_vec_env = DummyVecEnv([lambda: DummyEnv()])
            
            # BC 모델 생성. 이 클래스는 Behavioral Cloning을 위해 특별히 설계됨.
            model = BC(
                policy='CnnPolicy',
                env=dummy_vec_env,
                device=get_device(),
                verbose=1
            )
            
            # ReplayBuffer에 전문가(human) 데이터 채우기
            replay_buffer = ReplayBuffer(
                buffer_size=len(frames),
                observation_space=dummy_vec_env.observation_space,
                action_space=dummy_vec_env.action_space,
                device=get_device(),
                handle_timeout_termination=False
            )
            replay_buffer.add(frames, frames, axes, np.zeros((len(frames),)), np.zeros((len(frames),)))

            # BC 모델 학습
            model.pretrain(
                replay_buffer,
                n_epochs=self.epochs,
                batch_size=self.batch_size,
                progress_callback=lambda epoch, total_epochs, loss: self.progress.emit(epoch, total_epochs, loss)
            )
            
            model.save(self.output_model_path)
            self.finished.emit(f"Training completed successfully.\nModel saved to: {self.output_model_path}")

        except Exception as e:
            import traceback
            traceback.print_exc() # 오류를 터미널에 출력
            self.error.emit(str(e))
        finally:
            self._is_running = False
    
    def stop(self):
        self._is_running = False

# GameSubMenu 클래스 (위에서 정의된 스레드들을 사용)
class GameSubMenu(QDialog):
    # ... (생략된 __init__ 및 다른 함수들을 포함한 완전한 코드) ...
    def __init__(self, game_name):
        super().__init__()
        self.game_name = game_name
        self.setWindowTitle(f"{game_name} - Menu")
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.oldPos = None
        self.is_dragging_top_bar = False
        
        self.recorder_thread = None
        self.preprocess_thread = None
        self.train_thread = None
        self.progress_dialog = None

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
                background-color: #f44336; color: white; border: 1px solid #c62828;
                border-radius: 5px; padding: 8px 15px; font-weight: bold;
            }
            QPushButton:hover { background-color: #c62828; }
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
                background-color: #FFD700; border-radius: 10px;
            }
            QLabel { color: black; }
            QPushButton { 
                background-color: #555555; color: black; 
                border: 1px solid #777777; border-radius: 5px;
                padding: 8px 15px; font-weight: bold;
            }
            QPushButton:hover { background-color: #777777; color: black; }
            #top_bar_widget QLabel { color: white; }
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
    
    def update_preprocess_progress(self, current, total):
        if self.progress_dialog:
            self.progress_dialog.setMaximum(total)
            self.progress_dialog.setValue(current)
            self.progress_dialog.setLabelText(f"Preprocessing... {current}/{total}")

    def on_preprocess_finished(self, message):
        self.progress_dialog.setValue(self.progress_dialog.maximum()) # 100% 채우기
        self.record_status_label.setText("Ready")
        QMessageBox.information(self, "Preprocessing Completed", message, QMessageBox.Ok)
        self.preprocess_thread = None

    def on_preprocess_error(self, error_message):
        if self.progress_dialog: self.progress_dialog.close()
        self.record_status_label.setText("Error")
        QMessageBox.critical(self, "Preprocessing Error", error_message, QMessageBox.Ok)
        self.preprocess_thread = None

    def cancel_process(self):
        if self.preprocess_thread and self.preprocess_thread.isRunning():
            self.preprocess_thread.stop()
        if self.train_thread and self.train_thread.isRunning():
            self.train_thread.stop()

    def open_preprocess_dialog(self):
        initial_dir = os.path.join(_project_root, self.game_name, "recording")
        session_path = QFileDialog.getExistingDirectory(self, "Select Recording Session Folder", initial_dir)
        if session_path:
            self.progress_dialog = QProgressDialog("Preprocessing data...", "Cancel", 0, 100, self)
            self.progress_dialog.setWindowModality(Qt.WindowModal)
            self.progress_dialog.setAutoClose(False) # 자동으로 닫히지 않게
            self.progress_dialog.canceled.connect(self.cancel_process)
            
            self.preprocess_thread = PreprocessThread(session_path)
            self.preprocess_thread.progress.connect(self.update_preprocess_progress)
            self.preprocess_thread.finished.connect(self.on_preprocess_finished)
            self.preprocess_thread.error.connect(self.on_preprocess_error)
            self.preprocess_thread.start()
            self.record_status_label.setText("Processing...")
    
    def update_train_progress(self, epoch, total_epochs, loss):
        if self.progress_dialog:
            self.progress_dialog.setMaximum(total_epochs)
            self.progress_dialog.setValue(epoch)
            self.progress_dialog.setLabelText(f"Epoch {epoch}/{total_epochs}\nLoss: {loss:.6f}")

    def on_train_finished(self, message):
        self.progress_dialog.setValue(self.progress_dialog.maximum())
        self.record_status_label.setText("Ready")
        QMessageBox.information(self, "Training Completed", message, QMessageBox.Ok)
        self.train_thread = None

    def on_train_error(self, error_message):
        if self.progress_dialog: self.progress_dialog.close()
        self.record_status_label.setText("Error")
        QMessageBox.critical(self, "Training Error", error_message, QMessageBox.Ok)
        self.train_thread = None

    def open_train_dialog(self):
        initial_dir = os.path.join(_project_root, self.game_name, "recording")
        session_path = QFileDialog.getExistingDirectory(self, "Select Preprocessed Session Folder", initial_dir)
        if session_path:
            preprocessed_file = os.path.join(session_path, "preprocessed_data_84x84.npz")
            if not os.path.exists(preprocessed_file):
                QMessageBox.warning(self, "File Not Found", "preprocessed_data_84x84.npz not found.")
                return

            output_dir = os.path.join(_project_root, self.game_name, "models")
            os.makedirs(output_dir, exist_ok=True)
            model_name = f"bc_model_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            output_model_path = os.path.join(output_dir, model_name)

            self.progress_dialog = QProgressDialog("Training model...", "Cancel", 0, 10, self)
            self.progress_dialog.setWindowModality(Qt.WindowModal)
            self.progress_dialog.setAutoClose(False)
            self.progress_dialog.canceled.connect(self.cancel_process)
            
            self.train_thread = TrainBCThread(preprocessed_file, output_model_path)
            self.train_thread.progress.connect(self.update_train_progress)
            self.train_thread.finished.connect(self.on_train_finished)
            self.train_thread.error.connect(self.on_train_error)
            self.train_thread.start()
            self.record_status_label.setText("Training...")
    
    # ... (나머지 함수들은 그대로 유지)
    def start_bot_recording(self): QMessageBox.information(self, "Not Implemented", "This feature is not yet implemented.", QMessageBox.Ok)
    def start_bot_solo_play(self): QMessageBox.information(self, "Not Implemented", "This feature is not yet implemented.", QMessageBox.Ok)
    def open_yaml_editor(self):
        yaml_path = os.path.join(_project_root, self.game_name, "config.yaml")
        try:
            if not os.path.exists(yaml_path):
                with open(yaml_path, 'w', encoding='utf-8') as f:
                    f.write("# Reward shaping rules for " + self.game_name + "\n") # ... (내용 생략)
            subprocess.Popen(['notepad.exe', yaml_path])
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to open YAML file: {e}", QMessageBox.Ok)
    def show_usage_guide(self):
        guide_dialog = UsageGuideDialog(self.game_name)
        guide_dialog.exec()