# Pneumonia Detection: ResNet-18 vs Plain CNN

## What it does
Compares three convolutional neural networks on **PneumoniaMNIST** (5,856 pediatric chest X-rays labeled Normal or Pneumonia):
- a 6-layer **Plain CNN baseline**,
- a deeper 10-layer plain CNN,
- **ResNet-18**, which adds residual (skip) connections.

It covers training curves, gradient flow, confusion matrices, ROC/AUC, a cost comparison (parameters and training time), a business-impact discussion, and a small Gradio demo app.

## Key result
- **ResNet-18:** 86.22% test accuracy and 80 false alarms.
- **Plain CNN baseline:** 81.89% test accuracy and 112 false alarms.
- The trade-off: ResNet-18 missed 6 of 390 pneumonia cases (Plain CNN baseline: 1), and it has about 26× more parameters and took about 11× longer to train.

> This is a learning project, not a medical device.

## Files
| File | Description |
|---|---|
| [`pneumonia-resnet-vs-cnn.ipynb`](pneumonia-resnet-vs-cnn.ipynb) | The full notebook, with saved outputs |
| `figs/` | Loss/accuracy curves, gradient flow, confusion matrices, ROC curves, cost comparison |
