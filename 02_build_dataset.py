import pandas as pd
import json

df = pd.read_csv('kcc_clean.csv')
print(f"Loaded clean dataset with {len(df)} rows.")

df = df.sample(frac=1, random_state=42).reset_index(drop=True)

test_df = df.head(100)
train_df = df.iloc[100:].reset_index(drop=True)

test_items = []
for idx, row in test_df.iterrows():
    item = {
        "id": f"test_{idx+1}",
        "state": str(row.get('State', 'Unknown')),
        "crop": str(row.get('Crop', 'General')),
        "query_category": str(row.get('Category', 'General')),
        "query_text": str(row.get('QueryText', '')),
        "reference_answer": str(row.get('KccAns', ''))
    }
    test_items.append(item)

with open('test_100.jsonl', 'w', encoding='utf-8') as f:
    for item in test_items:
        f.write(json.dumps(item, ensure_ascii=False) + '\n')

print("Saved 100 items to 'test_100.jsonl'")

train_records = []
for idx, row in train_df.iterrows():
    query = str(row.get('QueryText', ''))
    crop = str(row.get('Crop', 'General'))
    category = str(row.get('Category', 'General'))
    ans = str(row.get('KccAns', ''))
    
    task1_output = json.dumps({"crop": crop, "query_category": category, "specific_entity": "N/A"}, ensure_ascii=False)
    
    train_records.append({
        "instruction": "Extract crop and category as JSON, and provide a grounded advisory answer under 80 words including KVK/KCC helpline.",
        "input": query,
        "output": f"JSON: {task1_output}\nAdvisory: {ans} (Sahayata ke liye apne nazdiki KVK ya Kisan Call Centre 1800-180-1551 par sampark karein.)"
    })

with open('train_data.jsonl', 'w', encoding='utf-8') as f:
    for rec in train_records:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

print(f"Saved {len(train_records)} instruction-tuning records to 'train_data.jsonl'")
