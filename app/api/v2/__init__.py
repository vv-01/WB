from fastapi import APIRouter
from app.api.v2 import bulk_import, superpowers, ai_summaries, assessments

router = APIRouter(prefix="/api/v2", tags=["v2"])

router.include_router(bulk_import.router, prefix="/bulk-import", tags=["bulk-import"])
router.include_router(superpowers.router, prefix="/superpowers", tags=["superpowers"])
router.include_router(ai_summaries.router, prefix="/ai-summaries", tags=["ai-summaries"])
router.include_router(assessments.router, prefix="/assessments", tags=["assessments"])
