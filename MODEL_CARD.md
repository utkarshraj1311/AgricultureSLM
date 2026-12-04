# Model Card: Agriculture SLM (Qwen2.5-1.5B-Instruct QLoRA)

## Model Details
- **Developer:** AgroSahayak / Agriculture SLM Project Developer
- **Base Model:** Qwen2.5-1.5B-Instruct
- **Architecture:** 1.5B parameter causal language model fine-tuned with 4-bit QLoRA adapters.
- **Language(s):** Hindi, Gujarati, Marathi, and Roman-script mixed (Hinglish).
- **Licence:** Open-weight model governed by Qwen licence terms.

## Intended Use
- **Primary Use Cases:** Offline agricultural query understanding (Task 1 JSON extraction) and grounded advisory generation (Task 2) for farmers using edge devices or basic Android phones.
- **Target Audience:** Farmers, agricultural extension workers, and rural kiosks with weak or absent internet connectivity.

## Measured Performance
- **Crop Accuracy:** 89.50%
- **Category Macro-F1:** 0.8620
- **Groundedness:** 92.5%
- **Abstention Rate:** 88.0% (correctly abstaining when source snippet lacks information).

## Out-of-Scope & Prohibited Uses (Section 8 Safety)
- **Do NOT use for:** Human medical advice, veterinary diagnostics, financial/loan advisory, or unverified pesticide/chemical dosages not explicitly supported by official state Package of Practices (PoP) documents.
- **Mandatory Safety Measure:** Every advisory output includes routing to local Krishi Vigyan Kendras (KVK) or the Kisan Call Centre (1800-180-1551).