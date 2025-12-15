# tests/latency_test.py

import requests
import time
import statistics
import numpy as np

# --- Paramètres de Test ---
URL = "http://127.0.0.1:8000/recommend/1"  # Utilisez un ID utilisateur valide
NUM_REQUESTS = 100  # Nombre de requêtes à envoyer
LATENCY_TARGET_MS = 200  # Objectif à ne pas dépasser (200 ms)


def measure_latency():
    latencies = []

    # Préchauffage (warm-up) - Le premier appel est souvent lent
    requests.get(URL)

    print(f"--- Démarrage des tests de latence ({NUM_REQUESTS} requêtes) ---")

    for i in range(NUM_REQUESTS):
        start_time = time.perf_counter()  # Utiliser perf_counter pour plus de précision
        try:
            response = requests.get(URL)
            response.raise_for_status()  # Lève une exception si le statut est une erreur (4xx ou 5xx)
            end_time = time.perf_counter()

            # Temps de réponse en millisecondes
            latency_ms = (end_time - start_time) * 1000
            latencies.append(latency_ms)

            # if i % 10 == 0:
            #     print(f"Requête {i+1}: {latency_ms:.2f} ms")

        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la requête {i + 1}: {e}")

    if latencies:
        # Calcul des statistiques clés
        average_latency = statistics.mean(latencies)
        p95_latency = np.percentile(latencies, 95)  # 95e centile (mieux que la moyenne pour le temps réel)

        print("\n--- Résultats des Tests de Latence ---")
        print(f"Nombre de requêtes: {len(latencies)}")
        print(f"Latence Moyenne: {average_latency:.2f} ms")
        print(f"Latence 95e centile (P95): {p95_latency:.2f} ms")

        if p95_latency < LATENCY_TARGET_MS:
            print(f"✅ OBJECTIF ATTEINT! La latence P95 est inférieure à {LATENCY_TARGET_MS} ms.")
        else:
            print(f"❌ OBJECTIF NON ATTEINT. La latence P95 doit être optimisée.")
    else:
        print("Aucune latence enregistrée. Vérifiez que l'API est lancée.")


if __name__ == "__main__":
    measure_latency()