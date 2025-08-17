import os
import json
import cv2
import numpy as np
import argparse
import sys
import ctypes
import traceback
from datetime import datetime # datetime 추가

# Windows 콘솔 제어를 위한 함수
def free_console():
    ctypes.windll.kernel32.FreeConsole()

# 오류 발생 시 로그 파일로 저장하는 핸들러
def custom_exception_hook_preprocess(exc_type, exc_value, exc_traceback):
    log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file_path = os.path.join(log_dir, f"preprocess_error_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
    
    with open(log_file_path, "w", encoding="utf-8") as f:
        f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Error Type: {exc_type.__name__}\n")
        f.write(f"Error Value: {exc_value}\n")
        f.write("Traceback:\n")
        traceback.print_exception(exc_type, exc_value, exc_traceback, file=f)
    
    print(f"\nFATAL ERROR: An unhandled exception occurred during preprocessing.", flush=True)
    print(f"Error details saved to: {log_file_path}", flush=True)
    print("Please check this log file for more information. Script will now attempt to close console and exit.", flush=True)
    
    free_console() # 오류 발생 시에도 콘솔 닫기 시도
    sys.__excepthook__(exc_type, exc_value, exc_traceback) # 기본 예외 핸들러 호출

sys.excepthook = custom_exception_hook_preprocess

# utils 모듈 임포트
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.capture import ScreenCapture

def preprocess_recorded_data(game_name, record_session_path, output_size=(84, 84)):
    return_code = 1 # 기본 실패 코드

    print("\n--- Starting preprocess_recorded_data function ---", flush=True)

    try:
        screens_dir = os.path.join(record_session_path, "screens")
        actions_file = os.path.join(record_session_path, "actions.json")

        if not os.path.exists(screens_dir) or not os.path.exists(actions_file):
            print(f"Error: Recording session data not found at {record_session_path}", flush=True)
            return_code = 1
            raise FileNotFoundError("Recording session data not found.")

        with open(actions_file, 'r') as f:
            actions_data = json.load(f)

        preprocessed_frames = []
        preprocessed_actions = []

        screen_processor = ScreenCapture() 

        print(f"Starting preprocessing for session: {record_session_path}", flush=True)
        print(f"Total frames to process: {len(actions_data)}", flush=True)
        
        for i, action_entry in enumerate(actions_data):
            frame_idx = action_entry["frame_idx"]
            frame_filename = os.path.join(screens_dir, f"{frame_idx:05d}.png")

            if not os.path.exists(frame_filename):
                print(f"Warning: Frame {frame_filename} not found, skipping.", flush=True)
                continue

            raw_frame = cv2.imread(frame_filename)
            if raw_frame is None:
                print(f"Warning: Could not read image {frame_filename}, skipping.", flush=True)
                continue

            processed_frame = screen_processor.preprocess(raw_frame, size=output_size)
            preprocessed_frames.append(processed_frame)

            axes_list = action_entry["joystick"]["axes"]
            buttons_list = action_entry["joystick"]["buttons"]
            preprocessed_actions.append({"axes": axes_list, "buttons": buttons_list})

            if (i + 1) % 100 == 0 or (i + 1) == len(actions_data): # 100프레임마다 또는 마지막 프레임에 출력
                print(f"Processed {i + 1}/{len(actions_data)} frames...", flush=True)

        frames_array = np.array(preprocessed_frames, dtype=np.float32)
        
        axes_array = np.array([a['axes'] for a in preprocessed_actions], dtype=np.float32)
        buttons_array = np.array([a['buttons'] for a in preprocessed_actions], dtype=np.int32)

        output_filename = os.path.join(record_session_path, f"preprocessed_data_{output_size[0]}x{output_size[1]}.npz")
        np.savez_compressed(output_filename, frames=frames_array, axes=axes_array, buttons=buttons_array)

        print(f"Preprocessing complete. Data saved to: {output_filename}", flush=True)
        print(f"  Total frames: {len(frames_array)}", flush=True)
        print(f"  Frames shape: {frames_array.shape}", flush=True)
        print(f"  Axes shape: {axes_array.shape}", flush=True)
        print(f"  Buttons shape: {buttons_array.shape}", flush=True)
        return_code = 0 # 정상 종료

    except SystemExit as se: # sys.exit()에 의한 종료를 여기서 catch
        return_code = se.code
        print(f"DEBUG: Script exiting via SystemExit with code {return_code}", flush=True)
    except Exception as e:
        print(f"ERROR: An unexpected error occurred during preprocessing: {e}", flush=True)
        return_code = 1 # 오류 종료
    finally:
        print(f"DEBUG: Script exiting with code {return_code}...", flush=True)
        pass # 이 finally 블록은 예외 발생 시 custom_exception_hook이 실행된 후 호출되므로,
             # sys.exit()는 최종적으로 이 함수를 호출한 곳에서 처리되어야 함.
    
    free_console() # 콘솔 창 닫기
    sys.exit(return_code) # 최종 종료 코드 반환

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Preprocess recorded gameplay data.")
    parser.add_argument("--game_name", type=str, required=True, help="Name of the game (e.g., journey, koc, sky)")
    parser.add_argument("--session_path", type=str, required=True, help="Absolute path to the recording session folder.")
    args = parser.parse_args()

    preprocess_recorded_data(game_name=args.game_name, record_session_path=args.session_path)