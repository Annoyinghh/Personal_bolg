from .auth import router as auth_router
from .words import router as words_router
from .practice import router as practice_router
from .stats import router as stats_router
from .groups import router as groups_router

__all__ = ["auth_router", "words_router", "practice_router", "stats_router", "groups_router"]
