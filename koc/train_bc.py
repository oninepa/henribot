import os
import sys
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.utils import get_device
from torch.utils.data import DataLoader, TensorDataset
import torch as th
import argparse
from datetime import datetime

# 프로젝트 루트 경로 추가
_project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if _project_root not in sys.path:
    sys.path.append(_project_root)

# BC 학습을 위한 데이터 로더 및 학습 루프
def train_behavioral_cloning(preprocessed_data_path, output_model_path, epochs=10, batch_size=64):
    print(f"Loading preprocessed data from: {preprocessed_data_path}", flush=True)
    
    # 데이터 로드
    try:
        data = np.load(preprocessed_data_path)
        frames = data['frames']
        axes = data['axes']
        # buttons = data['buttons'] # 이번 예제에서는 axes(조이스틱 움직임)만 학습
    except Exception as e:
        print(f"Error loading data: {e}", flush=True)
        sys.exit(1)

    print(f"Data loaded successfully. Shapes:", flush=True)
    print(f"  Frames: {frames.shape}, Axes: {axes.shape}", flush=True)

    # 나중에 실제 Gym 환경을 만들 때 이 값들과 정확히 일치시켜야 합니다.
    from gymnasium import spaces
    observation_space = spaces.Box(low=0, high=1, shape=(1, 84, 84), dtype=np.float32)
    # 조이스틱 축(axes)은 연속적인 값이므로 Box 사용.
    action_space = spaces.Box(low=-1, high=1, shape=(axes.shape[1],), dtype=np.float32)
    
    # 모델 생성
    # action_space와 observation_space를 제공하여 올바른 네트워크 구조를 갖도록 함
    policy_kwargs = dict(
        features_extractor_class=PPO.policy_class.features_extractor_class,
        features_extractor_kwargs=PPO.policy_class.features_extractor_kwargs,
        net_arch=PPO.policy_class.net_arch,
        activation_fn=PPO.policy_class.activation_fn
    )
    model = PPO('CnnPolicy', "dummy_env", action_space=action_space, observation_space=observation_space, policy_kwargs=policy_kwargs, device=get_device())
    print("PPO CnnPolicy model created.", flush=True)

    # PyTorch 데이터셋 및 데이터로더 생성
    frames_tensor = th.tensor(frames).unsqueeze(1).float()
    actions_tensor = th.tensor(axes).float() # 조이스틱 축(axes)을 정답으로 사용

    dataset = TensorDataset(frames_tensor, actions_tensor)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    # 지도 학습 루프
    print("\nStarting Behavioral Cloning training...", flush=True)
    optimizer = model.policy.optimizer
    
    for epoch in range(epochs):
        epoch_loss = 0.0
        for obs_batch, act_batch in dataloader:
            obs_batch = obs_batch.to(model.device)
            act_batch = act_batch.to(model.device)
            
            features = model.policy.features_extractor(obs_batch)
            # PPO CnnPolicy의 actor network를 통해 액션 예측
            pred_actions_mean = model.policy.action_net(model.policy.mlp_extractor.forward_actor(features)[0])

            # 손실 계산 (Mean Squared Error)
            loss = th.nn.functional.mse_loss(pred_actions_mean, act_batch)
            
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            epoch_loss += loss.item()
        
        avg_epoch_loss = epoch_loss / len(dataloader)
        print(f"Epoch [{epoch+1}/{epochs}], Loss: {avg_epoch_loss:.6f}", flush=True)

    print("\nBehavioral Cloning training finished.", flush=True)
    
    # 학습된 모델 저장
    model.save(output_model_path)
    print(f"Model saved to: {output_model_path}", flush=True)
    sys.exit(0) # 성공 시 0 반환


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train a model using Behavioral Cloning.")
    parser.add_argument("--session_path", type=str, required=True, help="Absolute path to the recording session folder.")
    args = parser.parse_args()

    npz_file_path = os.path.join(args.session_path, "preprocessed_data_84x84.npz")
    if not os.path.exists(npz_file_path):
        print(f"Error: {npz_file_path} not found. Please run preprocess.py first.", flush=True)
        sys.exit(1)
        
    output_dir = os.path.join(_project_root, "koc", "models") # koc/models/
    os.makedirs(output_dir, exist_ok=True)
    model_name = f"bc_model_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
    output_model_path = os.path.join(output_dir, model_name)

    train_behavioral_cloning(npz_file_path, output_model_path)