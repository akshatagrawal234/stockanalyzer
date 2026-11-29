# train.py
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import GRU, LSTM, Dense, Dropout, Bidirectional
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
import matplotlib.pyplot as plt

# --- Constants ---
STOCK_SYMBOL = "MARUTI.NS"
INPUT_FILENAME = 'processed_data_final.csv'
PLOT_FILENAME = 'model_performance_this_month.png'
PREDICTION_DAYS = 60

def build_gru_model(input_shape):
    model = Sequential([
        Bidirectional(GRU(128, return_sequences=True), input_shape=input_shape),
        Dropout(0.4),
        Bidirectional(GRU(64, return_sequences=False)),
        Dropout(0.4),
        Dense(32, activation='relu'),
        Dense(1)
    ])
    optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)
    model.compile(optimizer=optimizer, loss='mean_absolute_error')
    return model

def build_lstm_model(input_shape):
    model = Sequential([
        Bidirectional(LSTM(128, return_sequences=True), input_shape=input_shape),
        Dropout(0.4),
        Bidirectional(LSTM(64, return_sequences=False)),
        Dropout(0.4),
        Dense(32, activation='relu'),
        Dense(1)
    ])
    optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)
    model.compile(optimizer=optimizer, loss='mean_absolute_error')
    return model

def build_simple_model(input_shape):
    model = Sequential([
        GRU(64, return_sequences=False, input_shape=input_shape),
        Dropout(0.3),
        Dense(32, activation='relu'),
        Dense(1)
    ])
    optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)
    model.compile(optimizer=optimizer, loss='mean_absolute_error')
    return model

def train_and_evaluate_ensemble():
    print("--- Starting Ensemble Model Training for Maximum Precision ---")

    # 1. Load Data
    try:
        df = pd.read_csv(INPUT_FILENAME, parse_dates=['Date'])
        df.set_index('Date', inplace=True)
    except FileNotFoundError:
        print(f"Error: {INPUT_FILENAME} not found.")
        return

    # 2. Split Data
    test_start_date = '2025-08-01'
    train_df = df[df.index < test_start_date]
    test_df = df[df.index >= test_start_date]
    
    if test_df.empty:
        print("Error: No data for the current month.")
        return
        
    print(f"Training on {len(train_df)} days, testing on {len(test_df)} days.")

    # 3. Prepare Data
    features = ['Close', 'SMA_50', 'RSI', 'avg_sentiment', 'MACD', 'Upper_Band', 'Lower_Band', 'ATR', 'ROC_5', 'ROC_10', 'ROC_20']
    
    scaler = StandardScaler()
    scaler.fit(train_df[features])
    scaled_full_data = scaler.transform(df[features])
    
    training_data_len = len(train_df)
    
    x_train, y_train = [], []
    for i in range(PREDICTION_DAYS, training_data_len):
        x_train.append(scaled_full_data[i-PREDICTION_DAYS:i, :])
        y_train.append(scaled_full_data[i, 0])
    x_train, y_train = np.array(x_train), np.array(y_train)

    # 4. Build and Train the Ensemble of Models
    input_shape = (x_train.shape[1], x_train.shape[2])
    models = {
        "GRU_Model": build_gru_model(input_shape),
        "LSTM_Model": build_lstm_model(input_shape),
        "Simple_Model": build_simple_model(input_shape)
    }
    
    callbacks = [
        EarlyStopping(monitor='val_loss', patience=15, restore_best_weights=True),
        ReduceLROnPlateau(monitor='val_loss', factor=0.1, patience=5)
    ]
    
    for name, model in models.items():
        print(f"\n--- Training {name} ---")
        model.fit(x_train, y_train, batch_size=32, epochs=200, validation_split=0.1, callbacks=callbacks, verbose=1)

    # 5. Create Test Set
    test_start_index = len(df) - len(test_df) - PREDICTION_DAYS
    x_test = []
    for i in range(test_start_index, len(scaled_full_data) - PREDICTION_DAYS):
         x_test.append(scaled_full_data[i:i+PREDICTION_DAYS, :])
    x_test = np.array(x_test)
    y_test = df['Close'][len(df) - len(test_df):].values

    # 6. Make Predictions with the Ensemble
    print("\nMaking predictions with the ensemble...")
    all_predictions_scaled = []
    for name, model in models.items():
        all_predictions_scaled.append(model.predict(x_test))
    
    # Average the predictions
    avg_predictions_scaled = np.mean(all_predictions_scaled, axis=0)
    
    num_test_samples = len(y_test)
    avg_predictions_scaled = avg_predictions_scaled[:num_test_samples]

    dummy = np.zeros((len(avg_predictions_scaled), len(features)))
    dummy[:, 0] = avg_predictions_scaled.flatten()
    predictions = scaler.inverse_transform(dummy)[:, 0]

    # 7. Evaluate and Visualize
    mape = np.mean(np.abs((y_test - predictions) / y_test)) * 100
    print(f"\nEnsemble Model Evaluation - Mean Absolute Percentage Error (MAPE): {mape:.2f}%")

    plt.figure(figsize=(16, 8))
    plt.title(f'{STOCK_SYMBOL} Performance This Month (Ensemble Model) | MAPE: {mape:.2f}%')
    plt.xlabel('Date', fontsize=14)
    plt.ylabel('Close Price INR', fontsize=14)
    
    plt.plot(test_df.index, y_test, color='blue', label='Actual Price')
    plt.plot(test_df.index, predictions, color='red', label='Predicted Price')
    
    plt.legend()
    plt.grid(True)
    plt.savefig(PLOT_FILENAME)
    print(f"Evaluation complete. Plot saved as {PLOT_FILENAME}")

if __name__ == "__main__":
    train_and_evaluate_ensemble()
