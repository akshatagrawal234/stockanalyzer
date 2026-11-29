# rl_trader.py
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.optimizers import Adam
from collections import deque
import random
import time as timer # To time the episodes

# --- 1. The Environment: A Simulation of the Stock Market ---
class StockTradingEnv:
    def __init__(self, df):
        self.df = df
        self.n_features = df.shape[1]
        self.current_step = 0
        self.initial_balance = 100000
        self.balance = self.initial_balance
        self.shares_held = 0
        self.net_worth = self.initial_balance
        self.max_net_worth = self.initial_balance

    def reset(self):
        self.current_step = 0
        self.balance = self.initial_balance
        self.shares_held = 0
        self.net_worth = self.initial_balance
        self.max_net_worth = self.initial_balance
        return self._next_observation()

    def _next_observation(self):
        return self.df.iloc[self.current_step].values

    def step(self, action):
        current_price = self.df['Close'].iloc[self.current_step]
        
        if action == 1: # Buy
            shares_to_buy = self.balance // current_price
            if shares_to_buy > 0:
                self.balance -= shares_to_buy * current_price
                self.shares_held += shares_to_buy
        elif action == 2: # Sell
            if self.shares_held > 0:
                self.balance += self.shares_held * current_price
                self.shares_held = 0

        self.net_worth = self.balance + self.shares_held * current_price
        reward = self.net_worth - self.max_net_worth
        self.max_net_worth = max(self.net_worth, self.max_net_worth)
        
        self.current_step += 1
        done = self.current_step >= len(self.df) - 1
        next_state = self._next_observation()
        
        return next_state, reward, done

# --- 2. The Agent: The AI Brain (Deep Q-Network) ---
class DQNAgent:
    def __init__(self, state_size, action_size):
        self.state_size = state_size
        self.action_size = action_size
        self.memory = deque(maxlen=2000)
        self.gamma = 0.95
        self.epsilon = 1.0
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995
        self.model = self._build_model()

    def _build_model(self):
        model = Sequential([
            Dense(64, input_dim=self.state_size, activation='relu'),
            Dense(32, activation='relu'),
            Dense(self.action_size, activation='linear')
        ])
        model.compile(loss='mse', optimizer=Adam(learning_rate=0.001))
        return model

    def remember(self, state, action, reward, next_state, done):
        self.memory.append((state, action, reward, next_state, done))

    def act(self, state):
        if np.random.rand() <= self.epsilon:
            return random.randrange(self.action_size)
        act_values = self.model.predict(state, verbose=0)
        return np.argmax(act_values[0])

    # --- MODIFIED: High-performance batch replay method ---
    def replay(self, batch_size):
        """Trains the model on a batch of past experiences for performance."""
        if len(self.memory) < batch_size:
            return

        minibatch = random.sample(self.memory, batch_size)
        
        # Get current states from minibatch, then query NN model for Q values
        current_states = np.array([transition[0] for transition in minibatch]).reshape(-1, self.state_size)
        current_qs_list = self.model.predict(current_states, verbose=0)

        # Get future states from minibatch, then query NN model for Q values
        new_current_states = np.array([transition[3] for transition in minibatch]).reshape(-1, self.state_size)
        future_qs_list = self.model.predict(new_current_states, verbose=0)

        X = []
        y = []

        # Loop through minibatch and build training data
        for index, (state, action, reward, next_state, done) in enumerate(minibatch):
            if not done:
                max_future_q = np.max(future_qs_list[index])
                new_q = reward + self.gamma * max_future_q
            else:
                new_q = reward
            
            current_qs = current_qs_list[index]
            current_qs[action] = new_q
            
            X.append(state)
            y.append(current_qs)
        
        # Fit on all samples as one batch
        self.model.fit(np.array(X).reshape(-1, self.state_size), np.array(y), batch_size=batch_size, verbose=0, shuffle=False)

        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

# --- 3. The Training Loop ---
if __name__ == "__main__":
    print("--- Starting Reinforcement Learning Trader (Optimized) ---")
    
    try:
        df = pd.read_csv('processed_data_final.csv')
    except FileNotFoundError:
        print("Error: processed_data_final.csv not found.")
        exit()

    features = ['Close', 'SMA_50', 'RSI', 'avg_sentiment', 'MACD', 'Upper_Band', 'Lower_Band', 'ATR', 'ROC_5', 'ROC_10', 'ROC_20']
    data_df = df[features]
    
    env = StockTradingEnv(data_df)
    state_size = env.n_features
    action_size = 3
    agent = DQNAgent(state_size, action_size)
    
    episodes = 10
    batch_size = 32

    for e in range(episodes):
        start_time = timer.time()
        state = env.reset()
        state = np.reshape(state, [1, state_size])
        
        for time_step in range(len(data_df)):
            action = agent.act(state)
            next_state, reward, done = env.step(action)
            next_state = np.reshape(next_state, [1, state_size])
            agent.remember(state, action, reward, next_state, done)
            state = next_state
            
            if time_step % 100 == 0:
                print(f"Episode {e+1}/{episodes} | Step {time_step}/{len(data_df)}")

            if done:
                break
        
        # Train the agent after each episode
        agent.replay(batch_size * 4) # Train on a larger batch after the episode

        episode_time = timer.time() - start_time
        final_net_worth = env.net_worth
        profit_percent = ((final_net_worth - env.initial_balance) / env.initial_balance) * 100
        print(f"Episode {e+1}/{episodes} | Final Net Worth: {final_net_worth:,.2f} INR | Profit: {profit_percent:.2f}% | Time: {episode_time:.2f}s")

    print("\n--- Reinforcement Learning Training Finished ---")
    
    # --- ADDED: Final Evaluation Run ---
    print("\n--- Evaluating Final Learned Policy ---")
    state = env.reset()
    agent.epsilon = 0 # Turn off exploration
    for _ in range(len(data_df)):
        state = np.reshape(state, [1, state_size])
        action = agent.act(state)
        next_state, _, done = env.step(action)
        state = next_state
        if done:
            break
            
    final_net_worth = env.net_worth
    profit_percent = ((final_net_worth - env.initial_balance) / env.initial_balance) * 100
    print(f"Final Evaluation Net Worth: {final_net_worth:,.2f} INR | Profit: {profit_percent:.2f}%")
