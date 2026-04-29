# Quick Reference Guide - Using the Design Pattern Architecture

## 1. Adding a New STT Provider (e.g., Google Cloud Speech)

### Step 1: Create a new adapter
```python
# q1/adapters/google_stt_adapter.py
from q1.adapters import BaseAdapter

class GoogleSTTAdapter(BaseAdapter):
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    async def transcribe(self, audio_path: str, language: str = "en", **kwargs) -> str:
        # Call Google Cloud Speech API
        pass
    
    async def health_check(self) -> bool:
        return bool(self.api_key)
```

### Step 2: Update factory
```python
# q1/factories/__init__.py
@staticmethod
def create_stt_adapter(provider: str = "smallest_ai") -> STTAdapter:
    if provider == "google":
        return GoogleSTTAdapter(api_key=GOOGLE_CLOUD_API_KEY)
    return STTAdapter(api_key=SMALLEST_AI_API_KEY)
```

### Step 3: Use in service
```python
# Now services automatically use the new adapter
audio_service = container.get_audio_service()
```

---

## 2. Adding a New Feature (e.g., Sentiment Analysis)

### Step 1: Create DTO for request/response
```python
# q1/dtos/sentiment_dto.py
from q1.dtos import BaseDTO

class SentimentRequest(BaseDTO):
    text: str
    language: str = "en"

class SentimentResponse(BaseDTO):
    text: str
    sentiment: str  # positive, negative, neutral
    score: float
```

### Step 2: Create service
```python
# q1/services/sentiment_service.py
class SentimentService:
    def __init__(self, llm_adapter: LLMAdapter):
        self.llm = llm_adapter
    
    async def analyze_sentiment(self, request: SentimentRequest) -> SentimentResponse:
        # Use LLM to analyze sentiment
        prompt = f"Analyze sentiment of: {request.text}"
        result = await self.llm.chat(prompt)
        
        return SentimentResponse(
            text=request.text,
            sentiment="positive",  # parse from result
            score=0.85
        )
```

### Step 3: Register in DI container
```python
# q1/di_container.py - in _initialize()
self._services["sentiment_service"] = SentimentService(
    llm_adapter=self._services["llm_adapter"]
)
```

### Step 4: Add route
```python
# q1/api.py
@app.post("/analyze/sentiment")
async def analyze_sentiment(body: SentimentRequest):
    service = container.get_service("sentiment_service")
    response = await service.analyze_sentiment(body)
    return JSONResponse(content=response.to_dict())
```

---

## 3. Writing Unit Tests

### Test a service with mocked adapter
```python
# q1/tests/test_text_service.py
import pytest
from unittest.mock import AsyncMock
from q1.services.text_service import TextService
from q1.adapters.llm_adapter import LLMAdapter
from q1.repositories.session_repository import SessionRepository
from q1.repositories.conversation_repository import ConversationRepository
from q1.dtos.text_dto import TextExtractionRequest

@pytest.mark.asyncio
async def test_text_service_extract():
    # Create mocks
    mock_llm = AsyncMock(spec=LLMAdapter)
    mock_llm.chat = AsyncMock(return_value={
        "final_answer": "Gold loans provide liquidity against gold jewelry",
        "route": "gold_loan",
        "understanding": "User asking about gold loans",
        "thinking_steps": ["Understand question", "Formulate answer"],
        "tokens_used": 42,
    })
    
    # Create service with mocks
    service = TextService(
        llm_adapter=mock_llm,
        session_repo=SessionRepository(),
        conversation_repo=ConversationRepository(),
    )
    
    # Test
    request = TextExtractionRequest(text="What is a gold loan?")
    response = await service.extract_text(request)
    
    # Assertions
    assert "Gold loans" in response.final_answer
    assert response.route == "gold_loan"
    mock_llm.chat.assert_called_once()
```

### Test adapter with mock external API
```python
# q1/tests/test_stt_adapter.py
import pytest
from unittest.mock import AsyncMock, patch
from q1.adapters.stt_adapter import STTAdapter

@pytest.mark.asyncio
async def test_stt_transcription():
    adapter = STTAdapter(api_key="test-key")
    
    with patch("q1.stt_client.transcribe_audio", new_callable=AsyncMock) as mock:
        mock.return_value = "transcribed text"
        
        result = await adapter.transcribe("/path/to/audio.wav")
        
        assert result == "transcribed text"
        mock.assert_called_once()
```

---

## 4. Adding Logging/Error Handling (Decorator Pattern)

### Create a logging decorator
```python
# q1/decorators/log_decorator.py
import functools
import logging
from typing import Callable, Any

logger = logging.getLogger(__name__)

def log_service_call(func: Callable) -> Callable:
    @functools.wraps(func)
    async def wrapper(*args, **kwargs) -> Any:
        logger.info(f"Calling {func.__name__} with args={args}, kwargs={kwargs}")
        try:
            result = await func(*args, **kwargs)
            logger.info(f"{func.__name__} succeeded")
            return result
        except Exception as e:
            logger.error(f"{func.__name__} failed: {e}", exc_info=True)
            raise
    return wrapper
```

