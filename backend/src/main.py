from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from openai import AsyncOpenAI
from tavily import AsyncTavilyClient

from src.agent.agent import build_agent, build_llm_model
from src.agent.tools import build_agent_tools
from src.api.routes import chat_router, inventory_router
from src.core.config import get_settings
from src.core.database import build_session_factory
from src.services.chat_service import ChatService
from src.services.image_service import ImageService
from src.services.inventory_service import InventoryService


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    openai = AsyncOpenAI(
        base_url=settings.litellm_base_url,
        api_key=settings.litellm_api_key.get_secret_value(),
    )
    tavily = AsyncTavilyClient(settings.tavily_api_key.get_secret_value())

    inventory_service = InventoryService(build_session_factory(settings.database_url))
    image_service = ImageService(openai, settings.image_model)
    tools = build_agent_tools(inventory_service, image_service, tavily)
    agents = {
        model: build_agent(build_llm_model(settings, model), tools)
        for model in settings.selectable_models
    }

    app.state.inventory_service = inventory_service
    app.state.chat_service = ChatService(agents)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="ChefGPT", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_settings().cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(chat_router)
    app.include_router(inventory_router)
    return app


app = create_app()
