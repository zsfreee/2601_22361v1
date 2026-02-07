from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional

class Verdict(Enum):
    SUPPORTED = "supported"
    REFUTED = "refuted"
    NOT_ENOUGH_INFO = "not_enough_info"

@dataclass
class KnowledgeTriplet:
    """Тройка знаний: Субъект, Отношение, Объект + Атрибуты."""
    subject: str
    relation: str
    object: str
    attributions: Optional[str] = None  # vulture: ignore

@dataclass
class StructuredClaim:
    """Структурированное представление утверждения."""
    original_text: str
    entities: List[str]  # Атомарные сущности (субъекты и объекты)
    triplets: List[KnowledgeTriplet]
    topic_keywords: List[str]

@dataclass
class EvidenceItem:
    """Единица доказательства с метаданными."""
    content: str
    source: str  # "wikipedia", "google_search", "google_scholar"
    query: str
    timestamp: datetime = field(default_factory=datetime.now)
    relevance_score: float = 1.0

@dataclass
class MemoryStats:
    """Статистика использования памяти."""
    total_recalls: int = 0
    total_stores: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    
    @property
    def hit_rate(self) -> float:
        total = self.cache_hits + self.cache_misses
        return self.cache_hits / total if total > 0 else 0.0
    
    @property
    def searches_saved(self) -> int:  # vulture: ignore
        return self.cache_hits

@dataclass
class ReActStep:
    """Шаг в траектории ReAct."""
    thought: str
    action: str
    observation: str

@dataclass
class VerificationResult:
    """Результат проверки утверждения."""
    claim: str
    verdict: Verdict
    evidence_from_memory: int
    evidence_from_search: int
    reasoning: str
    entities_checked: List[str]
    react_trajectory: List[ReActStep]
