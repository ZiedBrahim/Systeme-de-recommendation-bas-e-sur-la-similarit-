# demo_cli.py

import requests

API_URL = "http://127.0.0.1:8000/recommend/"
USER_DATA = {1: "Alice (Allergie: Gluten)", 2: "Bob (Aucune Contrainte)", 3: "Marie (Allergie: Arachide)"}  # Utiliser les noms


def run_demo():
    print("Demo du moteur de recommendation hybride")

    print("Utilisateurs disponibles pour le test:")
    for uid, name in USER_DATA.items():
        print(f"  [{uid}] - {name}")

    try:
        user_id = int(input("Entrez l'ID de l'utilisateur à tester: "))
    except ValueError:
        print("Erreur: Entrez un id valide.")
        return

    print(f"\nRequete de recommandation pour l'utilisateur {user_id}...")
    start_time = time.time()

    try:
        response = requests.get(f"{API_URL}{user_id}")
        response.raise_for_status()
        recommendations = response.json()

        latency = (time.time() - start_time) * 1000
        print(f"Recommandation reçue en {latency:.2f} ms. (Objectif < 200 ms)")
        for i, rec in enumerate(recommendations):
            print(f"  {i + 1}. Item {rec['item_id']} (Score: {rec['score']:.3f})")

    except requests.exceptions.HTTPError as e:
        print(f"ERREUR HTTP: {response.status_code}")
    except Exception as e:
        print(f"ERREUR: {e}")


if __name__ == "__main__":
    import time
    run_demo()