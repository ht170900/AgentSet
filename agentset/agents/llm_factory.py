"""
LLM Factory
-----------
Returns a LangChain-compatible LLM object based on the chosen provider.
All providers used here have free tiers:

  - Gemini (Google AI Studio)  → https://aistudio.google.com  (most generous free tier)
  - Groq                       → https://console.groq.com     (very fast, free)
  - OpenAI                     → https://platform.openai.com  (needs paid after trial)
"""

from schemas.models import LLMProvider


def get_langchain_llm(provider: LLMProvider, api_key: str):
    """Returns a LangChain LLM instance for the given provider."""

    if provider == LLMProvider.gemini:
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",   # Free tier model
            google_api_key=api_key,
            temperature=0.3,
        )

    elif provider == LLMProvider.groq:
        from langchain_groq import ChatGroq
        return ChatGroq(
            model_name="llama3-8b-8192",   # Free on Groq
            groq_api_key=api_key,
            temperature=0.3,
        )

    elif provider == LLMProvider.openai:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model="gpt-3.5-turbo",
            openai_api_key=api_key,
            temperature=0.3,
        )

    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")


def get_autogen_llm_config(provider: LLMProvider, api_key: str) -> dict:
    """Returns AutoGen-compatible llm_config dict."""

    if provider == LLMProvider.gemini:
        # AutoGen uses OpenAI-compatible interface; Gemini via proxy
        return {
            "config_list": [
                {
                    "model": "gemini-1.5-flash",
                    "api_key": api_key,
                    "api_type": "google",
                }
            ],
            "temperature": 0.3,
        }

    elif provider == LLMProvider.groq:
        return {
            "config_list": [
                {
                    "model": "llama3-8b-8192",
                    "api_key": api_key,
                    "base_url": "https://api.groq.com/openai/v1",
                    "api_type": "openai",
                }
            ],
            "temperature": 0.3,
        }

    elif provider == LLMProvider.openai:
        return {
            "config_list": [
                {
                    "model": "gpt-3.5-turbo",
                    "api_key": api_key,
                }
            ],
            "temperature": 0.3,
        }

    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")


def get_llamaindex_llm(provider: LLMProvider, api_key: str):
    """Returns a LlamaIndex-compatible LLM instance."""

    if provider == LLMProvider.gemini:
        from llama_index.llms.gemini import Gemini
        return Gemini(api_key=api_key, model_name="models/gemini-1.5-flash")

    elif provider == LLMProvider.groq:
        from llama_index.llms.groq import Groq
        return Groq(model="llama3-8b-8192", api_key=api_key)

    elif provider == LLMProvider.openai:
        from llama_index.llms.openai import OpenAI
        return OpenAI(model="gpt-3.5-turbo", api_key=api_key)

    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")
