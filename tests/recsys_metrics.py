import requests
import statistics

# --- Paramètres de Test ---
K = 5  # Nombre d'items que nous considérons pour la précision (ex: top 5)
TEST_USERS = [1, 2, 3]

# VÉRITÉ TERRAIN SIMULÉE : Ce que l'utilisateur a VRAIMENT aimé/acheté après
# Ces données sont STATIQUES pour le test.
GROUND_TRUTH = {
    1: {104, 101, 201},  # Alice a aimé 104, 101, 201
    2: {102, 202},  # Bob a aimé 102, 202
    3: {104, 203, 103},  # Charlie a aimé 104, 203, 103
}


def calculate_precision_at_k(recommendations, truth_set, k):
    """Calcule la Precision@K pour une liste de recommandations."""
    if not recommendations:
        return 0.0

    # Extraire les K premiers item_id recommandés
    top_k_recs = {item['item_id'] for item in recommendations[:k]}

    # Calculer le nombre d'intersections (items pertinents dans le top K)
    num_hits = len(top_k_recs.intersection(truth_set))

    # Precision@K = Hits / K
    return num_hits / k


def evaluate_recsys():
    precision_scores = []

    print("\n--- Évaluation Precision@K ---")

    for user_id in TEST_USERS:
        url = f"http://127.0.0.1:8000/recommend/{user_id}"

        try:
            response = requests.get(url)
            response.raise_for_status()
            recommendations = response.json()

            truth_set = GROUND_TRUTH.get(user_id, set())

            # Calcul de la métrique
            precision = calculate_precision_at_k(recommendations, truth_set, K)
            precision_scores.append(precision)

            print(f"Utilisateur {user_id}: Precision@{K} = {precision:.4f} (Hits: {int(precision * K)})")

        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la requête pour User {user_id}: {e}")
            continue

    if precision_scores:
        avg_precision = statistics.mean(precision_scores)
        print("\n--- Résultat Global ---")
        print(f"Precision@{K} Moyenne sur {len(TEST_USERS)} utilisateurs : {avg_precision:.4f}")

        # Ce chiffre est votre principal indicateur d'efficacité pour le rapport.

if __name__ == "__main__":
    evaluate_recsys()