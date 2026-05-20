# Routers package
from app.routers.wiki import router as wiki_router
from app.routers.ask import router as ask_router
from app.routers.sources import router as sources_router
from app.routers.career import router as career_router

__all__ = ['wiki_router', 'ask_router', 'sources_router', 'career_router']
