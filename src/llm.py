from functools import lru_cache

from langchain.chat_models import init_chat_model

from src import config


@lru_cache
def get_llm():
    return init_chat_model(config.MODEL, temperature=0.2, max_retries=5)


def structured(schema, system: str, user: str) -> dict:
    """Call the LLM and return output that matches `schema`, as a plain dict."""
    model = get_llm().with_structured_output(schema)
    result = model.invoke([("system", system), ("human", user)])
    if result is None:
        raise ValueError(f"Model returned no valid {schema.__name__}")
    return result.model_dump()
