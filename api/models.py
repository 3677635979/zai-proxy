from typing import List, Optional, Union, Dict, Any
from pydantic import BaseModel, Field, field_validator


class Message(BaseModel):
    role: str = Field(..., description="The role of the message author (system, user, assistant)")
    content: Union[str, List[Dict[str, Any]]] = Field(..., description="Message content (text or multimodal)")
    name: Optional[str] = Field(None, description="Optional name for the message author")

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        allowed_roles = {"system", "user", "assistant", "function"}
        if v.lower() not in allowed_roles:
            raise ValueError(f"Role must be one of: {', '.join(allowed_roles)}")
        return v.lower()


class ChatRequest(BaseModel):
    model: str = Field(..., description="The model to use for completion")
    messages: List[Message] = Field(..., min_length=1, description="List of messages in the conversation")
    stream: Optional[bool] = Field(False, description="Whether to stream the response")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature (0-2)")
    top_p: Optional[float] = Field(0.9, ge=0.0, le=1.0, description="Nucleus sampling parameter")
    max_tokens: Optional[int] = Field(8192, ge=1, le=32000, description="Maximum tokens to generate")
    presence_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0, description="Presence penalty")
    frequency_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0, description="Frequency penalty")
    n: Optional[int] = Field(1, ge=1, le=10, description="Number of completions to generate")
    stop: Optional[Union[str, List[str]]] = Field(None, description="Stop sequences")
    user: Optional[str] = Field(None, description="Unique identifier for the end-user")

    @field_validator("messages")
    @classmethod
    def validate_messages(cls, v: List[Message]) -> List[Message]:
        if not v:
            raise ValueError("At least one message is required")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "model": "glm-4.6",
                "messages": [
                    {"role": "user", "content": "你好，请介绍一下你自己"}
                ],
                "stream": True,
                "temperature": 0.7,
                "max_tokens": 2048
            }
        }


class ModelInfo(BaseModel):
    id: str
    name: str
    object: str = "model"
    created: Optional[int] = None
    owned_by: Optional[str] = "zai"


class ErrorResponse(BaseModel):
    error: Dict[str, Any]
    message: str
    type: str = "error"
