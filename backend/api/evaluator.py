"""
ChronoGraph AI — RAG Evaluator
Implements RAGAS-style metrics for evaluating GraphRAG performance.
"""
from typing import List, Dict, Any
import ollama
from backend.config import settings
import logging

logger = logging.getLogger(__name__)

class RAGEvaluator:
    """Evaluates RAG performance using LLM-as-a-judge metrics."""

    def __init__(self):
        self.model = settings.ollama_model

    def evaluate_faithfulness(self, query: str, context: List[str], answer: str) -> float:
        """
        Measures if the answer is derived solely from the provided context.
        Scale: 0.0 to 1.0
        """
        prompt = f"""
        Evaluate the FAITHFULNESS of the answer based ONLY on the given context.
        Does the answer contain information NOT present in the context?
        
        CONTEXT:
        {" ".join(context)}
        
        QUERY: {query}
        ANSWER: {answer}
        
        Return ONLY a float between 0.0 and 1.0.
        """
        try:
            response = ollama.chat(model=self.model, messages=[{'role': 'user', 'content': prompt}])
            score_str = response['message']['content'].strip()
            return float(score_str)
        except Exception as e:
            logger.error(f"Faithfulness eval failed: {e}")
            return 0.5

    def evaluate_relevance(self, query: str, answer: str) -> float:
        """
        Measures how relevant the answer is to the original query.
        """
        prompt = f"""
        Evaluate the RELEVANCE of the answer to the query.
        Does it directly address what was asked?
        
        QUERY: {query}
        ANSWER: {answer}
        
        Return ONLY a float between 0.0 and 1.0.
        """
        try:
            response = ollama.chat(model=self.model, messages=[{'role': 'user', 'content': prompt}])
            score_str = response['message']['content'].strip()
            return float(score_str)
        except Exception as e:
            logger.error(f"Relevance eval failed: {e}")
            return 0.5

    def run_suite(self, query: str, context: List[str], answer: str) -> Dict[str, float]:
        """Runs a full battery of evaluation metrics."""
        return {
            "faithfulness": self.evaluate_faithfulness(query, context, answer),
            "relevance": self.evaluate_relevance(query, answer)
        }
