import pandas as pd
import os

files_list = [
    'kcc_bihar_2026_jan.csv', 
    'kcc_gujarat_2026_jan.csv', 
    'kcc_maharashtra_2026_jan.csv'
]

df_list = []
for f in files_list:
    if os.path.exists(f):
        temp_df = pd.read_csv(f, low_memory=False)
        temp_df['Source_File'] = f
        df_list.append(temp_df)
        print(f"Successfully loaded: {f}")
    else:
        print(f"File nahi mili: {f}")

if df_list:
    df = pd.concat(df_list, ignore_index=True)
    print(f"\nTotal raw rows loaded: {len(df)}")
    
    df = df.dropna(subset=['QueryText', 'Crop', 'KccAns'])
    df = df[df['QueryText'].str.split().str.len() > 3]
    
    before_dup = len(df)
    df = df.drop_duplicates(subset=['QueryText'])
    print(f"Exact duplicates removed: {before_dup - len(df)}")
    
    banned_pesticides = ['monocrotophos', 'endosulfan', 'phorate', 'carbofuran', 'methyl parathion', 'dichlorvos', 'triazophos']
    pattern = '|'.join(banned_pesticides)
    mask = df['KccAns'].str.lower().str.contains(pattern, na=False)
    df = df[~mask]
    
    df.to_csv('kcc_clean.csv', index=False)
    print(f"\nFinal clean dataset saved successfully as 'kcc_clean.csv' with {len(df)} rows!")
else:
    print("Error: Ek bhi file load nahi ho payi.")