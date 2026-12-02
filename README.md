# Agriculture SLM — Offline Advisory Assistant in Indian Languages

An edge-optimized 1.5B Small Language Model (SLM) for Indian agriculture, designed to run offline on mobile or CPU hardware with strict safety guardrails (Section 8 compliant).

## Project Structure
- `01_clean_data.py`: Raw KCC data cleaning, exact/near-duplication removal, and CIBRC banned pesticide filtering.
- `02_build_dataset.py`: Generates `train_data.jsonl` and the 100-item evaluation test set (`test_100.jsonl`).
- `evaluate.py`: Evaluates Task 1 (Crop Accuracy, Category Macro-F1) and Task 2 (Groundedness, Abstention Rate).
- `demo.py`: Offline Gradio farmer advisory interface powered by `llama-cpp-python` (GGUF).
- `REPORT.md`: Detailed 4-page assignment report.
- `MODEL_CARD.md`: Model summary and limitations.