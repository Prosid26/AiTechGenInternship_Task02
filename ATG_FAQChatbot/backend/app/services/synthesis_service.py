"""
Provider-agnostic LLM synthesis service.

Supports: none (verbatim), openai, anthropic, azure_openai, custom
Default: LLM_PROVIDER=none returns verbatim top match with citations
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import  List, Optional, AsyncGenerator, Dict, Any
from enum import Enum

from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

from app.core.config import settings
from app.services.retrieval import RetrievalResult


class LLMProvider(str, Enum):
    """Supported LLM providers."""

    NONE = "none"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    AZURE_OPENAI = "azure_openai"
    CUSTOM = "custom"


@dataclass
class SynthesisResult:
    """Result from LLM synthesis."""

    content: str
    provider: LLMProvider
    model: str
    usage: Optional[Dict[str, Any]] = None
    citations: List[Dict[str, Any]] = None
    grounded: bool = True


class BaseLLMClient(ABC):
    """Abstract base class for LLM clients."""

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> SynthesisResult:
        """Generate a response."""
        pass

    @abstractmethod
    async def stream_generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> AsyncGenerator[str, None]:
        """Stream a response."""
        pass


class NoneClient(BaseLLMClient):
    """Client that returns verbatim responses (no LLM)."""

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> SynthesisResult:
        # This should not be called directly - handled by SynthesisService
        return SynthesisResult(
            content="No LLM provider configured",
            provider=LLMProvider.NONE,
            model="none",
        )

    async def stream_generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> AsyncGenerator[str, None]:
        yield "No LLM provider configured"


class OpenAIClient(BaseLLMClient):
    """OpenAI client implementation."""

    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> SynthesisResult:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return SynthesisResult(
            content=response.choices[0].message.content or "",
            provider=LLMProvider.OPENAI,
            model=self.model,
            usage=response.usage.model_dump() if response.usage else None,
        )

    async def stream_generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> AsyncGenerator[str, None]:
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


class AnthropicClient(BaseLLMClient):
    """Anthropic client implementation."""

    def __init__(self, api_key: str, model: str = "claude-3-haiku-20240307"):
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> SynthesisResult:
        response = await self.client.messages.create(
            model=self.model,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        content = ""
        if response.content:
            content = response.content[0].text if response.content[0].type == "text" else ""
        return SynthesisResult(
            content=content,
            provider=LLMProvider.ANTHROPIC,
            model=self.model,
            usage={
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            }
            if response.usage
            else None,
        )

    async def stream_generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> AsyncGenerator[str, None]:
        stream = await self.client.messages.create(
            model=self.model,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        async for chunk in stream:
            if chunk.type == "content_block_delta" and chunk.delta.type == "text_delta":
                yield chunk.delta.text


class AzureOpenAIClient(BaseLLMClient):
    """Azure OpenAI client implementation."""

    def __init__(
        self,
        endpoint: str,
        api_key: str,
        deployment: str,
        api_version: str = "2024-02-15-preview",
    ):
        self.client = AsyncOpenAI(
            api_key=api_key,
            azure_endpoint=endpoint,
            api_version=api_version,
        )
        self.deployment = deployment

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> SynthesisResult:
        response = await self.client.chat.completions.create(
            model=self.deployment,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return SynthesisResult(
            content=response.choices[0].message.content or "",
            provider=LLMProvider.AZURE_OPENAI,
            model=self.deployment,
            usage=response.usage.model_dump() if response.usage else None,
        )

    async def stream_generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> AsyncGenerator[str, None]:
        stream = await self.client.chat.completions.create(
            model=self.deployment,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


class CustomLLMClient(BaseLLMClient):
    """Custom LLM client for arbitrary OpenAI-compatible endpoints."""

    def __init__(self, endpoint: str, api_key: str, model: str = "custom"):
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=endpoint,
        )
        self.model = model

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> SynthesisResult:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return SynthesisResult(
            content=response.choices[0].message.content or "",
            provider=LLMProvider.CUSTOM,
            model=self.model,
            usage=response.usage.model_dump() if response.usage else None,
        )

    async def stream_generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> AsyncGenerator[str, None]:
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


class SynthesisService:
    """
    Provider-agnostic synthesis service.

    When LLM_PROVIDER=none: returns verbatim top match with citations
    When provider configured: synthesizes with strict citation grounding
    """

    def __init__(self):
        self._client: Optional[BaseLLMClient] = None
        self._provider: LLMProvider = LLMProvider.NONE
        self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize the LLM client based on configuration."""
        provider_str = settings.LLM_PROVIDER.lower()

        try:
            self._provider = LLMProvider(provider_str)
        except ValueError:
            self._provider = LLMProvider.NONE

        if self._provider == LLMProvider.NONE:
            self._client = NoneClient()
        elif self._provider == LLMProvider.OPENAI and settings.OPENAI_API_KEY:
            self._client = OpenAIClient(
                api_key=settings.OPENAI_API_KEY,
                model=settings.OPENAI_MODEL,
            )
        elif self._provider == LLMProvider.ANTHROPIC and settings.ANTHROPIC_API_KEY:
            self._client = AnthropicClient(
                api_key=settings.ANTHROPIC_API_KEY,
                model=settings.ANTHROPIC_MODEL,
            )
        elif (
            self._provider == LLMProvider.AZURE_OPENAI
            and settings.AZURE_OPENAI_ENDPOINT
            and settings.AZURE_OPENAI_API_KEY
        ):
            self._client = AzureOpenAIClient(
                endpoint=settings.AZURE_OPENAI_ENDPOINT,
                api_key=settings.AZURE_OPENAI_API_KEY,
                deployment=settings.AZURE_OPENAI_DEPLOYMENT or "gpt-4o-mini",
                api_version=settings.AZURE_OPENAI_API_VERSION,
            )
        elif (
            self._provider == LLMProvider.CUSTOM
            and settings.CUSTOM_LLM_ENDPOINT
            and settings.CUSTOM_LLM_API_KEY
        ):
            self._client = CustomLLMClient(
                endpoint=settings.CUSTOM_LLM_ENDPOINT,
                api_key=settings.CUSTOM_LLM_API_KEY,
                model=settings.CUSTOM_LLM_MODEL,
            )
        else:
            # Fallback to none if provider not properly configured
            self._provider = LLMProvider.NONE
            self._client = NoneClient()

    @property
    def provider(self) -> LLMProvider:
        """Get current provider."""
        return self._provider

    @property
    def is_configured(self) -> bool:
        """Check if LLM provider is configured (not none)."""
        return self._provider != LLMProvider.NONE

    def build_system_prompt(self, chatbot_name: str, chatbot_prompt: Optional[str] = None) -> str:
        """Build system prompt for the chatbot."""
        base_prompt = chatbot_prompt or f"""You are a helpful AI assistant for {chatbot_name}.
Answer questions based ONLY on the provided FAQ context.
If the answer is not in the context, say "I don't have information about that topic."
Always cite your sources using the format [Source: Title].
Be concise and helpful."""

        return base_prompt

    def build_user_prompt(
        self,
        question: str,
        context: List[RetrievalResult],
        conversation_history: List[Dict[str, str]] = None,
    ) -> str:
        """Build user prompt with context and history."""
        prompt_parts = []

        if conversation_history:
            prompt_parts.append("Conversation History:")
            for msg in conversation_history[-5:]:  # Last 5 messages
                role = "User" if msg["role"] == "user" else "Assistant"
                prompt_parts.append(f"{role}: {msg['content']}")
            prompt_parts.append("")

        prompt_parts.append("FAQ Context:")
        for i, ctx in enumerate(context, 1):
            prompt_parts.append(f"[Source {i}: {ctx.title}]")
            prompt_parts.append(ctx.content)
            prompt_parts.append("")

        prompt_parts.append(f"User Question: {question}")
        prompt_parts.append(
            "\nAnswer based on the FAQ context above. "
            "Cite sources as [Source: Title]. "
            "If the answer is not in the context, say you don't have that information."
        )

        return "\n".join(prompt_parts)

    def build_verbatim_response(
        self, context: List[RetrievalResult], question: str
    ) -> str:
        """Build verbatim response from top context (for LLM_PROVIDER=none)."""
        if not context:
            return "I don't have information about that topic."

        top = context[0]
        # Return the content directly with citation
        citation = f"[Source: {top.title}]"
        return f"{top.content}\n\n{citation}"

    async def generate(
        self,
        question: str,
        context: List[RetrievalResult],
        conversation_history: List[Dict[str, str]] = None,
        chatbot_name: str = "CiteFAQ",
        chatbot_prompt: Optional[str] = None,
    ) -> SynthesisResult:
        """
        Generate a response with citations.

        When LLM_PROVIDER=none: returns verbatim top match
        When provider configured: uses LLM with citation grounding
        """
        # If no LLM provider or no context, return verbatim
        if self._provider == LLMProvider.NONE or not context:
            content = self.build_verbatim_response(context, question)
            citations = self._format_citations(context)
            return SynthesisResult(
                content=content,
                provider=self._provider,
                model="none",
                citations=citations,
                grounded=bool(context),
            )

        # Build prompts
        system_prompt = self.build_system_prompt(chatbot_name, chatbot_prompt)
        user_prompt = self.build_user_prompt(question, context, conversation_history)

        # Generate with LLM
        result = await self._client.generate(system_prompt, user_prompt)

        # Add citations
        result.citations = self._format_citations(context)

        # Verify grounding
        result.grounded = self._verify_grounding(result.content, context)

        return result

    async def stream_generate(
        self,
        question: str,
        context: List[RetrievalResult],
        conversation_history: List[Dict[str, str]] = None,
        chatbot_name: str = "CiteFAQ",
        chatbot_prompt: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Stream a response with citations.

        When LLM_PROVIDER=none: yields verbatim response
        When provider configured: streams LLM response
        """
        if self._provider == LLMProvider.NONE or not context:
            content = self.build_verbatim_response(context, question)
            yield content
            return

        system_prompt = self.build_system_prompt(chatbot_name, chatbot_prompt)
        user_prompt = self.build_user_prompt(question, context, conversation_history)

        async for chunk in self._client.stream_generate(system_prompt, user_prompt):
            yield chunk

    def _format_citations(self, context: List[RetrievalResult]) -> List[Dict[str, Any]]:
        """Format citations for response."""
        citations = []
        for i, ctx in enumerate(context, 1):
            citations.append(
                {
                    "index": i,
                    "source_type": ctx.source_type,
                    "source_id": ctx.source_id,
                    "title": ctx.title,
                    "score": ctx.score,
                    "category": ctx.category,
                    "snippet": ctx.content[:200] + "..." if len(ctx.content) > 200 else ctx.content,
                }
            )
        return citations

    def _verify_grounding(self, answer: str, sources: List[RetrievalResult]) -> bool:
        """Verify that answer is grounded in sources."""
        if not sources:
            return False

        # Simple check: answer should contain key terms from sources
        source_text = " ".join([s.content for s in sources]).lower()
        answer_lower = answer.lower()

        # Check for at least some overlap
        import re
        answer_words = set(re.findall(r"\w+", answer_lower))
        source_words = set(re.findall(r"\w+", source_text))

        if not answer_words:
            return False

        overlap = len(answer_words & source_words) / len(answer_words)
        return overlap > 0.3  # At least 30% word overlap