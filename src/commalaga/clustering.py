"""Segmentación exploratoria; un cluster no certifica que una zona sea dormitorio."""

import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler

FEATURES = ["dependency_pct", "outbound_change_pct", "balance_ratio", "log_outbound"]


def build_features(comparison, capital):
    out = comparison[comparison.zone_id != capital].copy()
    out["balance_ratio"] = out.inbound / out.outbound_work.replace(0, np.nan)
    out["log_outbound"] = np.log1p(out.outbound_work)
    # Se excluyen filas incompletas: no se inventan observaciones para entrenar.
    return (
        out.replace([np.inf, -np.inf], np.nan)
        .dropna(subset=FEATURES)
        .reset_index(drop=True)
    )


def cluster_profiles(features):
    """Escala una vez y compara k=2..5 en KMeans y jerárquico Ward.

    La silueta es validación interna, no precisión predictiva. Se mide además
    estabilidad de KMeans ante distintas semillas mediante ARI.
    """
    if len(features) < 6:
        raise ValueError("Se necesitan al menos seis zonas con datos completos.")
    x = StandardScaler().fit_transform(features[FEATURES])
    distinct = len(np.unique(x, axis=0))
    if distinct < 3:
        raise ValueError("No hay perfiles distintos suficientes para segmentar.")
    rows, labels_by_key = [], {}
    for k in range(2, min(5, len(x) - 1, distinct - 1) + 1):
        for algorithm in ["KMeans", "Ward"]:
            if algorithm == "KMeans":
                model = KMeans(n_clusters=k, n_init=20, random_state=42)
            else:
                model = AgglomerativeClustering(n_clusters=k)
            labels = model.fit_predict(x)
            key = (algorithm, k)
            labels_by_key[key] = labels
            stability = None
            if algorithm == "KMeans":
                agreements = []
                for seed in [7, 21, 84]:
                    trial = KMeans(n_clusters=k, n_init=10, random_state=seed)
                    trial_labels = trial.fit_predict(x)
                    agreements.append(adjusted_rand_score(labels, trial_labels))
                stability = float(np.mean(agreements))
            rows.append(
                {
                    "algorithm": algorithm,
                    "k": k,
                    "silhouette": float(silhouette_score(x, labels)),
                    "davies_bouldin": float(davies_bouldin_score(x, labels)),
                    "inertia": float(model.inertia_) if algorithm == "KMeans" else None,
                    "stability_ari": stability,
                }
            )
    scores = (
        pd.DataFrame(rows)
        .sort_values(["silhouette", "k"], ascending=[False, True])
        .reset_index(drop=True)
    )
    best = scores.iloc[0]
    result = features.copy()
    result["cluster"] = labels_by_key[(best.algorithm, int(best.k))] + 1
    return result, scores
