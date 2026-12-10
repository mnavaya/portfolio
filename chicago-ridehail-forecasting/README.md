# Chicago Ride-Hail Demand Forecasting with RNN, LSTM, and GRU

## What it does
Forecasts **the next 24 hours of ride-hail (Uber / Lyft) trips in Chicago**, using City of Chicago open data: about **253 million trips** from January 2024 to September 2026, plus hourly weather and public holidays. It trains **SimpleRNN, LSTM, and GRU** models on the same data and settings. Each model reads the past 48 hours plus the next 24 hours of calendar, holiday, and weather information. The models are compared with naive rules such as "same hours last week." A business check looks at whether the forecast would switch on driver incentives at the right hours, and it ends with a business pitch and a Gradio demo app.

## Key result
Test period: **Jan 1 - Sep 30, 2026** (never used for training or choosing the model).
- **GRU (best model):** **96.1%** accuracy on the 24-hour total (average miss 9,636 trips per day).
- **LSTM:** 95.8% · **SimpleRNN:** 94.6%.
- **Best naive rule** (same hours last week): 94.5% (average miss 13,652 trips per day).
- The GRU has about **29% less error** than the best naive rule.

*Assumption:* the recorded weather for the forecast hours is used as a stand-in for a weather forecast, so real-world accuracy would be somewhat lower. The data are Chicago trips, not St. Louis.

## Files
| File | Description |
|---|---|
| [`chicago-ridehail-forecasting.ipynb`](chicago-ridehail-forecasting.ipynb) | The full notebook, with saved outputs (the data downloads automatically) |
| `figs/` | Data overview, loss curves, test accuracy, forecasts vs actual, error by forecast distance |
