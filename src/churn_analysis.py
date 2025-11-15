"""
Module d'analyse d'attrition (Churn) et de calcul de score de propension.
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score, roc_curve
import warnings
warnings.filterwarnings('ignore')

def identify_churn_customers(rfm_df, recency_threshold=90):
    """
    Identifie les clients en churn basé sur un seuil de récence.
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les métriques RFM
    recency_threshold : int
        Seuil en jours : clients avec récence > seuil sont considérés en churn
        
    Returns:
    --------
    pd.DataFrame
        DataFrame avec la colonne 'Churn' (0 ou 1) ajoutée
    """
    rfm_churn = rfm_df.copy()
    rfm_churn['Churn'] = (rfm_churn['Recency'] > recency_threshold).astype(int)
    return rfm_churn

def calculate_churn_rate_by_segment(rfm_df, segment_col='Cluster_Name'):
    """
    Calcule le taux de churn par segment.
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les métriques RFM et colonne Churn
    segment_col : str
        Nom de la colonne de segmentation
        
    Returns:
    --------
    pd.DataFrame
        DataFrame avec les taux de churn par segment
    """
    churn_analysis = rfm_df.groupby(segment_col).agg({
        'Churn': ['sum', 'count', 'mean'],
        'CustomerID': 'count'
    }).round(3)
    
    churn_analysis.columns = ['Churn_Count', 'Total', 'Churn_Rate', 'Size']
    churn_analysis = churn_analysis.sort_values('Churn_Rate', ascending=False)
    
    return churn_analysis

def prepare_churn_features(rfm_df):
    """
    Prépare les features pour le modèle de prédiction de churn.
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les métriques RFM
        
    Returns:
    --------
    np.ndarray, pd.Series
        Features X et target y
    """
    # Features : Recency, Frequency, Monetary
    X = rfm_df[['Recency', 'Frequency', 'Monetary']].values
    
    # Transformation logarithmique pour normaliser
    X_log = np.log1p(X)
    
    # Target : Churn (0 ou 1)
    y = rfm_df['Churn'].values
    
    return X_log, y

def train_churn_model(rfm_df, test_size=0.2, random_state=42):
    """
    Entraîne un modèle de régression logistique pour prédire le churn.
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les métriques RFM et colonne Churn
    test_size : float
        Proportion des données pour le test
    random_state : int
        Seed pour la reproductibilité
        
    Returns:
    --------
    LogisticRegression, dict
        Modèle entraîné et métriques de performance
    """
    # Préparation des données
    X, y = prepare_churn_features(rfm_df)
    
    # Split train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    
    # Entraînement du modèle
    model = LogisticRegression(random_state=random_state, max_iter=1000)
    model.fit(X_train, y_train)
    
    # Prédictions
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    # Métriques
    metrics = {
        'classification_report': classification_report(y_test, y_pred, output_dict=True),
        'roc_auc': roc_auc_score(y_test, y_pred_proba),
        'train_accuracy': model.score(X_train, y_train),
        'test_accuracy': model.score(X_test, y_test)
    }
    
    return model, metrics

def calculate_churn_propensity(rfm_df, model):
    """
    Calcule le score de propension au churn pour chaque client.
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les métriques RFM
    model : LogisticRegression
        Modèle de régression logistique entraîné
        
    Returns:
    --------
    pd.DataFrame
        DataFrame avec la colonne 'Churn_Propensity' ajoutée
    """
    rfm_propensity = rfm_df.copy()
    
    # Préparation des features
    X, _ = prepare_churn_features(rfm_propensity)
    
    # Calcul de la propension
    churn_propensity = model.predict_proba(X)[:, 1]
    rfm_propensity['Churn_Propensity'] = churn_propensity
    
    # Classification en risque (basé sur des seuils)
    rfm_propensity['Churn_Risk'] = pd.cut(
        rfm_propensity['Churn_Propensity'],
        bins=[0, 0.3, 0.7, 1.0],
        labels=['Faible', 'Moyen', 'Élevé']
    )
    
    return rfm_propensity

def get_high_risk_customers(rfm_df, threshold=0.7):
    """
    Identifie les clients à haut risque de churn.
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les scores de propension
    threshold : float
        Seuil de propension pour considérer un client à haut risque
        
    Returns:
    --------
    pd.DataFrame
        DataFrame filtré avec uniquement les clients à haut risque
    """
    high_risk = rfm_df[rfm_df['Churn_Propensity'] >= threshold].copy()
    high_risk = high_risk.sort_values('Churn_Propensity', ascending=False)
    return high_risk

