from typing_extensions import TypedDict
from typing import List, Any
from langchain_core.messages import BaseMessage


class InputState(TypedDict):
    domain: str


class State(TypedDict):
    domain: str
    messages: BaseMessage
    data: List[Any]


class OutputState(TypedDict):
    messages: BaseMessage
    data: List[Any]