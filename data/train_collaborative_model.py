import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import pickle
from pathlib import Path

DATA_PATH = Path('.') / 'data'

try:
    df_interactions = pd.read_csv(DATA_PATH / 'interactions.csv')
    df_interactions = df_interactions[df_interactions['rating'] >= 4]

except FileNotFoundError:
    print(f"Erreur: Le fichier {DATA_PATH}/interactions.csv est introuvable.")
    exit()

user_item_matrix = df_interactions.pivot_table(
    index='user_id', columns='item_id', values='rating'
).fillna(0)

item_similarity_matrix = cosine_similarity(user_item_matrix.T)
item_similarity_df = pd.DataFrame(
    item_similarity_matrix,
    index=user_item_matrix.columns,
    columns=user_item_matrix.columns
)

artifacts = {
    'item_similarity': item_similarity_df,
    'item_list': user_item_matrix.columns.tolist()
}

with open(DATA_PATH / 'collab_model_artifacts.pkl', 'wb') as f:
    pickle.dump(artifacts, f)

print(f"Modèle (matrice de similarité) généré et sauvegardé dans {DATA_PATH}/collab_model_artifacts.pkl.")


'''import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import pickle

try:
    df_interactions = pd.read_csv('interactions.csv')
except FileNotFoundError:
    print("Erreur: Le fichier data/interactions.csv est introuvable. Veuillez le créer.")
    exit()

user_item_matrix = df_interactions.pivot_table(
    index='user_id', columns='item_id', values='rating'
).fillna(0)

item_similarity_matrix = cosine_similarity(user_item_matrix.T)
item_similarity_df = pd.DataFrame(
    item_similarity_matrix,
    index=user_item_matrix.columns,
    columns=user_item_matrix.columns
)

artifacts = {
    'item_similarity': item_similarity_df,
    'item_list': user_item_matrix.columns.tolist()
}

with open('collab_model_artifacts.pkl', 'wb') as f:
    pickle.dump(artifacts, f)

print("Modèle (matrice de similarité) généré et sauvegardé dans data/collab_model_artifacts.pkl.")'''