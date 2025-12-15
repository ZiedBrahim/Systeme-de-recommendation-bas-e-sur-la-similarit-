import pickle
import numpy as np
import pandas as pd
from app.services.constraints_service import apply_constraints
from app.services.data_service import get_user_history, get_all_item_ids, get_full_item_data


class RecSysEngine:
    def __init__(self):
        try:
            with open('data/collab_model_artifacts.pkl', 'rb') as f:
                artifacts = pickle.load(f)
            self.item_similarity_df = artifacts['item_similarity']
            print("INFO: Modèle (Item-Item Matrix) chargé avec succès.")
        except FileNotFoundError:
            self.item_similarity_df = None
            print("WARNING: Le scoring sera désactivé.")
        except Exception as e:
            self.item_similarity_df = None
            print(f"ERREUR: {e}")

        self.all_system_items = get_all_item_ids()
        if not self.all_system_items:
            print("ERREUR: Impossible de charger la liste des items depuis data_service.")

    # scoring
    def _score_content(self, context: dict, item_id: int) -> float:
        item_data = get_full_item_data(item_id)
        user_id = context.get('id')
        user_history = get_user_history(user_id)

        if not item_data:
            return 0.0

        if item_data.get('stock', 0) <= 0:
            return 0.0

        score_sum = 0.0

        user_allergies = [a.lower() for a in context.get('allergies', [])]
        item_allergene = item_data.get('allergene', 'aucun').lower()
        if item_allergene != 'aucun' and item_allergene in user_allergies:
            return 0.0
        else:
            score_sum += 0.25

        if item_id in context.get('preferences', []):
            score_sum += 0.25

        if item_id in user_history:
            rating = user_history.get(item_id, 0)
            # Normalisation: rating 5 -> 0.5; rating 1 -> 0.1
            score_sum += (rating / 5.0) * 0.5

        user_age = context.get('age', 25)
        item_type = item_data.get('type', '')

        if score_sum == 0.0:
            return np.random.rand() * 0.05

        return min(1.0, score_sum)

    def _score_collaborative(self, user_history: dict) -> dict:
        scores = {}
        if not user_history or self.item_similarity_df is None:
            return {}
        rated_items = {k: v for k, v in user_history.items() if v >= 4}
        for item_id, rating in rated_items.items():
            if item_id in self.item_similarity_df.index:
                similar_items = self.item_similarity_df[item_id]
                for sim_item, similarity in similar_items.items():
                    if sim_item != item_id:
                        score = similarity * rating
                        scores[sim_item] = scores.get(sim_item, 0) + score
        if scores:
            max_score = max(scores.values())
            if max_score > 0:
                normalized_scores = {k: v / max_score for k, v in scores.items()}
                return normalized_scores

        return {}

    def generate_hybrid_recommendations(self, user_context: dict) -> list:
        user_id = user_context['id']
        user_history = get_user_history(user_id)

        all_item_ids = self.all_system_items
        collab_scores = self._score_collaborative(user_history)
        hybrid_scores = {}
        w1, w2 = 0.95, 0.05

        for item_id in all_item_ids:
            S_collab = collab_scores.get(item_id, 0)
            S_content = self._score_content(user_context, item_id)
            S_final = (w1 * S_content) + (w2 * S_collab)
            S_final = min(1.0, S_final)

            if S_final > 0:
                hybrid_scores[item_id] = S_final

        raw_recommendations = [{"item_id": k, "score": v} for k, v in hybrid_scores.items()]
        raw_recommendations.sort(key=lambda x: x['score'], reverse=True)
        final_recommendations = apply_constraints(raw_recommendations, user_context)

        return final_recommendations[:10]


'''import pickle
import numpy as np
import pandas as pd
from app.services.constraints_service import apply_constraints
from app.services.data_service import get_user_history, get_all_item_ids


class RecSysEngine:
    def __init__(self):
        try:
            with open('data/collab_model_artifacts.pkl', 'rb') as f:
                artifacts = pickle.load(f)
            self.item_similarity_df = artifacts['item_similarity']
            print("INFO: Modèle (Item-Item Matrix) chargé avec succès.")
        except FileNotFoundError:
            self.item_similarity_df = None
            print("WARNING: Le scoring sera désactivé.")
        except Exception as e:
            self.item_similarity_df = None
            print(f"ERREUR: {e}")

        self.all_system_items = get_all_item_ids()
        if not self.all_system_items:
            print("ERREUUR: Impossible de charger la liste des items depuis data_service.")

    def _score_content(self, context: dict, item_id: int) -> float:
        if item_id in context.get('preferences', []):
            return 0.7
        if context.get('age', 25) > 40 and item_id == 101:
            return 0.5
        return np.random.rand() * 0.1

    def _score_collaborative(self, user_history: dict) -> dict:
        scores = {}
        if not user_history or self.item_similarity_df is None:
            return {}
        rated_items = {k: v for k, v in user_history.items() if v >= 4}

        for item_id, rating in rated_items.items():
            if item_id in self.item_similarity_df.index:
                similar_items = self.item_similarity_df[item_id]
                for sim_item, similarity in similar_items.items():
                    if sim_item != item_id:
                        score = similarity * rating
                        scores[sim_item] = scores.get(sim_item, 0) + score
        return scores

    def generate_hybrid_recommendations(self, user_context: dict) -> list:
        user_id = user_context['id']
        user_history = get_user_history(user_id)

        all_item_ids = self.all_system_items

        collab_scores = self._score_collaborative(user_history)
        hybrid_scores = {}
        for item_id in all_item_ids:
            S_collab = collab_scores.get(item_id, 0)
            S_content = self._score_content(user_context, item_id)
            w1, w2 = 0.6, 0.4

            S_final = (w1 * S_content) + (w2 * S_collab)
            if S_final > 0:
                hybrid_scores[item_id] = S_final

        raw_recommendations = [{"item_id": k, "score": v} for k, v in hybrid_scores.items()]
        raw_recommendations.sort(key=lambda x: x['score'], reverse=True)
        final_recommendations = apply_constraints(raw_recommendations, user_context)

        return final_recommendations[:10]'''