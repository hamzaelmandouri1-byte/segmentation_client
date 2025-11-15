"""
Module de clustering K-Means pour la segmentation client.
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import warnings
warnings.filterwarnings('ignore')

def prepare_features_for_clustering(rfm_df, log_transform=True):
    """
    Prépare les features RFM pour le clustering.
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les métriques RFM
    log_transform : bool
        Si True, applique une transformation logarithmique
        
    Returns:
    --------
    pd.DataFrame, np.ndarray
        DataFrame avec features transformées, array numpy pour le clustering
    """
    features = rfm_df[['Recency', 'Frequency', 'Monetary']].copy()
    
    # Transformation logarithmique pour normaliser les distributions
    if log_transform:
        # Ajout d'une petite constante pour éviter log(0)
        features['Recency_log'] = np.log1p(features['Recency'])
        features['Frequency_log'] = np.log1p(features['Frequency'])
        features['Monetary_log'] = np.log1p(features['Monetary'])
        
        features_for_clustering = features[['Recency_log', 'Frequency_log', 'Monetary_log']].values
    else:
        features_for_clustering = features.values
    
    # Standardisation
    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features_for_clustering)
    
    return features_scaled, scaler

def find_optimal_k(rfm_df, max_k=10, log_transform=True):
    """
    Trouve le nombre optimal de clusters en utilisant la méthode du coude
    et le coefficient de silhouette.
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les métriques RFM
    max_k : int
        Nombre maximum de clusters à tester
    log_transform : bool
        Si True, applique une transformation logarithmique
        
    Returns:
    --------
    dict
        Dictionnaire avec les résultats (inertia, silhouette scores, k optimal)
    """
    features_scaled, _ = prepare_features_for_clustering(rfm_df, log_transform)
    
    inertias = []
    silhouette_scores = []
    k_range = range(2, max_k + 1)
    
    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(features_scaled)
        
        inertias.append(kmeans.inertia_)
        silhouette_avg = silhouette_score(features_scaled, labels)
        silhouette_scores.append(silhouette_avg)
    
    # Trouver le k optimal (meilleur score de silhouette)
    optimal_k = k_range[np.argmax(silhouette_scores)]
    
    results = {
        'k_range': list(k_range),
        'inertias': inertias,
        'silhouette_scores': silhouette_scores,
        'optimal_k': optimal_k,
        'best_silhouette': max(silhouette_scores)
    }
    
    return results

def perform_kmeans_clustering(rfm_df, n_clusters=None, log_transform=True):
    """
    Effectue le clustering K-Means sur les données RFM.
    
    Parameters:
    -----------
    rfm_df : pd.DataFrame
        DataFrame avec les métriques RFM
    n_clusters : int, optional
        Nombre de clusters. Si None, trouve le k optimal automatiquement.
    log_transform : bool
        Si True, applique une transformation logarithmique
        
    Returns:
    --------
    pd.DataFrame, KMeans, StandardScaler
        DataFrame avec les labels de cluster, modèle KMeans, scaler
    """
    features_scaled, scaler = prepare_features_for_clustering(rfm_df, log_transform)
    
    # Trouver le k optimal si non spécifié
    if n_clusters is None:
        optimal_results = find_optimal_k(rfm_df, log_transform=log_transform)
        n_clusters = optimal_results['optimal_k']
        print(f"K optimal trouvé : {n_clusters} (Silhouette Score: {optimal_results['best_silhouette']:.3f})")
    
    # Clustering
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(features_scaled)
    
    # Ajout des labels au DataFrame
    rfm_clustered = rfm_df.copy()
    rfm_clustered['Cluster'] = cluster_labels
    
    # Calcul du score de silhouette
    silhouette_avg = silhouette_score(features_scaled, cluster_labels)
    print(f"Score de Silhouette : {silhouette_avg:.3f}")
    
    return rfm_clustered, kmeans, scaler

def profile_clusters(rfm_clustered):
    """
    Profile les clusters en calculant les statistiques pour chaque cluster.
    
    Parameters:
    -----------
    rfm_clustered : pd.DataFrame
        DataFrame avec les labels de cluster
        
    Returns:
    --------
    pd.DataFrame
        DataFrame avec les statistiques par cluster
    """
    cluster_profile = rfm_clustered.groupby('Cluster').agg({
        'Recency': ['mean', 'std', 'min', 'max'],
        'Frequency': ['mean', 'std', 'min', 'max'],
        'Monetary': ['mean', 'std', 'min', 'max'],
        'CLV': 'mean',
        'CustomerID': 'count'
    }).round(2)
    
    cluster_profile.columns = ['_'.join(col).strip() for col in cluster_profile.columns.values]
    cluster_profile = cluster_profile.rename(columns={'CustomerID_count': 'Size'})
    
    # Trier par taille décroissante
    cluster_profile = cluster_profile.sort_values('Size', ascending=False)
    
    return cluster_profile

def assign_cluster_names(rfm_clustered):
    """
    Assigne des noms explicites aux clusters basés sur leurs caractéristiques RFM.
    
    Parameters:
    -----------
    rfm_clustered : pd.DataFrame
        DataFrame avec les labels de cluster
        
    Returns:
    --------
    pd.DataFrame
        DataFrame avec la colonne 'Cluster_Name' ajoutée
    """
    rfm_named = rfm_clustered.copy()
    
    # Calcul des moyennes par cluster
    cluster_stats = rfm_clustered.groupby('Cluster').agg({
        'Recency': 'mean',
        'Frequency': 'mean',
        'Monetary': 'mean'
    })
    
    # Médianes globales pour la classification
    median_recency = rfm_clustered['Recency'].median()
    median_frequency = rfm_clustered['Frequency'].median()
    median_monetary = rfm_clustered['Monetary'].median()
    
    def assign_name(cluster_id):
        stats = cluster_stats.loc[cluster_id]
        
        r = stats['Recency']
        f = stats['Frequency']
        m = stats['Monetary']
        
        # Champions : Récence faible, Fréquence élevée, Montant élevé
        if r < median_recency and f > median_frequency and m > median_monetary:
            return 'Champions'
        # Fidèles : Récence faible, Fréquence moyenne-élevée
        elif r < median_recency and f > median_frequency:
            return 'Fideles'
        # À Risque : Récence élevée, Fréquence faible-moyenne
        elif r > median_recency and f < median_frequency:
            return 'A_Risque'
        # Dormants : Récence très élevée, Fréquence faible
        elif r > median_recency * 1.5 and f < median_frequency:
            return 'Dormants'
        # Nouveaux : Récence faible, Fréquence faible
        elif r < median_recency and f < median_frequency:
            return 'Nouveaux'
        # Potentiels : Récence moyenne, Montant élevé
        elif r < median_recency * 1.5 and m > median_monetary:
            return 'Potentiels'
        else:
            return f'Cluster_{cluster_id}'
    
    rfm_named['Cluster_Name'] = rfm_named['Cluster'].apply(assign_name)
    
    return rfm_named

