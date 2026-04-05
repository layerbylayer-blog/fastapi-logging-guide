import time
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID

from loguru import logger

from app.middleware.correlation_id import user_id_var


@dataclass
class QuestCompletionResult:
    quest_id: UUID
    xp_earned: int


class MockQuest:
    """Mock quest object for demo purposes."""
    def __init__(self, quest_id: UUID, user_id: UUID):
        self.id = quest_id
        self.user_id = user_id
        self.type = "combat"
        self.difficulty = "hard"
        self.reward_xp = 150
        self.status = "active"


class MockUser:
    """Mock user object for demo purposes."""
    def __init__(self, user_id: UUID):
        self.id = user_id
        self.total_xp = 1000


class MockQuestRepo:
    async def get(self, quest_id: UUID) -> Optional[MockQuest]:
        # Return mock quest for demo
        return MockQuest(quest_id, quest_id)  # same ID for simplicity

    async def update(self, quest_id: UUID, data: dict):
        pass


class MockUserRepo:
    async def get(self, user_id: UUID) -> Optional[MockUser]:
        return MockUser(user_id)

    async def update(self, user_id: UUID, data: dict):
        pass


class QuestService:
    """Quest service con logging strutturato completo."""

    def __init__(self, quest_repo=None, user_repo=None):
        self.quest_repo = quest_repo or MockQuestRepo()
        self.user_repo = user_repo or MockUserRepo()

    async def complete_quest(
        self,
        quest_id: UUID,
        user_id: UUID
    ) -> QuestCompletionResult:
        """Complete quest con logging completo."""

        start_time = time.time()

        # Set user context (available in all logs during this call)
        user_id_var.set(str(user_id))

        logger.info(
            "Starting quest completion",
            quest_id=str(quest_id),
            user_id=str(user_id)
        )

        try:
            # Fetch quest
            quest = await self.quest_repo.get(quest_id)

            if not quest:
                logger.warning(
                    "Quest not found",
                    quest_id=str(quest_id),
                    user_id=str(user_id)
                )
                raise ValueError("Quest not found")

            logger.debug(
                "Quest fetched",
                quest_id=str(quest_id),
                quest_type=quest.type,
                difficulty=quest.difficulty
            )

            # Validate user can complete (skip strict check in demo)
            # In real app: if quest.user_id != user_id: raise PermissionError

            # Calculate rewards
            xp_earned = self._calculate_xp(quest)

            logger.debug(
                "XP calculated",
                quest_id=str(quest_id),
                base_xp=quest.reward_xp,
                multiplier=1.5 if quest.difficulty == "hard" else 1.0,
                final_xp=xp_earned
            )

            # Update quest status
            await self.quest_repo.update(
                quest_id,
                {
                    "status": "completed",
                    "completed_at": datetime.now().isoformat(),
                    "xp_earned": xp_earned
                }
            )

            # Update user XP
            user = await self.user_repo.get(user_id)
            if user:
                await self.user_repo.update(
                    user_id,
                    {"total_xp": user.total_xp + xp_earned}
                )

            duration_ms = int((time.time() - start_time) * 1000)

            logger.info(
                "Quest completed successfully",
                quest_id=str(quest_id),
                user_id=str(user_id),
                quest_type=quest.type,
                difficulty=quest.difficulty,
                xp_earned=xp_earned,
                duration_ms=duration_ms
            )

            return QuestCompletionResult(
                quest_id=quest_id,
                xp_earned=xp_earned
            )

        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)

            logger.exception(
                "Quest completion failed",
                quest_id=str(quest_id),
                user_id=str(user_id),
                error_type=type(e).__name__,
                error_message=str(e),
                duration_ms=duration_ms
            )
            raise

    def _calculate_xp(self, quest) -> int:
        """Calculate XP with difficulty multiplier."""
        multipliers = {
            "easy": 1.0,
            "medium": 1.2,
            "hard": 1.5,
            "legendary": 2.0
        }
        multiplier = multipliers.get(quest.difficulty, 1.0)
        return int(quest.reward_xp * multiplier)
