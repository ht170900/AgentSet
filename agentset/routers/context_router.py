from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
from pydantic import BaseModel
from database import save_context, get_saved_contexts, get_autosave_context, delete_context
from routers.auth_router import get_current_user_id

router = APIRouter()

class ContextSaveRequest(BaseModel):
    name: str
    framework: str
    config: str  # JSON string
    result: Optional[str] = None  # JSON string

class AutosaveRequest(BaseModel):
    framework: str
    config: str  # JSON string
    result: Optional[str] = None  # JSON string

@router.post("/save")
def save(request: ContextSaveRequest, user_id: int = Depends(get_current_user_id)):
    context_id = save_context(
        user_id=user_id,
        name=request.name,
        framework=request.framework,
        config=request.config,
        result=request.result,
        is_autosave=0
    )
    return {"success": True, "id": context_id}

@router.post("/autosave")
def autosave(request: AutosaveRequest, user_id: int = Depends(get_current_user_id)):
    context_id = save_context(
        user_id=user_id,
        name=f"autosave_{request.framework}",
        framework=request.framework,
        config=request.config,
        result=request.result,
        is_autosave=1
    )
    return {"success": True, "id": context_id}

@router.get("/saved")
def get_saved(user_id: int = Depends(get_current_user_id)):
    contexts = get_saved_contexts(user_id)
    return {"success": True, "contexts": contexts}

@router.get("/autosave/{framework}")
def get_autosave(framework: str, user_id: int = Depends(get_current_user_id)):
    ctx = get_autosave_context(user_id, framework)
    if not ctx:
        return {"success": False, "context": None}
    return {"success": True, "context": ctx}

@router.delete("/delete/{context_id}")
def delete(context_id: int, user_id: int = Depends(get_current_user_id)):
    deleted = delete_context(user_id, context_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Saved context not found or not owned by user")
    return {"success": True}
