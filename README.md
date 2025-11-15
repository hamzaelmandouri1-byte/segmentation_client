# Segmentation Client Stratégique et Analyse d'Attrition (Churn)

## 📋 Description du Projet

Ce projet démontre une analyse complète de segmentation client utilisant la méthode RFM (Récence, Fréquence, Montant) et l'analyse d'attrition pour optimiser la valeur vie client (CLV) et les stratégies marketing.

## 🎯 Objectifs

1. **Nettoyage de Données** : Gestion des valeurs manquantes et des outliers
2. **Calcul des Métriques RFM** : Récence, Fréquence, Montant
3. **Segmentation Statistique** : Clustering K-Means validé statistiquement
4. **Profilage de l'Attrition** : Identification des clients à risque
5. **Recommandations Actionnables** : Stratégies marketing par segment

## 🛠️ Stack Technique

- **Python** : Pandas, NumPy, Scikit-learn
- **Visualisation** : Matplotlib, Seaborn, Plotly
- **Clustering** : K-Means avec validation (Elbow Method, Silhouette Score)
- **Modélisation** : Régression logistique pour le score de propension au churn

## 📁 Structure du Projet

```
.
├── data/
│   └── transactions.csv          # Données de transactions
├── notebooks/
│   └── 01_segmentation_analysis.ipynb  # Notebook principal d'analyse
├── src/
│   ├── data_processing.py        # Fonctions de traitement des données
│   ├── rfm_calculation.py        # Calcul des scores RFM
│   ├── clustering.py             # Clustering K-Means
│   └── churn_analysis.py         # Analyse d'attrition
├── reports/
│   └── executive_summary.md      # Synthèse exécutive
├── generate_data.py              # Script de génération de données
├── requirements.txt              # Dépendances Python
└── README.md                     # Ce fichier
```

## 🚀 Installation et Utilisation

### 1. Installation des dépendances

```bash
pip install -r requirements.txt
```

### 2. Génération des données

```bash
python generate_data.py
```

### 3. Exécution de l'analyse

Ouvrir le notebook Jupyter :
```bash
jupyter notebook notebooks/01_segmentation_analysis.ipynb
```

Ou utiliser les scripts Python directement.

## 📊 Livrables

1. **Notebook d'analyse complet** avec toutes les étapes
2. **Tableau de bord interactif** (visualisations Plotly)
3. **Synthèse exécutive** avec recommandations
4. **Code modulaire et réutilisable**

## 📈 Métriques Clés

- **RFM Scores** : Récence, Fréquence, Montant
- **CLV** : Customer Lifetime Value
- **Churn Score** : Score de propension au churn
- **Silhouette Score** : Validation du clustering

## 👥 Segments Identifiés

- **Champions** : Clients très actifs et récents
- **Fidèles** : Clients réguliers
- **À Risque** : Clients qui ralentissent
- **Dormants** : Clients inactifs
- **Nouveaux** : Clients récents

## 📝 Auteur

Projet réalisé dans le cadre d'une démonstration de compétences en Data Science et Analyse Business.

