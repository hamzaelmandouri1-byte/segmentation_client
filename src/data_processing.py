"""
Module de traitement et nettoyage des données transactionnelles.
"""

import pandas as pd
import numpy as np
from datetime import datetime

def load_data(file_path):
    """
    Charge les données de transactions depuis un fichier CSV.
    
    Parameters:
    -----------
    file_path : str
        Chemin vers le fichier CSV
        
    Returns:
    --------
    pd.DataFrame
        DataFrame contenant les transactions
        
    Raises:
    ------
    FileNotFoundError
        Si le fichier n'existe pas
    """
    import os
    from pathlib import Path
    
    # Vérifier si le fichier existe
    file_path_obj = Path(file_path)
    if not file_path_obj.exists():
        raise FileNotFoundError(
            f"Le fichier {file_path} n'existe pas.\n"
            f"Veuillez exécuter 'python generate_data.py' pour générer les données, "
            f"ou vérifier que le chemin est correct."
        )
    
    df = pd.read_csv(file_path)
    df['TransactionDate'] = pd.to_datetime(df['TransactionDate'])
    return df

def clean_data(df):
    """
    Nettoie les données : gestion des valeurs manquantes et des outliers.
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame brut des transactions
        
    Returns:
    --------
    pd.DataFrame
        DataFrame nettoyé
    """
    df_clean = df.copy()
    
    # Suppression des doublons
    df_clean = df_clean.drop_duplicates(subset=['TransactionID'], keep='first')
    
    # Gestion des valeurs manquantes dans ProductCategory
    df_clean['ProductCategory'] = df_clean['ProductCategory'].fillna('Unknown')
    
    # Gestion des valeurs manquantes dans Amount (si présentes)
    if df_clean['Amount'].isna().any():
        df_clean = df_clean.dropna(subset=['Amount'])
    
    # Gestion des outliers dans Amount (méthode IQR)
    Q1 = df_clean['Amount'].quantile(0.25)
    Q3 = df_clean['Amount'].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 3 * IQR  # Utilisation de 3*IQR pour être moins restrictif
    upper_bound = Q3 + 3 * IQR
    
    # Capping des outliers au lieu de les supprimer
    df_clean['Amount'] = df_clean['Amount'].clip(lower=lower_bound, upper=upper_bound)
    
    # Vérification des dates invalides
    df_clean = df_clean[df_clean['TransactionDate'].notna()]
    
    # Suppression des montants négatifs ou nuls
    df_clean = df_clean[df_clean['Amount'] > 0]
    
    return df_clean

def get_data_summary(df):
    """
    Génère un résumé statistique des données.
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame des transactions
        
    Returns:
    --------
    dict
        Dictionnaire contenant les statistiques clés
    """
    summary = {
        'n_transactions': len(df),
        'n_customers': df['CustomerID'].nunique(),
        'date_range': {
            'start': df['TransactionDate'].min(),
            'end': df['TransactionDate'].max()
        },
        'total_revenue': df['Amount'].sum(),
        'avg_transaction_value': df['Amount'].mean(),
        'median_transaction_value': df['Amount'].median(),
        'missing_values': df.isnull().sum().to_dict()
    }
    return summary

