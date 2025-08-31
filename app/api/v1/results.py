from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def list_results():
    return {"results": []}
