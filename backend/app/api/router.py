from fastapi import APIRouter

from app.api.routes import audit, domains, health, rules, runs, scorecard

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(domains.router, prefix="/domains", tags=["domains"])
api_router.include_router(rules.router, prefix="/rules", tags=["rules"])
api_router.include_router(runs.router, prefix="/runs", tags=["runs"])
api_router.include_router(scorecard.router, prefix="/scorecard", tags=["scorecard"])
api_router.include_router(audit.router, prefix="/audit", tags=["audit"])
