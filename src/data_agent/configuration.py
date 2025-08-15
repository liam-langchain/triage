from typing import Optional
from dataclasses import dataclass
from langchain_core.runnables import RunnableConfig


@dataclass
class Configuration:
    model: str = "openai/gpt-4o-mini"
    data_prompt: str = "Search for data in domain: {domain}. Return a valid JSON object."
    
    @classmethod
    def from_runnable_config(cls, config: RunnableConfig) -> "Configuration":
        # Extract configuration from runnable config
        configurable = config.get("configurable", {})
        return cls(
            model=configurable.get("model", "openai/gpt-4o-mini"),
            data_prompt=configurable.get("data_prompt", "Search for data in domain: {domain}. Return a valid JSON object.")
        )