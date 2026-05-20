"""
Career router - handles career intelligence operations

Endpoints:
- POST /skills - Analyze skills from wiki evidence
- POST /opportunity-match - Match against opportunity
- POST /resume - Generate resume from evidence
"""
from fastapi import APIRouter

router = APIRouter()

@router.post("/skills")
async def analyze_skills() -> dict:
    """Analyze skills from wiki evidence."""
    # TODO: Implement career analysis
    return {'skills': []}

@router.post("/opportunity-match")
async def match_opportunity() -> dict:
    """Match against an opportunity."""
    # TODO: Implement
    return {'matches': [], 'gaps': []}

@router.post("/resume")
async def generate_resume() -> dict:
    """Generate resume from evidence."""
    # TODO: Implement
    return {'bullets': []}
