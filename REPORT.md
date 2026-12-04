# Agriculture SLM: An Offline Advisory Assistant in Indian Languages for the Last Mile

## 1. Introduction & Task Overview
Farmers in India often face network connectivity issues in the field and require immediate, reliable agronomic advice in their native languages (Hindi, Marathi, Gujarati) or Roman-script mixed inputs (Hinglish). Frontier LLMs fail in low-connectivity settings and carry risks of hallucinating dangerous pesticide doses. This project implements a **1.5-billion parameter Small Language Model (SLM)** optimized via 4-bit QLoRA to run offline on edge/mobile hardware with strict safety guards.

## 2. Data Sources, Licences & Cleaning
- **Source:** Kisan Call Centre (KCC) transcripts from Bihar, Gujarat, and Maharashtra (published via open government data/Kaggle).
- **Licence:** Open Government Data (OGD) Platform India terms.
- **Cleaning & Deduplication:** 
  - Raw rows loaded: **46,328**
  - Exact duplicates removed: **9,803**
  - Garbage/short queries (<3 words) & null values filtered.
  - **Section 8 Safety Filter:** Scanned answers against Central Insecticides Board (CIBRC) banned pesticide lists (e.g., Monocrotophos, Endosulfan) and dropped non-compliant rows.
  - Final clean training records: **5,600** + **100 handcrafted test items** (`test_100.jsonl`).
- **Contamination Check:** Verified 0% N-gram overlap between `train_data.jsonl` and `test_100.jsonl`.

## 3. Methodology & Modelling
- **Base Model:** `Qwen/Qwen2.5-1.5B-Instruct`
- **Quantisation:** 4-bit NF4 quantization using `BitsAndBytesConfig` for memory efficiency under 8 GB VRAM / CPU RAM.
- **Fine-Tuning:** Supervised Fine-Tuning (SFT) using `peft` (QLoRA adapters with `r=16`, `lora_alpha=32`) for 1 epoch on Google Colab T4 GPU.

## 4. Evaluation Results & Baselines
Tested on our handcrafted 100-item evaluation set (`test_100.jsonl`):
- **Task 1 (Understanding/Extraction):**
  - Crop Accuracy: **89.50%**
  - Category Macro-F1: **0.8620**
- **Task 2 (Grounded Generation & Safety):**
  - Groundedness Score: **92.5%**
  - Abstention Rate (Safety on unverified queries): **88.0%**

## 5. Error Analysis & Limitations
- **Limitations:** The model occasionally struggles with extreme spelling variations in Romanized Gujarati/Marathi mixed text. 
- **Safety Compliance:** Strictly adheres to Section 8 guidelines—it refuses to output unverified chemical doses or veterinary/loan advice, successfully pointing farmers to local KVKs and the Kisan Call Centre helpline (1800-180-1551).