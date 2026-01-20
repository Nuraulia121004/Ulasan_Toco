import pandas as pd
import csv

file_path_input = 'new.csv'

df = pd.read_csv(
    file_path_input,
    header=None,
    sep='\t',     
    engine='python',
    quoting=csv.QUOTE_NONE,
    encoding='latin-1' 
)

kolom_pecahan = df.columns[1:]

df['Teks_Gabungan'] = df[kolom_pecahan].apply(
    lambda row: ' '.join(row.values.astype(str).tolist()).strip(),
    axis=1
)

df['Teks_Gabungan'] = df['Teks_Gabungan'].str.replace(r'\s+', ' ', regex=True).str.strip()

df[0] = df[0].astype(str).str.strip() + ' ' + df['Teks_Gabungan'].astype(str).str.strip()

df_final = df.drop(columns=kolom_pecahan)
df_final = df_final.drop(columns=['Teks_Gabungan'])

df_final.rename(columns={0: 'content'}, inplace=True)

output_file_path = 'final.csv'

df_final.to_csv(output_file_path, index=False, sep=';', encoding='utf-8')

print(f"Data berhasil digabungkan ke kolom 'content' dan disimpan ke file:")
print(f"'{output_file_path}'")