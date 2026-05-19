import logging

logger = logging.getLogger("autonomous_platform.reflection.confidence")

class ConfidenceEngine:
    def calculate_confidence(self, result: str, criteria: str = "") -> float:
        """Compute an analytical confidence score from 0.0 to 1.0 based on structural and failure signals."""
        logger.info("Reflection Confidence Engine processing outcome...")
        
        cleaned = result.strip()
        if not cleaned:
            return 0.0
        if len(cleaned) < 50:
            return 0.15
            
        score = 0.50
        # 1. Structural signals (Markdown headers, tables, code blocks indicate high-quality work)
        if "###" in cleaned or "##" in cleaned:
            score += 0.15
        if "|" in cleaned and "-" in cleaned:
            score += 0.10  # Markdown tables present
        if len(cleaned.split()) > 150:
            score += 0.15  # Substantial content
            
        # 2. Failure signal penalties
        lower_cleaned = cleaned.lower()
        if "error" in lower_cleaned or "failed" in lower_cleaned or "not found" in lower_cleaned:
            score -= 0.30
        if "unable to" in lower_cleaned or "could not" in lower_cleaned:
            score -= 0.15
            
        final_score = max(0.0, min(1.0, score))
        logger.info(f"Confidence score computed: {final_score:.2f}")
        return final_score

# Singleton global instance
confidence_engine = ConfidenceEngine()
