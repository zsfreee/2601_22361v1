from typing import Dict, List, Optional
from .models import EvidenceItem, MemoryStats, StructuredClaim

class EvidenceMemory:
    """
    Модуль памяти доказательств (Key-Value Store).
    Ключи: нормализованные сущности.
    Значения: список найденных доказательств.
    """
    
    def __init__(self, max_entities: int = 1000):
        self._store: Dict[str, List[EvidenceItem]] = {}
        self.stats = MemoryStats()
        self._max_entities = max_entities
        self._access_order: List[str] = []
    
    def _normalize_key(self, entity: str) -> str:
        """Нормализация ключа сущности."""
        return entity.lower().strip()
    
    def _update_access_order(self, key: str) -> None:
        """Обновление порядка доступа для LRU."""
        if key in self._access_order:
            self._access_order.remove(key)
        self._access_order.append(key)
    
    def _evict_if_needed(self) -> None:
        """Удаление старых записей если память переполнена."""
        while len(self._store) >= self._max_entities and self._access_order:
            oldest_key = self._access_order.pop(0)
            if oldest_key in self._store:
                del self._store[oldest_key]
    
    def recall(self, entity: str) -> Optional[List[EvidenceItem]]:
        """
        Извлечение доказательств для сущности.
        """
        key = self._normalize_key(entity)
        self.stats.total_recalls += 1
        
        if key in self._store:
            self.stats.cache_hits += 1
            self._update_access_order(key)
            return self._store[key]
        else:
            self.stats.cache_misses += 1
            return None
    
    def update(self, entity: str, evidence: EvidenceItem) -> None:
        """
        Сохранение нового доказательства для сущности.
        """
        key = self._normalize_key(entity)
        self.stats.total_stores += 1
        
        if key not in self._store:
            self._evict_if_needed()
        
        if key not in self._store:
            self._store[key] = []
        
        # Избегаем дубликатов
        existing_contents = {e.content for e in self._store[key]}
        if evidence.content not in existing_contents:
            self._store[key].append(evidence)
        
        self._update_access_order(key)
    
    def recall_for_claim(self, structured_claim: StructuredClaim) -> Dict[str, List[EvidenceItem]]:
        """
        Извлечение всех имеющихся доказательств для всех сущностей утверждения.
        """
        recalled = {}
        for entity in structured_claim.entities:
            evidence = self.recall(entity)
            if evidence:
                recalled[entity] = evidence
        return recalled
    
    def get_all_entities(self) -> List[str]:
        return list(self._store.keys())

    def clear(self) -> None:
        """Очистка памяти."""
        self._store.clear()
        self._access_order.clear()
        self.stats = MemoryStats()
