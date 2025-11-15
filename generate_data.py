"""
Script pour générer un jeu de données de transactions réaliste
pour l'analyse de segmentation client et d'attrition.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def generate_transaction_data(n_customers=5000, n_transactions=50000, start_date='2022-01-01', end_date='2024-12-31'):
    """
    Génère un jeu de données de transactions réaliste avec différents profils de clients.
    
    Parameters:
    -----------
    n_customers : int
        Nombre de clients uniques
    n_transactions : int
        Nombre total de transactions
    start_date : str
        Date de début de la période
    end_date : str
        Date de fin de la période
    """
    np.random.seed(42)
    random.seed(42)
    
    # Conversion des dates
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    date_range = (end - start).days
    
    # Génération des IDs clients
    customer_ids = [f'CUST_{i:05d}' for i in range(1, n_customers + 1)]
    
    # Création de segments de clients avec différents comportements
    segments = {
        'Champions': {'weight': 0.20, 'freq_range': (15, 50), 'amount_range': (100, 500), 'recency_range': (0, 30)},
        'Fideles': {'weight': 0.25, 'freq_range': (8, 20), 'amount_range': (50, 200), 'recency_range': (30, 90)},
        'A_Risque': {'weight': 0.20, 'freq_range': (5, 12), 'amount_range': (30, 150), 'recency_range': (90, 180)},
        'Dormants': {'weight': 0.25, 'freq_range': (1, 8), 'amount_range': (20, 100), 'recency_range': (180, 365)},
        'Nouveaux': {'weight': 0.10, 'freq_range': (1, 5), 'amount_range': (25, 120), 'recency_range': (0, 60)}
    }
    
    # Attribution des segments aux clients
    customer_segments = {}
    customer_profiles = {}
    
    cumsum = 0
    for segment, params in segments.items():
        n_seg = int(n_customers * params['weight'])
        seg_customers = customer_ids[cumsum:cumsum + n_seg]
        cumsum += n_seg
        
        for cust_id in seg_customers:
            customer_segments[cust_id] = segment
            customer_profiles[cust_id] = {
                'base_freq': np.random.randint(params['freq_range'][0], params['freq_range'][1]),
                'base_amount': np.random.uniform(params['amount_range'][0], params['amount_range'][1]),
                'recency_days': np.random.randint(params['recency_range'][0], params['recency_range'][1])
            }
    
    # Génération des transactions
    transactions = []
    transaction_id = 1
    
    for customer_id in customer_ids:
        profile = customer_profiles[customer_id]
        segment = customer_segments[customer_id]
        
        # Nombre de transactions pour ce client
        n_cust_trans = profile['base_freq'] + np.random.randint(-2, 5)
        n_cust_trans = max(1, n_cust_trans)
        
        # Date de dernière transaction
        last_transaction_date = end - timedelta(days=profile['recency_days'])
        
        # Génération des dates de transactions
        if segment == 'Nouveaux':
            transaction_dates = sorted([
                last_transaction_date - timedelta(days=np.random.randint(0, 60))
                for _ in range(n_cust_trans)
            ])
        elif segment == 'Dormants':
            transaction_dates = sorted([
                start + timedelta(days=np.random.randint(0, date_range - 180))
                for _ in range(n_cust_trans)
            ])
        else:
            transaction_dates = sorted([
                start + timedelta(days=np.random.randint(0, date_range))
                for _ in range(n_cust_trans)
            ])
        
        # Génération des montants avec variation
        for trans_date in transaction_dates:
            amount = profile['base_amount'] * np.random.uniform(0.7, 1.5)
            amount = round(amount, 2)
            
            transactions.append({
                'TransactionID': f'TXN_{transaction_id:06d}',
                'CustomerID': customer_id,
                'TransactionDate': trans_date.strftime('%Y-%m-%d'),
                'Amount': amount,
                'ProductCategory': random.choice(['Electronics', 'Clothing', 'Home', 'Sports', 'Books', 'Food']),
                'Segment': segment
            })
            transaction_id += 1
    
    # Création du DataFrame
    df = pd.DataFrame(transactions)
    
    # Ajout de quelques valeurs manquantes et outliers pour le réalisme
    missing_indices = df.sample(frac=0.02).index
    df.loc[missing_indices, 'ProductCategory'] = np.nan
    
    # Quelques outliers dans les montants (0.5%)
    outlier_indices = df.sample(frac=0.005).index
    df.loc[outlier_indices, 'Amount'] = df.loc[outlier_indices, 'Amount'] * np.random.uniform(5, 15)
    
    # Tri par date
    df['TransactionDate'] = pd.to_datetime(df['TransactionDate'])
    df = df.sort_values('TransactionDate').reset_index(drop=True)
    
    return df

if __name__ == '__main__':
    print("Génération des données de transactions...")
    df = generate_transaction_data(n_customers=5000, n_transactions=50000)
    
    # Sauvegarde
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/transactions.csv', index=False)
    print(f"✅ {len(df)} transactions générées pour {df['CustomerID'].nunique()} clients")
    print(f"📁 Fichier sauvegardé : data/transactions.csv")
    print(f"\nAperçu des données :")
    print(df.head())
    print(f"\nStatistiques :")
    print(df.describe())

