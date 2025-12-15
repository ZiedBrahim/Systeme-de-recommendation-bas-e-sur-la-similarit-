from fastapi import APIRouter, HTTPException
from app.services.recsys_engine import RecSysEngine
from app.services.data_service import get_user_data, add_new_user, get_all_user_ids
from pydantic import BaseModel

router = APIRouter()
recsys_engine = RecSysEngine()

class NewUserRequest(BaseModel):
    age: int
    allergies: str
    preferences: str


@router.post("/users", response_model=dict, summary="Ajouter un nouvel utilisateur")
async def create_new_user(user_data: NewUserRequest):
    new_user_id = add_new_user(user_data.dict())

    if not new_user_id:
        raise HTTPException(status_code=500, detail="Impossible de créer l'utilisateur.")
    return {"user_id": int(new_user_id)}

@router.get("/recommend/{user_id}", response_model=list, summary="Obtenir les recommandations")
async def get_recommendations(user_id: int):
    user_context = get_user_data(user_id)
    if not user_context:
        raise HTTPException(status_code=404, detail=f"Utilisateur {user_id} non trouvé")
    recommendations = recsys_engine.generate_hybrid_recommendations(user_context)
    return recommendations

@router.get("/users/all", response_model=list, summary="Obtenir la liste de tous les utilisateurs")
async def get_all_users():
    user_ids = get_all_user_ids()
    user_list = [
        {"id": uid, "name": f"Utilisateur {uid} (Age: {get_user_data(uid).get('age', '?')})"}
        for uid in user_ids
    ]
    return user_list