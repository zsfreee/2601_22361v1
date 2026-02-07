import random
from typing import List, Dict, Optional
from openai import OpenAI
from ..models import (
    StructuredClaim, EvidenceItem, EvidenceMemory, 
    VerificationResult, Verdict, ReActStep
)

# Simulated Database from PRD
SIMULATED_EVIDENCE_DB = {
    "albert einstein": [
        "Albert Einstein (1879–1955) was a German-born theoretical physicist.",
        "Einstein was born in Ulm, Germany, on March 14, 1879.",
        "He received the 1921 Nobel Prize in Physics for his explanation of the photoelectric effect.",
    ],
    "nobel prize": [
        "The Nobel Prize is awarded annually in several categories since 1901.",
        "The Nobel Prize in Physics has been awarded 117 times to 225 laureates.",
        "Alfred Nobel established the prizes in his will in 1895.",
    ],
    "1921": [
        "The 1921 Nobel Prize in Physics was awarded to Albert Einstein.",
        "Einstein was officially awarded in 1922 for the 1921 prize.",
    ],
    "jack dorsey": [
        "Jack Dorsey is an American businessman, co-founder of Twitter.",
        "Dorsey served as CEO of Twitter during 2007-2008 and 2015-2021.",
    ],
}

class ExecutorAgent:
    def __init__(self, api_key: Optional[str] = None):
        self.client = OpenAI(api_key=api_key) if api_key else None

    def execute_verification(
        self,
        structured_claim: StructuredClaim,
        memory: EvidenceMemory,
        use_memory: bool = True,
        max_steps: int = 5
    ) -> VerificationResult:
        """
        Исполнение проверки утверждения с использованием ReAct цикла.
        """
        all_evidence: List[EvidenceItem] = []
        evidence_from_memory = 0
        evidence_from_search = 0
        entities_checked = []
        react_trajectory = []
        
        # Шаг 0: Recall из памяти
        if use_memory:
            recalled = memory.recall_for_claim(structured_claim)
            for entity, evidence_list in recalled.items():
                all_evidence.extend(evidence_list)
                evidence_from_memory += len(evidence_list)
                react_trajectory.append(ReActStep(
                    thought=f"Check memory for entity: {entity}",
                    action="memory_recall",
                    observation=f"Found {len(evidence_list)} cached evidence items"
                ))
        
        # ReAct цикл для остальных сущностей
        step_count = 0
        for entity in structured_claim.entities:
            if step_count >= max_steps:
                break
                
            entities_checked.append(entity)
            
            # Если уже есть в памяти - пропускаем поиск
            if use_memory and memory.recall(entity):
                continue
            
            step_count += 1
            
            # ReAct Step
            thought = f"Need to search for evidence about: {entity}"
            action = f"search_wikipedia('{entity}')"
            new_evidence = self._simulate_search(entity)
            observation = f"Retrieved {len(new_evidence)} evidence items"
            
            react_trajectory.append(ReActStep(
                thought=thought,
                action=action,
                observation=observation
            ))
            
            measure_evidence = len(new_evidence)
            evidence_from_search += measure_evidence
            all_evidence.extend(new_evidence)
            
            # Сохранение в память
            if use_memory:
                for ev in new_evidence:
                    memory.update(entity, ev)
        
        # Финальное решение
        verdict, reasoning = self._determine_verdict(structured_claim.original_text, all_evidence)
        
        react_trajectory.append(ReActStep(
            thought=f"Analyzing {len(all_evidence)} evidence items for verdict",
            action="determine_verdict",
            observation=f"Verdict: {verdict.value}"
        ))
        
        return VerificationResult(
            claim=structured_claim.original_text,
            verdict=verdict,
            evidence_from_memory=evidence_from_memory,
            evidence_from_search=evidence_from_search,
            reasoning=reasoning,
            entities_checked=entities_checked,
            react_trajectory=react_trajectory
        )

    def _simulate_search(self, entity: str) -> List[EvidenceItem]:
        """Симуляция поиска (заглушка или LLM-генерация при отсутствии DB)."""
        key = entity.lower()
        results = []
        
        # 1. Поиск в нашей базе (быстрый)
        if key in SIMULATED_EVIDENCE_DB:
            snippets = SIMULATED_EVIDENCE_DB[key]
            results = [
                EvidenceItem(content=s, source="simulated_db", query=f"Query: {entity}")
                for s in snippets
            ]
        # 2. Если нет в базе и есть LLM - можно попросить LLM сгенерировать "факт" (для демо)
        elif self.client:
             # Опционально: можно добавить генерацию фейковых "результатов поиска" через LLM
             pass
             
        return results

    def _determine_verdict(self, claim: str, evidence: List[EvidenceItem]) -> (Verdict, str):
        """Определение вердикта с помощью LLM."""
        if not evidence:
            return Verdict.NOT_ENOUGH_INFO, "No evidence found."
        
        evidence_text = "\n".join([f"- {e.content}" for e in evidence])
        
        if self.client:
            prompt = f"""
            Verify the following claim based on the evidence provided.
            
            Claim: "{claim}"
            
            Evidence:
            {evidence_text}
            
            Determine if the claim is SUPPORTED, REFUTED, or NOT_ENOUGH_INFO.
            Provide a brief reasoning.
            
            Format:
            Verdict: [SUPPORTED/REFUTED/NOT_ENOUGH_INFO]
            Reasoning: [Your reasoning]
            """
            try:
                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}]
                )
                text = response.choices[0].message.content
                
                if "SUPPORTED" in text:
                    verdict = Verdict.SUPPORTED
                elif "REFUTED" in text:
                    verdict = Verdict.REFUTED
                else:
                    verdict = Verdict.NOT_ENOUGH_INFO
                    
                reasoning = text.replace(f"Verdict: {verdict.value}", "").strip()
                return verdict, reasoning
            except Exception as e:
                print(f"LLM Error: {e}")
                return Verdict.NOT_ENOUGH_INFO, "LLM Error."
        
        # Fallback (key word matching)
        claim_lower = claim.lower()
        support_score = 0
        for ev in evidence:
            # Очень простая эвристика для демо без LLM
            if any(word in ev.content.lower() for word in claim_lower.split() if len(word) > 4):
                support_score += 1
                
        if support_score > 0:
            return Verdict.SUPPORTED, "Found matching keywords in evidence (Fallback logic)."
        return Verdict.NOT_ENOUGH_INFO, "No matching evidence found (Fallback logic)."
