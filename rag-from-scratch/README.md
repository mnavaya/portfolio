# RAG System Built From Scratch: Carbohydrate Digestion Study Assistant

## What it does
Builds a **Retrieval-Augmented Generation (RAG)** study assistant for one textbook topic (carbohydrate digestion, from the open textbook *Human Nutrition*), with **no LangChain and no LlamaIndex**. Every step is written by hand:
1. load and clean a 20-page PDF excerpt,
2. chunk it three ways,
3. embed the chunks with MiniLM into a NumPy array,
4. retrieve the top-k chunks with cosine similarity,
5. build a grounded prompt,
6. generate an answer with the small open-source model Qwen2.5-0.5B on a CPU.

It also includes a retrieval evaluation, a with-vs-without-RAG answer evaluation, a failure analysis, and a Gradio demo.

## Key result
- **Retrieval:** Hit@5 **1.00**, MRR **0.84** (section-based chunking).
- **Answers:** fully correct answers went from **23% without RAG** to **73% with RAG**.

## Files
| File | Description |
|---|---|
| [`rag-from-scratch.ipynb`](rag-from-scratch.ipynb) | The full notebook, with saved outputs (the PDF downloads automatically) |
| `figures/` | Pipeline diagram, cleaning, chunk sizes, retrieval by strategy, tuning, embeddings vs keyword, with vs without RAG |
| `screenshots/` | Screenshots of the Gradio demo |
| `outputs/` | Saved metrics and answer tables (CSV/JSON) |
