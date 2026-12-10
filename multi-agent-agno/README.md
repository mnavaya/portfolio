# Multi-Agent AI System with Agno

**Case study: Chicago Ride-Hail Insights Team**

## What it does
A city transport analyst asks a question about ride-hail demand in Chicago. A **team of AI agents** built with **Agno** and **Google Gemini** answers it:
- **Research Agent:** finds and summarizes recent arXiv papers.
- **Context Agent:** finds Chicago ride-hail facts, rules, and data sources on Wikipedia and the web.
- **Coordinator (Agno Team):** hands out the work, then writes one cited brief with recommendations.

The notebook also runs automatic checks (delegation, tool failures, citation grounding, required sections), a tool-failure test, and an interactive app.

## Key result
Both test queries **passed all automatic checks**:
- 0 failed or empty tool calls,
- **7 of 7** URLs in each brief traced back to tool results,
- all required brief sections present.

## Files
| File | Description |
|---|---|
| [`multi-agent-agno.ipynb`](multi-agent-agno.ipynb) | The full notebook, with saved outputs |
| `figures/architecture_diagram.png` | How the agents, coordinator, and tools fit together |
| `figures/fig11_run_metrics.png` | Automatic-check results for both test queries |
| `figures/` | Delegation logs, briefs, evaluation, tool success, and UI screens |

**Needs a free Google Gemini API key** (Colab Secrets name: `GOOGLE_API_KEY`). No key is stored in the notebook.
