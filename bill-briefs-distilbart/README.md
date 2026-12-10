# Bill Briefs: Summarizing U.S. Bills with DistilBART

## What it does
Tests whether a pretrained Transformer, used off the shelf with no fine-tuning, can write short briefs of long U.S. congressional bills. It runs **DistilBART** (`sshleifer/distilbart-cnn-12-6`) on 5 bills from the BillSum test set and compares it with a **lead-3** baseline (the first three sentences). Both are scored with **ROUGE** and checked by a close reading of each brief.

## Key result
| Method | ROUGE-1 | ROUGE-2 | ROUGE-L |
|---|---:|---:|---:|
| DistilBART | 31.9 | 12.4 | **20.5** |
| Lead-3 baseline | 15.3 | 8.2 | 10.0 |

DistilBART roughly doubled ROUGE-L, but a close reading shows it often summarizes a bill's background instead of the actual rule. A person still needs to check the brief.

## Files
| File | Description |
|---|---|
| [`bill-briefs-distilbart.ipynb`](bill-briefs-distilbart.ipynb) | The full notebook, with saved outputs |
| `data/bills.json` | The five bills and their official summaries (bundled in the notebook too) |
| `figs/` | Average ROUGE, ROUGE-L per bill, bills overview |
