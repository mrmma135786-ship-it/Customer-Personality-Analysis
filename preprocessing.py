import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

def clean_data(file_path):
    print("[*] Loading dataset...")
    df = pd.read_excel(file_path)
    
    # Missing Values
    if 'Income' in df.columns:
        df['Income'].fillna(df['Income'].median(), inplace=True)
        
    # Duplicates
    df.drop_duplicates(inplace=True)
    if 'ID' in df.columns:
        df.drop_duplicates(subset=['ID'], inplace=True)
        
    # Date Conversion
    if 'Dt_Customer' in df.columns:
        df['Dt_Customer'] = pd.to_datetime(df['Dt_Customer'], errors='coerce')
        df['Enrollment_Year'] = df['Dt_Customer'].dt.year
        df['Enrollment_Month'] = df['Dt_Customer'].dt.month
        
    # Categorical Standardization
    if 'Marital_Status' in df.columns:
        df['Marital_Status'] = df['Marital_Status'].str.strip().str.title()
        df['Marital_Status'] = df['Marital_Status'].replace(
            {'Yolo': 'Single', 'Absurd': 'Single', 'Alone': 'Single', 'Together': 'Married'}
        )
    if 'Education' in df.columns:
        df['Education'] = df['Education'].str.strip().str.title()
        df['Education'] = df['Education'].replace({'2Nd Cycle': 'Master', 'Basic': 'Undergraduate'})
        
    # Unrealistic Ages
    current_year = 2024
    if 'Year_Birth' in df.columns:
        df['Age'] = current_year - df['Year_Birth']
        df = df[df['Age'] <= 100]
        
    # Outliers (Winsorization)
    num_cols_to_cap = ['Income', 'MntWines', 'MntFruits', 'MntMeatProducts', 'MntFishProducts', 'MntSweetProducts', 'MntGoldProds']
    for col in num_cols_to_cap:
        if col in df.columns:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            upper_limit = Q3 + 1.5 * IQR
            lower_limit = Q1 - 1.5 * IQR
            df[col] = np.where(df[col] > upper_limit, upper_limit, df[col])
            df[col] = np.where(df[col] < lower_limit, lower_limit, df[col])
            
    # Save Data
    output_dir = '03_Cleaned_Data'
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'customer_personality_cleaned.csv')
    df.to_csv(output_path, index=False)
    print(f"[+] Success: Cleaned dataset saved to '{output_path}'")
    return df

if __name__ == "__main__":
    clean_data('marketing_campaign.xlsx')
