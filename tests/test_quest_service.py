import io
import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from loguru import logger

from app.services.quest_service import QuestService, MockQuestRepo, MockUserRepo, MockQuest


@pytest.fixture
def caplog_loguru():
    """Capture logs in tests using Loguru."""
    buffer = io.StringIO()
    handler_id = logger.add(buffer, format="{message}", level="DEBUG")
    yield buffer
    logger.remove(handler_id)


@pytest.fixture
def quest_service():
    return QuestService()


@pytest.mark.asyncio
async def test_complete_quest_success(quest_service, caplog_loguru):
    """Test successful quest completion logs correctly."""
    quest_id = uuid4()
    user_id = uuid4()

    result = await quest_service.complete_quest(quest_id, user_id)

    assert result.xp_earned > 0
    logs = caplog_loguru.getvalue()
    assert "Starting quest completion" in logs
    assert "Quest completed successfully" in logs


@pytest.mark.asyncio
async def test_complete_quest_xp_calculation(quest_service):
    """Test XP calculation with difficulty multiplier."""
    quest_id = uuid4()
    user_id = uuid4()

    result = await quest_service.complete_quest(quest_id, user_id)

    # MockQuest has difficulty "hard" and reward_xp 150
    # hard multiplier is 1.5, so 150 * 1.5 = 225
    assert result.xp_earned == 225


@pytest.mark.asyncio
async def test_complete_quest_not_found(caplog_loguru):
    """Test quest not found logs warning."""
    quest_repo = AsyncMock()
    quest_repo.get.return_value = None

    service = QuestService(quest_repo=quest_repo)

    quest_id = uuid4()
    user_id = uuid4()

    with pytest.raises(ValueError, match="Quest not found"):
        await service.complete_quest(quest_id, user_id)

    logs = caplog_loguru.getvalue()
    assert "Quest not found" in logs


@pytest.mark.asyncio
async def test_complete_quest_exception_logged(caplog_loguru):
    """Test that exceptions are logged with context."""
    quest_repo = AsyncMock()
    quest_repo.get.side_effect = RuntimeError("Database connection failed")

    service = QuestService(quest_repo=quest_repo)

    with pytest.raises(RuntimeError):
        await service.complete_quest(uuid4(), uuid4())

    logs = caplog_loguru.getvalue()
    assert "Quest completion failed" in logs


def test_calculate_xp_multipliers(quest_service):
    """Test XP multipliers for different difficulties."""
    quest = MockQuest(uuid4(), uuid4())

    quest.reward_xp = 100
    quest.difficulty = "easy"
    assert quest_service._calculate_xp(quest) == 100  # 1.0x

    quest.difficulty = "hard"
    assert quest_service._calculate_xp(quest) == 150  # 1.5x

    quest.difficulty = "legendary"
    assert quest_service._calculate_xp(quest) == 200  # 2.0x
