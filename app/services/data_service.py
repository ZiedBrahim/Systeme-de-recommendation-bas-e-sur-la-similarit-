import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_PATH = BASE_DIR / 'data'

USERS_DF = None
ITEMS_DF = None
HISTORY_DF = None

def add_new_user(user_data: dict) -> int | None:
    global USERS_DF

    if USERS_DF is None:
        print("Impossible d'ajouter un utilisateur.")
        return None
    try:
        new_id = int(USERS_DF.index.max()) + 1
    except Exception:
        new_id = 1

    new_user_row = {
        'age': user_data['age'],
        'allergies': [a.strip() for a in user_data['allergies'].split(',') if
                      a.strip().lower() != 'aucun' and a.strip()],
        'preferences': [int(p.strip()) for p in user_data['preferences'].split(',') if p.strip().isdigit()],
    }

    new_row_series = pd.Series(new_user_row, name=new_id)
    USERS_DF = pd.concat([USERS_DF, new_row_series.to_frame().T])
    USERS_DF.index = USERS_DF.index.astype(int)
    USERS_DF.index.name = 'user_id'
    return int(new_id)

def load_data():
    global USERS_DF, ITEMS_DF, HISTORY_DF
    try:
        USERS_DF = pd.read_csv(DATA_PATH / 'users.csv').set_index('user_id')
        USERS_DF['allergies'] = USERS_DF['allergies'].apply(
            lambda x: [item.strip() for item in str(x).split(',') if
                       str(x).strip().lower() != 'aucun' and str(x).strip() != '']
        )
        USERS_DF['preferences'] = USERS_DF['preferences'].apply(
            lambda x: [int(item.strip()) for item in str(x).split(',') if item.strip().isdigit()]
        )
        ITEMS_DF = pd.read_csv(DATA_PATH / 'items.csv').set_index('item_id')
        HISTORY_DF = pd.read_csv(DATA_PATH / 'interactions.csv')

    except FileNotFoundError as e:
        print(f"ERREUR: Fichier de données manquant: {e}")
        USERS_DF = pd.DataFrame(columns=['age', 'allergies', 'preferences'])
        USERS_DF.index.name = 'user_id'
        ITEMS_DF = pd.DataFrame(columns=['name', 'type', 'allergene', 'stock'])
        ITEMS_DF.index.name = 'item_id'
        HISTORY_DF = pd.DataFrame(columns=['user_id', 'item_id', 'rating'])


load_data()


def get_user_data(user_id: int) -> dict:
    if USERS_DF is None or user_id not in USERS_DF.index:
        return {}
    user_data = USERS_DF.loc[user_id].to_dict()
    user_data['id'] = user_id
    return user_data


def get_item_data(item_id: int) -> dict:
    if ITEMS_DF is None or item_id not in ITEMS_DF.index:
        return {}
    return ITEMS_DF.loc[item_id].to_dict()


def get_full_item_data(item_id: int) -> dict:
    return get_item_data(item_id)


def get_user_history(user_id: int) -> dict:
    if HISTORY_DF is None:
        return {}
    user_interactions = HISTORY_DF[HISTORY_DF['user_id'] == user_id]
    if user_interactions.empty:
        return {}
    return pd.Series(user_interactions.rating.values, index=user_interactions.item_id).to_dict()

def get_all_item_ids() -> list:
    if ITEMS_DF is not None:
        return ITEMS_DF.index.tolist()
    return []

def get_all_user_ids() -> list:
    global USERS_DF
    if USERS_DF is not None:
        return USERS_DF.index.tolist()
    return []
