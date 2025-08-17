import sys
import platform
import cv2
import mss
import pygame
import torch
import gymnasium
import stable_baselines3
import pyautogui

print(f"Python Version: {sys.version}")
print(f"Platform: {platform.system()} {platform.machine()}")
print(f"OpenCV Version: {cv2.__version__}")
print(f"MSS Version: {mss.__version__}")
print(f"Pygame Version: {pygame.version.ver}")
print(f"PyTorch Version: {torch.__version__}")
print(f"Gymnasium Version: {gymnasium.__version__}")
print(f"Stable-Baselines3 Version: {stable_baselines3.__version__}")
print(f"PyAutoGUI Version: {pyautogui.__version__}")

try:
    sct = mss.mss()
    monitor = sct.monitors[1] # 주 모니터
    sct_img = sct.grab(monitor)
    print("MSS screen grab test: OK")
except Exception as e:
    print(f"MSS screen grab test: FAILED - {e}")

try:
    pygame.init()
    joystick_count = pygame.joystick.get_count()
    print(f"Pygame joystick count: {joystick_count}")
    if joystick_count > 0:
        joystick = pygame.joystick.Joystick(0)
        joystick.init()
        print(f"Joystick 0 Name: {joystick.get_name()}")
        print(f"Joystick 0 Buttons: {joystick.get_numbuttons()}")
        print(f"Joystick 0 Axes: {joystick.get_numaxes()}")
    pygame.quit()
    print("Pygame init/quit test: OK")
except Exception as e:
    print(f"Pygame init/quit test: FAILED - {e}")

print("\nAll checks completed.")