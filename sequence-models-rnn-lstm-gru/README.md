# Bike-Share Demand Forecasting with RNN, LSTM, and GRU

## What it does
Forecasts **tomorrow's total bike-share demand** in Washington, D.C. using the UCI Bike Sharing dataset. It trains **SimpleRNN, LSTM, and GRU** models on the same data and settings. The models see the past 48 hours plus the next 24 hours of calendar and weather information, and they are compared with naive rules such as "same hours yesterday." It ends with a business pitch and a Gradio demo app.

## Key result
- **GRU (best model):** **88.6%** accuracy on the next-24-hour total (MAE 591 bikes).
- **Best naive rule** (same hours yesterday): 82.2% (MAE 919 bikes).
- That is about **36% less error** than the best naive rule.

*Assumption:* the recorded weather for the forecast hours is used as a stand-in for a weather forecast, so real-world accuracy would be somewhat lower.

## Files
| File | Description |
|---|---|
| [`sequence-models-rnn-lstm-gru.ipynb`](sequence-models-rnn-lstm-gru.ipynb) | The full notebook, with saved outputs (the data downloads automatically) |
| `figs/` | Data overview, loss curves, test accuracy, forecasts vs actual, error by forecast distance |
