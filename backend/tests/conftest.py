import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.agent.agent import build_agent
from src.agent.tools import build_agent_tools
from src.api.routes import chat_router, inventory_router
from src.core.database import build_session_factory
from src.services.chat_service import ChatService
from src.services.inventory_service import InventoryService
from tests.fakes import FakeChatModel, FakeImageService, FakeTavily


@pytest.fixture
def inventory(tmp_path):
    return InventoryService(build_session_factory(f"sqlite:///{tmp_path}/test.db"))


@pytest.fixture
def images():
    return FakeImageService()


@pytest.fixture
def llm():
    return FakeChatModel(answers=[], received=[])


@pytest.fixture
def client(inventory, images, llm):
    tools = build_agent_tools(inventory, images, FakeTavily())
    app = FastAPI()
    app.include_router(chat_router)
    app.include_router(inventory_router)
    app.state.inventory_service = inventory
    app.state.chat_service = ChatService({"fake-model": build_agent(llm, tools)})
    return TestClient(app)
