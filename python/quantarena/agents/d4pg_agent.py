"""D4PG agent for continuous control trading."""

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from typing import Dict, Any, Tuple, List
from collections import deque
import random

from .base import BaseAgent


class Actor(nn.Module):
    """Deterministic actor network."""
    
    def __init__(self, obs_dim: int, hidden_dims: List[int]):
        super().__init__()
        
        layers = []
        prev_dim = obs_dim
        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.ReLU(),
            ])
            prev_dim = hidden_dim
        
        self.features = nn.Sequential(*layers)
        
        self.side_head = nn.Linear(prev_dim, 3)
        self.price_head = nn.Linear(prev_dim, 1)
        self.quantity_head = nn.Linear(prev_dim, 1)
    
    def forward(self, obs: torch.Tensor):
        features = self.features(obs)
        
        side_probs = torch.softmax(self.side_head(features), dim=-1)
        price_offset = torch.tanh(self.price_head(features))
        quantity = torch.sigmoid(self.quantity_head(features))
        
        return side_probs, price_offset, quantity


class DistributionalCritic(nn.Module):
    """Distributional critic for D4PG."""
    
    def __init__(
        self,
        obs_dim: int,
        action_dim: int,
        hidden_dims: List[int],
        num_atoms: int = 51,
        v_min: float = -100.0,
        v_max: float = 100.0,
    ):
        super().__init__()
        
        self.num_atoms = num_atoms
        self.v_min = v_min
        self.v_max = v_max
        self.delta_z = (v_max - v_min) / (num_atoms - 1)
        
        self.register_buffer("atoms", torch.linspace(v_min, v_max, num_atoms))
        
        layers = []
        prev_dim = obs_dim + action_dim
        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.ReLU(),
            ])
            prev_dim = hidden_dim
        
        layers.append(nn.Linear(prev_dim, num_atoms))
        
        self.network = nn.Sequential(*layers)
    
    def forward(self, obs: torch.Tensor, action: torch.Tensor):
        x = torch.cat([obs, action], dim=-1)
        logits = self.network(x)
        probs = torch.softmax(logits, dim=-1)
        return probs
    
    def get_expected_value(self, obs: torch.Tensor, action: torch.Tensor):
        probs = self.forward(obs, action)
        expected = (probs * self.atoms).sum(dim=-1)
        return expected


