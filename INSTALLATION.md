# Guide d'Installation et d'Utilisation

## Prérequis

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

## Installation

### 1. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 2. Générer les données

```bash
python generate_data.py
```

Cela créera un fichier `data/transactions.csv` avec 50,000 transactions pour 5,000 clients.

### 3. Exécuter l'analyse

#### Option A : Utiliser Jupyter Notebook (Recommandé)

```bash
jupyter notebook notebooks/01_segmentation_analysis.ipynb
```

Exécutez toutes les cellules du notebook dans l'ordre.

#### Option B : Utiliser les scripts Python directement

Vous pouvez importer et utiliser les modules dans vos propres scripts :

```python
from src.data_processing import load_data, clean_data
from src.rfm_calculation import calculate_rfm
from src.clustering import perform_kmeans_clustering
from src.churn_analysis import train_churn_model

# Charger et nettoyer les données
df = load_data('data/transactions.csv')
df_clean = clean_data(df)

# Calculer RFM
rfm = calculate_rfm(df_clean)

# Clustering
rfm_clustered, model, scaler = perform_kmeans_clustering(rfm)

# Analyse de churn
churn_model, metrics = train_churn_model(rfm_clustered)
```

## Structure des Données

### Format d'Entrée (transactions.csv)

Le fichier doit contenir les colonnes suivantes :
- `TransactionID` : Identifiant unique de la transaction
- `CustomerID` : Identifiant unique du client
- `TransactionDate` : Date de la transaction (format YYYY-MM-DD)
- `Amount` : Montant de la transaction (en euros)
- `ProductCategory` : Catégorie du produit (optionnel)

### Format de Sortie (rfm_segmentation_results.csv)

Le fichier de résultats contient :
- `CustomerID` : Identifiant du client
- `Recency` : Nombre de jours depuis la dernière transaction
- `Frequency` : Nombre total de transactions
- `Monetary` : Montant total dépensé
- `CLV` : Customer Lifetime Value
- `Cluster` : Numéro du cluster (0 à K-1)
- `Cluster_Name` : Nom du segment (Champions, Fidèles, etc.)
- `Churn` : Indicateur de churn (0 ou 1)
- `Churn_Propensity` : Score de propension au churn (0 à 1)
- `Churn_Risk` : Niveau de risque (Faible, Moyen, Élevé)

## Personnalisation

### Modifier le seuil de churn

Par défaut, un client est considéré en churn s'il n'a pas acheté depuis 90 jours. Pour modifier :

```python
from src.churn_analysis import identify_churn_customers

rfm_churn = identify_churn_customers(rfm_df, recency_threshold=120)  # 120 jours
```

### Modifier le nombre de clusters

Par défaut, le nombre optimal de clusters est déterminé automatiquement. Pour forcer un nombre spécifique :

```python
from src.clustering import perform_kmeans_clustering

rfm_clustered, model, scaler = perform_kmeans_clustering(
    rfm, n_clusters=5, log_transform=True
)
```

### Utiliser vos propres données

Remplacez simplement le fichier `data/transactions.csv` par vos propres données en respectant le format requis.

## Dépannage

### Erreur : Module non trouvé

Assurez-vous que le répertoire `src` est dans le PYTHONPATH ou utilisez :

```python
import sys
sys.path.append('src')
```

### Erreur : Fichier de données introuvable

Vérifiez que le fichier `data/transactions.csv` existe. Si non, exécutez `python generate_data.py` pour le générer.

### Erreur : Score de Silhouette faible

Si le score de Silhouette est < 0.3, cela peut indiquer :
- Des données trop dispersées
- Un nombre de clusters inadapté
- Des outliers non traités

Essayez de :
- Augmenter le nombre de clusters
- Appliquer des transformations supplémentaires aux données
- Nettoyer davantage les outliers

## Support

Pour toute question ou problème, consultez le README.md principal ou les commentaires dans le code source.

