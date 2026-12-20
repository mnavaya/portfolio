# Applied Deep Learning Portfolio

**Website:** [https://mnavaya.github.io/portfolio/](https://mnavaya.github.io/portfolio/) ([index.html](index.html))

**By [Morgan Navaya](https://github.com/mnavaya)**

Applied deep learning and AI projects from my MS Analytics studies at Saint Louis University, where I'm building skills in AI and analytics and learning how to combine the two.

## Projects

| Project | What it does | Tools | Key result |
|---|---|---|---|
| [Pneumonia Detection: ResNet-18 vs Plain CNN](pneumonia-resnet-vs-cnn/) | Compares a 6-layer Plain CNN baseline, a deeper plain CNN, and ResNet-18 at spotting pneumonia in chest X-rays, and looks at the trade-off between accuracy, missed cases, and training cost. | PyTorch, torchvision, MedMNIST, scikit-learn, Gradio | ResNet-18 reached **86.22%** test accuracy vs **81.89%** for the Plain CNN baseline, with **32 fewer** false alarms (112 → 80), but missed more pneumonia cases (6 vs 1) and took about 11× longer to train. |
| [Bike-Share Demand Forecasting with RNN, LSTM, and GRU](sequence-models-rnn-lstm-gru/) | Forecasts tomorrow's total bike-share rentals in Washington, D.C. using three sequence models, compared against simple "no-learning" rules. | PyTorch, pandas, Matplotlib, Gradio | The **GRU** reached **88.6%** accuracy on the next-24-hour total, vs **82.2%** for the best naive rule (36% less error). |
| [Chicago Ride-Hail Demand Forecasting with RNN, LSTM, and GRU](chicago-ridehail-forecasting/) | Forecasts the next 24 hours of Uber / Lyft trips in Chicago from about 253 million trips (Jan 2024 - Sep 2026), plus weather and holidays, using three sequence models compared with naive rules. It also checks whether the forecast would switch on driver incentives at the right hours. | PyTorch, pandas, Matplotlib, holidays, Gradio | The **GRU** reached **96.1%** accuracy on the 24-hour total on the test period Jan - Sep 2026, vs **94.5%** for the best naive rule (same hours last week), about **29% less error** (average miss 9,636 vs 13,652 trips per day). |
| [Bill Briefs: Summarizing U.S. Bills with DistilBART](bill-briefs-distilbart/) | Uses an off-the-shelf Transformer to turn long U.S. congressional bills into short briefs, and checks the briefs against the official summaries. | Hugging Face Transformers, DistilBART, ROUGE | DistilBART's average ROUGE-L was **20.5** vs **10.0** for the "first three sentences" baseline, about **2× higher**. |
| [Multi-Agent AI System with Agno](multi-agent-agno/) | A team of AI agents: a Research Agent searches arXiv, a Context Agent searches Wikipedia and the web, and a coordinator combines their findings into one cited brief for a Chicago ride-hail analyst. | Agno, Google Gemini, arXiv, Wikipedia, DuckDuckGo, ipywidgets | Both test queries **passed all automatic checks**: 0 failed tool calls, and **7 of 7** cited URLs traced back to tool results. |
| [RAG System Built From Scratch](rag-from-scratch/) | A study assistant that answers questions about carbohydrate digestion from an open textbook. Retrieval and prompting are written by hand, with no LangChain or LlamaIndex. | sentence-transformers (MiniLM), Qwen2.5-0.5B, pypdf, NumPy, Gradio | Retrieval **Hit@5 = 1.00**, **MRR = 0.84**. Fully correct answers: **73% with RAG vs 23% without**. |
| [Clinic No-Show Risk, SMS Reminder Targeting, and Cautious Overbooking](clinic-noshow/) | Predicts which appointments at a synthetic four-clinician outpatient clinic in Harare will be missed, then uses those predictions to choose who gets an extra SMS reminder and how much careful overbooking is safe. All data is synthetic. | Python, pandas, scikit-learn, Matplotlib, Streamlit | Logistic regression reached ROC-AUC **0.670** on the held-out Oct-Dec 2025 appointments. The reminder rule flags about **60 messages/week** (precision **43.5%**, recall **59.8%**). Adding 1 extra booking per clinician-day raised utilization from **57.1%** to **60.3%** (expected), with **0** overflow days; that zero is guaranteed by how the synthetic data was built, and overflow starts at 3 extra bookings. |

## How to run

1. **Get the code.** Clone or download this repo.
2. **Install the packages.** In a terminal, from the repo folder:
   ```bash
   pip install -r requirements.txt
   ```
3. **Open a notebook.** Open any `.ipynb` file in [Jupyter](https://jupyter.org/) or upload it to [Google Colab](https://colab.research.google.com/). Then use **Run all**.

Notes:
- All notebooks run on a **CPU**. The setup cells install any missing packages automatically.
- The multi-agent project needs a free **Google Gemini API key** ([get one here](https://aistudio.google.com/apikey)). Add it in Colab Secrets as `GOOGLE_API_KEY`. No key is stored in the notebook.
- Each project folder has its own short README with more detail.
- The clinic no-show project is a set of Python scripts rather than a single notebook. Run its scripts in order as its README describes, then run the tests. Its Streamlit dashboard runs locally with `streamlit run src/app.py`.

## Contact

GitHub: [github.com/mnavaya](https://github.com/mnavaya)