### Use the decorator
```python
# q1/services/text_service.py
from q1.decorators.log_decorator import log_service_call

class TextService:
    @log_service_call
    async def extract_text(self, request: TextExtractionRequest):
        # Implementation...
        pass
```

---

## 5. Database Migration (Switch from SQL Server to PostgreSQL)

### Step 1: Create new repository implementation
```python
# q1/repositories/postgres_session_repository.py
from q1.repositories import BaseRepository
import asyncpg

class PostgresSessionRepository(BaseRepository):
    def __init__(self, connection_string: str):
        self.conn_string = connection_string
    
    async def create(self, chat_id: str):
        # PostgreSQL implementation
        pass
    
    # ... implement other methods
```

### Step 2: Update factory/DI
```python
# q1/di_container.py
if DATABASE_TYPE == "postgres":
    self._services["session_repo"] = PostgresSessionRepository(...)
else:
    self._services["session_repo"] = SessionRepository()
```

**That's it!** Services don't need to change because they depend on the BaseRepository interface.

---

## 6. Configuration Management

### Add new configuration
```python
# q1/config.py
SENTIMENT_MODEL_PATH = os.environ.get(
    "SENTIMENT_MODEL_PATH", 
    "/path/to/sentiment-model"
)
```

### Use configuration
```python
from q1.config import SENTIMENT_MODEL_PATH

sentiment_model = load_model(SENTIMENT_MODEL_PATH)
```

---

## 7. Adding a New Route

### Pattern: Request DTO → Service → Response DTO

```python
# q1/api.py
from q1.dtos.your_dto import YourRequest, YourResponse

@app.post("/your/endpoint")
async def your_endpoint(body: YourRequest):
    """Documentation"""
    try:
        service = container.get_service("your_service")
        response = await service.your_method(body)
        return JSONResponse(content=response.to_dict())
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
```

---

## 8. Service Composition

### Use multiple repositories/adapters in one service
```python
class AdvancedService:
    def __init__(
        self,
        stt_adapter: STTAdapter,
        tts_adapter: TTSAdapter,
        llm_adapter: LLMAdapter,
        session_repo: SessionRepository,
        conversation_repo: ConversationRepository,
    ):
        self.stt = stt_adapter
        self.tts = tts_adapter
        self.llm = llm_adapter
        self.session_repo = session_repo
        self.conversation_repo = conversation_repo
    
    async def complex_operation(self, request):
        # Use all dependencies as needed
        # Adapters for external APIs
        # Repositories for persistence
        # Everything is mockable and testable
        pass
```

---

## 9. Error Handling Pattern

### Consistent error handling across services
```python
class BaseService:
    async def safe_call(self, adapter_method, *args, **kwargs):
        try:
            return await adapter_method(*args, **kwargs)
        except ValueError as e:
            logger.error(f"Validation error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            raise RuntimeError(f"Operation failed: {e}") from e
```

---

## 10. Using the DI Container in Different Contexts

### In API routes
```python
from q1.di_container import container

text_service = container.get_text_service()
```

### In CLI tools
```python
from q1.di_container import container

async def cli_main():
    audio_service = container.get_audio_service()
    response = await audio_service.extract_audio(request)
```

### In scripts
```python
from q1.di_container import container

session_repo = container.get_session_repo()
sessions = session_repo.list()
```

### In tests
```python
from q1.di_container import container

# Reset container for clean test state
container.reset()

# Or manually inject mocks
service = TextService(
    llm_adapter=mock_llm,
    session_repo=mock_session_repo,
    conversation_repo=mock_conversation_repo,
)
```

---

## Key Principles

1. **Depend on abstractions, not concretions**
   - Inject adapters, don't hardcode API calls
   - Inject repositories, don't hardcode queries

2. **Single Responsibility Principle**
   - Each class does one thing well
   - Services orchestrate, adapters wrap, repositories persist

3. **Open/Closed Principle**
   - Open for extension (add new adapters)
   - Closed for modification (existing code unchanged)

4. **Liskov Substitution Principle**
   - All adapters/repositories are interchangeable
   - Can swap implementations without breaking code

5. **Dependency Inversion Principle**
   - High-level modules depend on abstractions
   - Low-level modules depend on abstractions
   - Not the other way around

---

## Common Mistakes to Avoid

❌ **Don't**:
```python
# Hard-coding adapter creation
from q1.adapters.stt_adapter import STTAdapter
stt = STTAdapter(api_key)  # Tight coupling

# Mixing concerns
async def extract_audio():
    # STT call
    # DB operation
    # LLM call
    # TTS call
    # This should be in a service!
```

✅ **Do**:
```python
# Use DI container
from q1.di_container import container
stt = container.get_stt_adapter()  # Loose coupling

# Use service layer
audio_service = container.get_audio_service()
response = await audio_service.extract_audio(request)  # Clean separation
```

---

**You're ready to extend this architecture with confidence!** 🚀
