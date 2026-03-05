import os
import litellm
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

# Define which exceptions should trigger a retry
RETRY_EXCEPTIONS = (
    litellm.exceptions.APIConnectionError,
    litellm.exceptions.APIError,
    litellm.exceptions.RateLimitError,
    litellm.exceptions.Timeout,
    litellm.exceptions.ServiceUnavailableError
)

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=2, min=2, max=60),
    retry=retry_if_exception_type(RETRY_EXCEPTIONS),
    reraise=True
)
def query_llm(model: str, prompt: str = None, messages: list = None, **kwargs):
    """
    Universal LLM query function using litellm to support multiple providers.
    Automatically retries on transient network and API errors.
    
    Args:
        model (str): Model identifier (e.g. 'ollama/llama3', 'gemini/gemini-2.5-flash', 'deepseek/deepseek-chat').
        prompt (str, optional): A single text prompt.
        messages (list, optional): A list of message dictionaries. Overrides prompt if provided.
        **kwargs: Additional generation parameters (e.g., temperature, max_tokens).
        
    Returns:
        str: The generated text response.
    """
    if messages is None:
        if prompt is None:
            raise ValueError("Either prompt or messages must be provided.")
        messages_to_send = [{"role": "user", "content": prompt}]
    else:
        messages_to_send = messages
        
    # Extract options dictionary if passed nested
    options = kwargs.pop("options", {})
    if options and isinstance(options, dict):
        if "temperature" in options:
            kwargs["temperature"] = options["temperature"]
        if "num_ctx" in options:
            kwargs["max_tokens"] = options["num_ctx"]
            
    # Remap num_ctx to max_tokens for litellm
    if "num_ctx" in kwargs:
        kwargs["max_tokens"] = kwargs.pop("num_ctx")

    try:
        response = litellm.completion(
            model=model,
            messages=messages_to_send,
            **kwargs
        )
        return response.choices[0].message.content
    except RETRY_EXCEPTIONS as e:
        print(f"Transient error querying model {model}, will retry: {e}")
        raise e
    except Exception as e:
        print(f"Mortal error querying model {model}: {e}")
        raise e
