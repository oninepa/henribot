import os
import time
import json
import numpy as np
import cv2
from datetime import datetime
import argparse
import sys
import pygame
import ctypes
import traceback

# Windows 콘솔 제어를 위한 함수
def free_console():
    ctypes.windll.kernel32.FreeConsole()

# 오류 발생 시 로그 파일로 저장하는 핸들러 (FreeConsole 호출 포함)
def custom_exception_hook(exc_type, exc_value, exc_traceback):
    log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file_path = os.path.join(log_dir, f"record_error_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
    
    with open(log_file_path, "w", encoding="utf-8") as f:
        f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Error Type: {exc_type.__name__}\n")
        f.write(f"Error Value: {exc_value}\n")
        f.write("Traceback:\n")
        traceback.print_exception(exc_type, exc_value, exc_traceback, file=f)
    
    print(f"\nFATAL ERROR: An unhandled exception occurred during recording.", flush=True)
    print(f"Error details saved to: {log_file_path}", flush=True)
    print("Please check this log file for more information. Script will now attempt to close console and exit.", flush=True)
    
    free_console() # 오류 발생 시에도 콘솔 닫기 시도
    sys.__excepthook__(exc_type, exc_value, exc_traceback) # 기본 예외 핸들러 호출

sys.excepthook = custom_exception_hook

# utils 모듈 임포트
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.capture import ScreenCapture
from utils.joystick import JoystickInput

def record_human_play(game_name, duration_minutes):
    final_return_code = 1 # 기본 실패 코드 (비정상 종료)

    print("\n--- Starting record_human_play function ---", flush=True)

    try:
        # 1. 저장 경로 설정
        base_record_path = os.path.join(game_name, "recording", datetime.now().strftime("%Y%m%d_%H%M%S"))
        screens_path = os.path.join(base_record_path, "screens")
        actions_file = os.path.join(base_record_path, "actions.json")
        
        os.makedirs(screens_path, exist_ok=True)
        print(f"DEBUG: Recording session will be saved to: {base_record_path}", flush=True)

        # 2. JoystickInput 초기화
        print("DEBUG: Initializing Pygame and JoystickInput...", flush=True)
        # pygame.init()은 main 블록에서 이미 처리.
        joystick_input = JoystickInput(joystick_id=0)

        if joystick_input.joystick is None:
            print("ERROR: No joystick detected or initialized. Please connect and ensure drivers are installed.", flush=True)
            print("       Recording cannot proceed. Terminating script.", flush=True)
            final_return_code = 1 
            # Pygame이 초기화되어 있다면 종료 시도
            if pygame.get_init():
                joystick_input.quit()
            sys.exit(final_return_code) # 조이스틱 문제로 즉시 종료

        print(f"DEBUG: Joystick '{joystick_input.joystick.get_name()}' initialized successfully.", flush=True)

        # 3. ScreenCapture 초기화 및 테스트
        print("DEBUG: Initializing ScreenCapture (target: X=100, Y=100, W=1024, H=768)...", flush=True)
        screen_cap = ScreenCapture(x=100, y=100, width=1024, height=768)
        
        print("DEBUG: Testing initial screen capture...", flush=True)
        time.sleep(0.5) # 게임 창이 충분히 준비될 시간을 줍니다.
        test_frame = screen_cap.grab_frame()
        if test_frame is None or test_frame.size == 0 or test_frame.shape[0] == 0 or test_frame.shape[1] == 0:
            print("ERROR: Initial screen capture failed. Captured frame is empty or invalid.", flush=True)
            print("       Please ensure the game window is running at (100,100) with 1024x768 resolution.", flush=True)
            print("       Also check if the game is active (not minimized/background). Terminating script.", flush=True)
            final_return_code = 1
            if pygame.get_init():
                joystick_input.quit()
            sys.exit(final_return_code) # 화면 캡처 문제로 즉시 종료
        else:
            print(f"DEBUG: Initial screen capture successful. Frame shape: {test_frame.shape}", flush=True)
            try:
                cv2.imwrite(os.path.join(base_record_path, "initial_capture_test.png"), test_frame)
                print(f"DEBUG: Saved initial_capture_test.png to {base_record_path} for verification.", flush=True)
            except Exception as e:
                print(f"WARNING: Could not save initial_capture_test.png: {e}", flush=True)

        frames_data = []
        actions_data = []
        start_time = time.time()
        frame_idx = 0

        print(f"\n--- Recording for {game_name} started. Duration: {duration_minutes} minutes ---", flush=True)
        print("Press 'q' (keyboard) to stop recording manually (ensure recording console has focus).", flush=True)
        print("Recording loop is now active...", flush=True)

        while True:
            current_time_loop = time.time()
            elapsed_time = current_time_loop - start_time

            if elapsed_time > duration_minutes * 60:
                print(f"DEBUG: Recording duration ({duration_minutes} minutes) reached. Stopping automatically.", flush=True)
                final_return_code = 0 # 자동 종료는 정상 종료
                break
            
            # Pygame 이벤트 처리 (키보드, 조이스틱 등)
            pygame.event.pump() 
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN: # 키 다운 이벤트만 처리
                    if event.key == pygame.K_q: # 'q' 키가 눌렸는지 확인
                        print("DEBUG: 'q' key pressed (Pygame event). Stopping recording manually.", flush=True)
                        final_return_code = 0 # 'q' 키 종료는 정상 종료
                        break 
            if final_return_code == 0: # q를 눌러 종료된 경우 while 루프도 종료
                break
            
            raw_frame = screen_cap.grab_frame()
            if raw_frame is None or raw_frame.size == 0:
                print("WARNING: Screen capture returned empty frame, skipping this frame. (Game may be minimized/lost focus)", flush=True)
                continue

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
            
            target_frame_duration = 1.0 / 18.0
            elapsed_this_loop = time.time() - current_time_loop
            sleep_time = target_frame_duration - elapsed_this_loop
            if sleep_time > 0:
                time.sleep(sleep_time)

    except SystemExit as se: # sys.exit()에 의한 종료를 여기서 catch
        final_return_code = se.code
        print(f"DEBUG: Script exiting via SystemExit with code {final_return_code}", flush=True)
    except KeyboardInterrupt: 
        print("DEBUG: Recording interrupted by user (Ctrl+C) in console.", flush=True)
        final_return_code = 1 
    except Exception as e:
        print(f"ERROR: An unexpected error occurred during recording: {e}", flush=True)
        final_return_code = 1 
    finally:
        print("\nDEBUG: Performing final cleanup and saving data...", flush=True)
        if frames_data:
            try:
                with open(actions_file, 'w') as f:
                    json.dump(actions_data, f, indent=4)
                print(f"DEBUG: Action data saved to: {actions_file}", flush=True)
            except Exception as e:
                print(f"ERROR: Failed to save actions_data: {e}", flush=True)
                final_return_code = 1
        else:
            print("WARNING: No frames recorded. Skipping data save.", flush=True)
            if final_return_code == 0:
                 print("WARNING: Script completed successfully (return code 0) but recorded no frames. "
                       "This usually means the recording loop was exited before any frames could be captured.", flush=True)

        print(f"--- Recording for {game_name} finished. ---", flush=True)
        print(f"Total frames recorded: {len(frames_data) if frames_data else 0}", flush=True)
        
        if pygame.get_init():
            joystick_input.quit()
            print("DEBUG: Pygame quit successfully.", flush=True)
        
        free_console() # 콘솔 창 닫기
        sys.exit(final_return_code) # 최종 종료 코드 반환

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Record human gameplay.")
    parser.add_argument("--game_name", type=str, required=True, help="Name of the game (e.g., journey, koc, sky)")
    parser.add_argument("--duration", type=float, default=0.5, help="Duration of recording in minutes")
    args = parser.parse_args()
    
    # 스크립트 시작 시 Pygame 초기화 (custom_exception_hook이 설정된 후)
    if not pygame.get_init():
        print("DEBUG: Initializing Pygame at script start (for event handling).", flush=True)
        pygame.init()
        try:
            pygame.display.set_mode((1, 1), pygame.HIDDEN | pygame.NOFRAME) 
            print("DEBUG: Pygame hidden display (NOFRAME) set.", flush=True)
        except Exception as e:
            print(f"WARNING: Could not set Pygame hidden display: {e}. May not be an issue.", flush=True)
    
    record_human_play(game_name=args.game_name, duration_minutes=args.duration)