class D4PGAgent(BaseAgent):
    """Distributed Distributional DDPG agent."""
    
    def __init__(
        self,
        agent_id: int,
        obs_dim: int = 20,
        hidden_dims: List[int] = None,
        learning_rate: float = 0.0001,
        gamma: float = 0.99,
        tau: float = 0.005,
        buffer_size: int = 100000,
        batch_size: int = 256,
        num_atoms: int = 51,
        name: str = "",
        device: str = "auto",
    ):
        super().__init__(agent_id, name)
        
        if hidden_dims is None:
            hidden_dims = [256, 256]
        
        if device == "auto":
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)
        
        self.obs_dim = obs_dim
        self.action_dim = 5
        self.gamma = gamma
        self.tau = tau
        self.batch_size = batch_size
        
        self.actor = Actor(obs_dim, hidden_dims).to(self.device)
        self.actor_target = Actor(obs_dim, hidden_dims).to(self.device)
        self.actor_target.load_state_dict(self.actor.state_dict())
        
        self.critic = DistributionalCritic(obs_dim, self.action_dim, hidden_dims, num_atoms).to(self.device)
        self.critic_target = DistributionalCritic(obs_dim, self.action_dim, hidden_dims, num_atoms).to(self.device)
        self.critic_target.load_state_dict(self.critic.state_dict())
        
        self.actor_optimizer = optim.Adam(self.actor.parameters(), lr=learning_rate)
        self.critic_optimizer = optim.Adam(self.critic.parameters(), lr=learning_rate)
        
        self.replay_buffer = deque(maxlen=buffer_size)
        
        self.noise_scale = 0.1
    
    def _obs_to_tensor(self, observation: Dict[str, Any]) -> torch.Tensor:
        """Convert observation to tensor."""
        if isinstance(observation, dict):
            values = []
            for key in ["mid_price", "spread", "bid_volume", "ask_volume", "position", "cash"]:
                if key in observation:
                    val = observation[key]
                    if isinstance(val, (list, np.ndarray)):
                        values.extend(val)
                    else:
                        values.append(val)
            obs_array = np.array(values, dtype=np.float32)
        else:
            obs_array = np.array(observation, dtype=np.float32)
        
        if len(obs_array) < self.obs_dim:
            obs_array = np.pad(obs_array, (0, self.obs_dim - len(obs_array)))
        
        return torch.FloatTensor(obs_array[:self.obs_dim]).unsqueeze(0).to(self.device)
    
    def get_action(
        self,
        observation: Dict[str, Any],
        training: bool = True,
    ) -> Tuple[int, float, int]:
        """Get trading action."""
        obs_tensor = self._obs_to_tensor(observation)
        
        with torch.no_grad():
            side_probs, price_offset, quantity = self.actor(obs_tensor)
            
            if training:
                side = torch.multinomial(side_probs, 1).item()
                price_offset = price_offset.item() + np.random.normal(0, self.noise_scale)
                quantity = quantity.item() + np.random.normal(0, self.noise_scale * 0.1)
            else:
                side = side_probs.argmax(dim=-1).item()
                price_offset = price_offset.item()
                quantity = quantity.item()
        
        mid_price = observation.get("mid_price", 100.0)
        spread = observation.get("spread", 0.10)
        
        price = mid_price + price_offset * spread * 5
        qty = max(1, int(quantity * 100))
        
        return side, price, qty
    
    def update(
        self,
        observation: Dict[str, Any],
        action: Tuple[int, float, int],
        reward: float,
        next_observation: Dict[str, Any],
        done: bool,
    ):
        """Store transition and update."""
        obs = self._obs_to_tensor(observation).cpu().numpy().flatten()
        next_obs = self._obs_to_tensor(next_observation).cpu().numpy().flatten()
        
        action_array = np.zeros(self.action_dim)
        action_array[action[0]] = 1.0
        action_array[3] = action[1] / 100.0
        action_array[4] = action[2] / 100.0
        
        self.replay_buffer.append((obs, action_array, reward, next_obs, done))
        self.episode_reward += reward
        
        if len(self.replay_buffer) >= self.batch_size:
            self._train_step()
    
    def _train_step(self):
        """Single training step."""
        batch = random.sample(self.replay_buffer, self.batch_size)
        
        obs = torch.FloatTensor(np.array([t[0] for t in batch])).to(self.device)
        actions = torch.FloatTensor(np.array([t[1] for t in batch])).to(self.device)
        rewards = torch.FloatTensor([t[2] for t in batch]).to(self.device)
        next_obs = torch.FloatTensor(np.array([t[3] for t in batch])).to(self.device)
        dones = torch.FloatTensor([t[4] for t in batch]).to(self.device)
        
        with torch.no_grad():
            next_side_probs, next_price, next_qty = self.actor_target(next_obs)
            next_actions = torch.cat([next_side_probs, next_price, next_qty], dim=-1)
            next_q = self.critic_target.get_expected_value(next_obs, next_actions)
            target_q = rewards + self.gamma * next_q * (1 - dones)
        
        current_q = self.critic.get_expected_value(obs, actions)
        critic_loss = nn.MSELoss()(current_q, target_q)
        
        self.critic_optimizer.zero_grad()
        critic_loss.backward()
        self.critic_optimizer.step()
        
        side_probs, price, qty = self.actor(obs)
        actor_actions = torch.cat([side_probs, price, qty], dim=-1)
        actor_loss = -self.critic.get_expected_value(obs, actor_actions).mean()
        
        self.actor_optimizer.zero_grad()
        actor_loss.backward()
        self.actor_optimizer.step()
        
        for target_param, param in zip(self.actor_target.parameters(), self.actor.parameters()):
            target_param.data.copy_(self.tau * param.data + (1 - self.tau) * target_param.data)
        
        for target_param, param in zip(self.critic_target.parameters(), self.critic.parameters()):
            target_param.data.copy_(self.tau * param.data + (1 - self.tau) * target_param.data)
    
    def save(self, path: str):
        torch.save({
            "actor": self.actor.state_dict(),
            "actor_target": self.actor_target.state_dict(),
            "critic": self.critic.state_dict(),
            "critic_target": self.critic_target.state_dict(),
        }, path)
    
    def load(self, path: str):
        checkpoint = torch.load(path, map_location=self.device)
        self.actor.load_state_dict(checkpoint["actor"])
        self.actor_target.load_state_dict(checkpoint["actor_target"])
        self.critic.load_state_dict(checkpoint["critic"])
        self.critic_target.load_state_dict(checkpoint["critic_target"])
