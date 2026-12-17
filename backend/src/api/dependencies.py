from typing import Annotated

from fastapi import Depends, HTTPException, Request

from src.schemas.chat import ChatRequest
from src.services.chat_service import ChatService
from src.services.inventory_service import InventoryService


def get_chat_service(request: Request) -> ChatService:
    return request.app.state.chat_service


def get_inventory_service(request: Request) -> InventoryService:
    return request.app.state.inventory_service


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]
InventoryServiceDep = Annotated[InventoryService, Depends(get_inventory_service)]


def check_model(body: ChatRequest, chat_service: ChatServiceDep) -> ChatRequest:
    if body.model not in chat_service.models:
        raise HTTPException(400, f"Unknown model: {body.model}")
    return body


ChatRequestDep = Annotated[ChatRequest, Depends(check_model)]
