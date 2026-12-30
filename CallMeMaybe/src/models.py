from pydantic import BaseModel, Field
from typing import Literal

ParameterType = Literal["number", "integer", "string", "boolean"]

class ParameterSpec(BaseModel):
    type: ParameterType

class ReturnSpec(BaseModel):
    type: str

class FunctionDefinition(BaseModel):
    name: str = Field(min_length=1)
    description: str = ""
    parameters: dict[str, ParameterSpec]
    returns: ReturnSpec | None = None

class PromptItem(BaseModel):
    prompt: str

class FunctionCall(BaseModel):
    prompt: str
    name: str
    parameters: dict[str, str | bool | int | float]