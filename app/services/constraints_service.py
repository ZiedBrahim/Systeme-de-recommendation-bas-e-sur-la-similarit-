from app.services.data_service import get_full_item_data
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def apply_constraints(raw_recommendations: list, user_context: dict, max_results: int = 10) -> list:
    final_list = []

    user_id = user_context.get('id', 'Inconnu')
    user_allergies = [a.lower() for a in user_context.get('allergies', []) if isinstance(a, str)]

    for item in raw_recommendations:
        item_id = item.get('item_id')

        if len(final_list) >= max_results:
            break
        if item_id is None:
            logger.warning(
                f"Recommandation ignorée pour l'utilisateur {user_id}: Item ID manquant dans la liste brute.")
            continue

        item_data = get_full_item_data(item_id)

        if not item_data:
            logger.error(
                f"FATAL DATA ERROR: Item {item_id} (score {item.get('score', '?')}) n'est pas trouvé dans le catalogue pour U{user_id}. Ignoré.")
            continue

        item_stock = item_data.get('stock', 0)
        if not isinstance(item_stock, (int, float)) or item_stock <= 0:
            logger.info(f"Filtre U{user_id}: Item {item_id} exclu, Stock épuisé ({item_stock}).")
            continue

        item_allergene = item_data.get('allergene', 'aucun').lower()
        if item_allergene != 'aucun' and item_allergene in user_allergies:
            logger.info(f"Filtre U{user_id}: Item {item_id} exclu, Allergie critique ({item_allergene}).")
            continue
        final_list.append(item)
    return final_list


'''from app.services.data_service import get_full_item_data


def apply_constraints(raw_recommendations: list, user_context: dict) -> list:
    final_list = []

    user_allergies = user_context.get('allergies', [])
    for item in raw_recommendations:
        item_id = item['item_id']
        item_data = get_full_item_data(item_id)

        if not item_data:
            continue

        if item_data.get('stock', 0) <= 0:
            continue

        item_allergene = item_data.get('allergene', 'aucun')
        if item_allergene != 'aucun' and item_allergene in user_allergies:
            print(f"DEBUG: Item {item_id} exclu : Contient {item_allergene}")
            continue

        final_list.append(item)

    return final_list'''