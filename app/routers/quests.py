from uuid import UUID

from fastapi import APIRouter, HTTPException
from loguru import logger

from app.middleware.correlation_id import user_id_var
from app.services.quest_service import QuestService

router = APIRouter(prefix="/quests", tags=["quests"])
quest_service = QuestService()


@router.post("/{quest_id}/complete")
async def complete_quest(quest_id: UUID, user_id: UUID):
    """Complete a quest with full logging context."""

    # Set user context for all logs in this request
    user_id_var.set(str(user_id))

    try:
        # Add context to Sentry if configured
        try:
            from sentry_sdk import set_tag, set_context
            set_tag("user_id", str(user_id))
            set_tag("quest_id", str(quest_id))
            set_context("quest", {"id": str(quest_id)})
        except ImportError:
            pass

        result = await quest_service.complete_quest(quest_id, user_id)
        return {
            "quest_id": str(result.quest_id),
            "xp_earned": result.xp_earned,
            "status": "completed"
        }
    except ValueError as e:
        raise HTTPException(404, str(e))
    except PermissionError as e:
        raise HTTPException(403, str(e))
    except Exception as e:
        logger.exception("Unexpected error in complete_quest endpoint")
        raise HTTPException(500, "Internal server error")


@router.get("/health")
async def health():
    logger.debug("Health check requested")
    return {"status": "ok"}
