import os
import pandas as pd
import numpy as np

def load_harmonized_raw_ispu(data_dir=None):
    """
    Memuat dan menyelaraskan skema 2 dataset mentah SPKU DLH DKI Jakarta (2010-2021 & 2022)
    TANPA melakukan imputasi statistik sebelum pemisahan data (mencegah data leakage).
    Tahap di fungsi ini murni bersifat baris-independen (deterministic cleaning):
    1. Konversi tipe numerik & perbaikan desimal koma (',' -> '.')
    2. Penyaringan baris yang memiliki pengukuran PM2.5 valid
    3. Harmonisasi label kelas target ('BAIK', 'SEDANG', 'TIDAK SEHAT') & encoding (0, 1, 2)
    """
    if data_dir is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(base_dir, "data")

    file_1 = os.path.join(data_dir, "ispu_2010_2021.csv")
    file_2 = os.path.join(data_dir, "ispu_2022.csv")

    # 1. Load File 1 (2010 - 2021)
    df1 = pd.read_csv(file_1)
    df1['pm25'] = pd.to_numeric(df1['pm25'], errors='coerce')
    df1 = df1.dropna(subset=['pm25'])

    df1_clean = pd.DataFrame({
        'pm25': df1['pm25'],
        'pm10': pd.to_numeric(df1['pm10'], errors='coerce'),
        'so2': pd.to_numeric(df1['so2'], errors='coerce'),
        'co': pd.to_numeric(df1['co'], errors='coerce'),
        'o3': pd.to_numeric(df1['o3'], errors='coerce'),
        'no2': pd.to_numeric(df1['no2'], errors='coerce'),
        'category_raw': df1['categori'].astype(str).str.strip().str.upper()
    })

    # 2. Load File 2 (2022)
    df2 = pd.read_csv(file_2, sep=';')
    for col in ['PM_25', 'PM_10', 'SO2', 'CO', 'O3', 'NO2']:
        if col in df2.columns:
            df2[col] = df2[col].astype(str).str.replace(',', '.')

    df2_clean = pd.DataFrame({
        'pm25': pd.to_numeric(df2['PM_25'], errors='coerce'),
        'pm10': pd.to_numeric(df2['PM_10'], errors='coerce'),
        'so2': pd.to_numeric(df2['SO2'], errors='coerce'),
        'co': pd.to_numeric(df2['CO'], errors='coerce'),
        'o3': pd.to_numeric(df2['O3'], errors='coerce'),
        'no2': pd.to_numeric(df2['NO2'], errors='coerce'),
        'category_raw': df2['Kategori'].astype(str).str.strip().str.upper()
    })

    # 3. Gabungkan kedua dataset & filter label kategori resmi
    df_combined = pd.concat([df1_clean, df2_clean], ignore_index=True)
    valid_categories = {'BAIK', 'SEDANG', 'TIDAK SEHAT'}
    df_harmonized = df_combined[df_combined['category_raw'].isin(valid_categories)].copy()

    features = ['pm25', 'pm10', 'so2', 'co', 'o3', 'no2']
    for f in features:
        df_harmonized[f] = df_harmonized[f].round(1)

    label_map = {'BAIK': 0, 'SEDANG': 1, 'TIDAK SEHAT': 2}
    df_harmonized['category_code'] = df_harmonized['category_raw'].map(label_map)
    df_harmonized['category'] = df_harmonized['category_raw']
    df_harmonized = df_harmonized.drop(columns=['category_raw']).reset_index(drop=True)
    return df_harmonized


def preprocess_ispu_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "data")

    print("=" * 64)
    print("RESPIRA - PREPROCESSING DATASET ISPU DKI JAKARTA")
    print("=" * 64)

    df_raw = load_harmonized_raw_ispu(data_dir)
    features = ['pm25', 'pm10', 'so2', 'co', 'o3', 'no2']

    print(f"Total sampel valid (sebelum imputasi): {len(df_raw)} baris")
    print("\nJumlah Missing Value per Fitur (Data Mentah):")
    print(df_raw[features].isna().sum())
    print(f"Jumlah Baris Duplikat Persis: {df_raw.duplicated().sum()}")

    # Catatan Metodologis:
    # Pada pemodelan Supervised (Klasifikasi ISPU), SimpleImputer(strategy='median')
    # di-fit HANYA pada X_train setelah train_test_split untuk mencegah data leakage.
    # File cleaned_ispu_dataset.csv ini disediakan sebagai arsip eksplorasi umum & unsupervised.
    df_final = df_raw.copy()
    for f in features:
        median_val = df_final[f].median()
        df_final[f] = df_final[f].fillna(median_val).round(1)

    output_path = os.path.join(data_dir, "cleaned_ispu_dataset.csv")
    df_final.to_csv(output_path, index=False)

    print("\nPreprocessing Selesai!")
    print(f"File disimpan di: {output_path}")
    print(f"Total sampel bersih final: {len(df_final)} baris data riil")
    print("\nDistribusi Kelas Target:")
    print(df_final['category'].value_counts())
    print("\nStatistik Deskriptif Fitur Polutan:")
    print(df_final[features].describe().round(2))
    print("=" * 64)

    return df_final

if __name__ == "__main__":
    preprocess_ispu_data()
