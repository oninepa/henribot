import mss
import cv2
import numpy as np

class ScreenCapture:
    def __init__(self, x=100, y=100, width=1024, height=768):
        self.monitor = {"top": y, "left": x, "width": width, "height": height}
        self.sct = mss.mss()

    def grab_frame(self):
        # RGB 이미지로 캡처 (MSS는 BGRA로 캡처)
        sct_img = self.sct.grab(self.monitor)
        frame = np.array(sct_img)
        # BGRA -> BGR (알파 채널 제거)
        frame = frame[:, :, :3]
        return frame

    def preprocess(self, frame, size=(84, 84)):
        # 1. 그레이스케일 변환
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # 2. 리사이징
        resized_frame = cv2.resize(gray_frame, size, interpolation=cv2.INTER_AREA)
        # 3. 정규화 (0.0 ~ 1.0)
        normalized_frame = resized_frame.astype(np.float32) / 255.0
        return normalized_frame