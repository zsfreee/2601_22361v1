import os
import re
import json
from typing import List, Optional
from openai import OpenAI
from ..models import StructuredClaim, KnowledgeTriplet

class DecomposerAgent:
    def __init__(self, api_key: Optional[str] = None):
        self.client = OpenAI(api_key=api_key) if api_key else None

    def decompose(self, claim: str) -> StructuredClaim:
        """
        Разложение утверждения на сущности и тройки знаний.
        Использует OpenAI если доступен, иначе regex-фоллбек.
        """
        if self.client:
            try:
                return self._decompose_with_llm(claim)
            except Exception as e:
                print(f"Error using LLM for decomposition: {e}")
                return self._decompose_with_regex(claim)
        else:
            return self._decompose_with_regex(claim)

    def _decompose_with_llm(self, claim: str) -> StructuredClaim:
        """Использование LLM для извлечения структуры."""
        prompt = f"""
        Analyze the following claim and extract structured knowledge.
        Claim: "{claim}"
        
        Return a JSON object with:
        - "entities": list of strings (atomic subjects/objects)
        - "triplets": list of objects {{ "subject": str, "relation": str, "object": str, "attributions": str|null }}
        - "topic_keywords": list of strings (1-3 keywords like "Biography", "Science")
        
        JSON:
        """
        
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        
        data = json.loads(response.choices[0].message.content)
        
        triplets = [
            KnowledgeTriplet(
                subject=t["subject"],
                relation=t["relation"],
                object=t["object"],
                attributions=t.get("attributions")
            )
            for t in data["triplets"]
        ]
        
        return StructuredClaim(
            original_text=claim,
            entities=data["entities"],
            triplets=triplets,
            topic_keywords=data["topic_keywords"]
        )

    def _decompose_with_regex(self, claim: str) -> StructuredClaim:
        """Фоллбек логика на основе regex (упрощенная)."""
        words = claim.split()
        entities = []
        
        # Простая эвристика: слова с большой буквы
        for word in words:
            clean_word = re.sub(r'[^\w\s]', '', word)
            if clean_word and clean_word[0].isupper() and len(clean_word) > 1:
                entities.append(clean_word)
                
        # Года
        years = re.findall(r'\b(1[89]\d{2}|20[0-2]\d)\b', claim)
        entities.extend(years)
        
        # Удаление дубликатов
        unique_entities = list(set(entities))
        
        # Простые тройки (заглушка)
        triplets = []
        if len(unique_entities) >= 2:
             triplets.append(KnowledgeTriplet(
                 subject=unique_entities[0],
                 relation="related_to",
                 object=unique_entities[1]
             ))
             
        return StructuredClaim(
            original_text=claim,
            entities=unique_entities,
            triplets=triplets,
            topic_keywords=["General"]
        )
