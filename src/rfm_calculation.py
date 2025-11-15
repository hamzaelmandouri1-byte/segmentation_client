"""
Module de calcul des métriques RFM (Récence, Fréquence, Montant).
"""

import pandas as pd
import numpy as np
from datetime import datetime

def calculate_rfm(df, reference_date=None):
    """
    Calcule les métriques RFM pour chaque client.
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame des transactions nettoyées
    reference_date : datetime, optional
        Date de référence pour le calcul de la récence.
        Si None, utilise la date maximale dans les données.
        
    Returns:
    --------
    pd.DataFrame
        DataFrame avec les métriques RFM par client
    """
    if reference_date is None:
        reference_date = df['TransactionDate'].max()
    
    # Agrégation par client
    rfm = df.groupby('CustomerID').agg({
        'TransactionDate': lambda x: (reference_date - x.max()).days,  # Récence
        'TransactionID': 'count',  # Fréquence
        'Amount': 'sum'  # Montant total
    }).reset_index()
    
    # Renommage des colonnes
    rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']
    
    # Calcul de la CLV moyenne (Average Order Value * Frequency)
    rfm['CLV'] = rfm['Monetary'] / rfm['Frequency'] * rfm['Frequency']
    
    # Calcul du montant moyen par transaction
    rfm['AvgTransactionValue'] = rfm['Monetary'] / rfm['Frequency']
    
    return rfm

def assign_rfm_scores(rfm_df, recency_quantiles=[0.2, 0.4, 0.6, 0.8],
                      frequency_quantiles=[0.2, 0.4, 0.6, 0.8],
                      monetary_quantiles=[0.2, 0.4, 0.6, 0.8]):
    """
    Assigne des scores RFM (1-5) basés sur les quantiles.
    Note: Pour la récence, un score plus bas = plus récent (meilleur).
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les métriques RFM
    recency_quantiles : list
        Quantiles pour la récence
    frequency_quantiles : list
        Quantiles pour la fréquence
    monetary_quantiles : list
        Quantiles pour le montant
        
    Returns:
    --------
    pd.DataFrame
        DataFrame avec les scores RFM ajoutés
    """
    rfm_scored = rfm_df.copy()
    
    # Score de Récence (1 = plus récent, 5 = moins récent)
    rfm_scored['R_Score'] = pd.qcut(
        rfm_scored['Recency'].rank(method='first'),
        q=5, labels=[5, 4, 3, 2, 1], duplicates='drop'
    ).astype(int)
    
    # Score de Fréquence (1 = moins fréquent, 5 = plus fréquent)
    rfm_scored['F_Score'] = pd.qcut(
        rfm_scored['Frequency'].rank(method='first'),
        q=5, labels=[1, 2, 3, 4, 5], duplicates='drop'
    ).astype(int)
    
    # Score de Montant (1 = moins dépensé, 5 = plus dépensé)
    rfm_scored['M_Score'] = pd.qcut(
        rfm_scored['Monetary'].rank(method='first'),
        q=5, labels=[1, 2, 3, 4, 5], duplicates='drop'
    ).astype(int)
    
    # Score RFM combiné
    rfm_scored['RFM_Score'] = (
        rfm_scored['R_Score'].astype(str) +
        rfm_scored['F_Score'].astype(str) +
        rfm_scored['M_Score'].astype(str)
    )
    
    return rfm_scored

def segment_customers_rfm(rfm_df):
    """
    Segmente les clients basé sur les scores RFM combinés.
    Cette segmentation est basée sur des règles métier classiques.
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les scores RFM
        
    Returns:
    --------
    pd.DataFrame
        DataFrame avec la colonne 'RFM_Segment' ajoutée
    """
    rfm_segmented = rfm_df.copy()
    
    def assign_segment(row):
        r, f, m = row['R_Score'], row['F_Score'], row['M_Score']
        
        # Champions : R=1-2, F=4-5, M=4-5
        if r <= 2 and f >= 4 and m >= 4:
            return 'Champions'
        # Fidèles : R=1-2, F=3-5, M=2-5
        elif r <= 2 and f >= 3 and m >= 2:
            return 'Fideles'
        # À Risque : R=3-4, F=1-3, M=1-3
        elif r >= 3 and r <= 4 and f <= 3 and m <= 3:
            return 'A_Risque'
        # Dormants : R=4-5, F=1-2, M=1-2
        elif r >= 4 and f <= 2 and m <= 2:
            return 'Dormants'
        # Nouveaux : R=1-2, F=1-2, M=1-3
        elif r <= 2 and f <= 2 and m <= 3:
            return 'Nouveaux'
        # Potentiels : R=3-4, F=3-5, M=3-5
        elif r >= 3 and r <= 4 and f >= 3 and m >= 3:
            return 'Potentiels'
        # Ne nécessitent pas d'attention : R=1-2, F=1-2, M=4-5
        elif r <= 2 and f <= 2 and m >= 4:
            return 'Hibernating'
        else:
            return 'Autres'
    
    rfm_segmented['RFM_Segment'] = rfm_segmented.apply(assign_segment, axis=1)
    
    return rfm_segmented

