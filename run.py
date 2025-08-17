import sys
import os
from PySide6.QtWidgets import QApplication, QMainWindow, QHBoxLayout, QPushButton, QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent, QFont

# ui 폴더의 game_submenu.py를 임포트합니다.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'ui')))
from game_submenu import GameSubMenu # GameSubMenu만 임포트

# DraggableWindow 클래스는 run.py에 직접 정의합니다.
class DraggableWindow(QMainWindow):
    def __init__(self, title="AutoBot -Henri-JJ"):
        super().__init__()
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.oldPos = None
        self.is_dragging_top_bar = False

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # 상단 바 (제목, 항상 위 버튼, 닫기 버튼)
        self.top_bar_widget = QWidget()
        self.top_bar_layout = QHBoxLayout(self.top_bar_widget)
        self.top_bar_layout.setContentsMargins(10, 5, 5, 5) 
        self.top_bar_layout.setSpacing(5)
        
        self.title_label = QLabel(title)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.title_label.setStyleSheet("color: white;")

        self.always_on_top_button = QPushButton("Always ON")
        self.always_on_top_button.setFixedSize(70, 25)
        self.always_on_top_button.setFont(QFont("Arial", 6))
        self.always_on_top_button.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 5px;")
        self.always_on_top_button.clicked.connect(self.toggle_always_on_top)
        self.is_always_on_top = True

        self.close_button = QPushButton("X")
        self.close_button.setFixedSize(25, 25)
        self.close_button.setFont(QFont("Arial", 12, QFont.Bold))
        self.close_button.setStyleSheet("background-color: #f44336; color: white; border-radius: 5px; padding: 0px; line-height: 25px;") 
        self.close_button.clicked.connect(self.close)

        self.top_bar_layout.addWidget(self.title_label)
        self.top_bar_layout.addStretch()
        self.top_bar_layout.addWidget(self.always_on_top_button)
        self.top_bar_layout.addWidget(self.close_button)

        self.top_bar_widget.setStyleSheet("background-color: #262626; border-top-left-radius: 10px; border-top-right-radius: 10px;")
        self.top_bar_widget.setFixedHeight(35)

        self.top_bar_widget.mousePressEvent = self._mousePressEvent_draggable
        self.top_bar_widget.mouseMoveEvent = self._mouseMoveEvent_draggable
        self.top_bar_widget.mouseReleaseEvent = self._mouseReleaseEvent_draggable

        self.main_layout.addWidget(self.top_bar_widget)

        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(10, 10, 10, 10)
        self.content_layout.setSpacing(10)
        self.main_layout.addWidget(self.content_widget)
        self.main_layout.addStretch() 

        self.setStyleSheet("""
            QMainWindow {
                background-color: #333333;
                border-radius: 10px;
            }
            QLabel {
                color: #DDDDDD;
            }
        """)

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
    
    def toggle_always_on_top(self):
        if self.is_always_on_top:
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
            self.always_on_top_button.setText("Always OFF")
            self.always_on_top_button.setStyleSheet("background-color: #F44336; color: white; border-radius: 5px; font-size: 6pt;")
        else:
            self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
            self.always_on_top_button.setText("Always ON")
            self.always_on_top_button.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 5px; font-size: 6pt;")
        self.show()
        self.is_always_on_top = not self.is_always_on_top

class AutoBotApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.main_window = DraggableWindow("AutoBot -Henri-JJ")
        self.main_window.resize(350, 200)

        game_buttons_layout = QHBoxLayout()
        self.main_window.content_layout.addLayout(game_buttons_layout)

        button_style = """
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: 1px solid #1976D2;
                border-radius: 5px;
                padding: 10px 15px;
                font-size: 11pt;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """

        self.sky_btn = QPushButton("SKY")
        self.sky_btn.clicked.connect(lambda: self.open_game_menu("sky"))
        self.sky_btn.setStyleSheet(button_style)
        game_buttons_layout.addWidget(self.sky_btn)

        self.journey_btn = QPushButton("Journey")
        self.journey_btn.clicked.connect(lambda: self.open_game_menu("journey"))
        self.journey_btn.setStyleSheet(button_style)
        game_buttons_layout.addWidget(self.journey_btn)

        self.koc_btn = QPushButton("KoC")
        self.koc_btn.clicked.connect(lambda: self.open_game_menu("koc"))
        self.koc_btn.setStyleSheet(button_style)
        game_buttons_layout.addWidget(self.koc_btn)

        self.game_menus = {}

    def open_game_menu(self, game_name):
        if game_name not in self.game_menus or not self.game_menus[game_name].isVisible():
            menu = GameSubMenu(game_name)
            main_window_center = self.main_window.geometry().center()
            menu.move(main_window_center.x() - menu.width() // 2, main_window_center.y() - menu.height() // 2)
            
            menu.show()
            self.game_menus[game_name] = menu
        else:
            self.game_menus[game_name].activateWindow()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_app = AutoBotApp()
    main_app.main_window.show()
    sys.exit(app.exec())