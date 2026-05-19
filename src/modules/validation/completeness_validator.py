import logging

logger = logging.getLogger("autonomous_platform.validation.completeness")

class CompletenessValidator:
    def validate_completeness(self, text: str, requirements: str) -> bool:
        """Cross-reference original requirements keywords against research output text."""
        logger.info("Running completeness keyword validation...")
        
        lower_text = text.lower()
        lower_reqs = requirements.lower()
        
        # Define core standard domain keywords
        domain_keywords = [
            "pricing", "cost", "benchmark", "rate", 
            "security", "risk", "startup", "cybersecurity"
        ]
        
        for kw in domain_keywords:
            # If the requirement asked for the topic but it is absent from the result
            if kw in lower_reqs and kw not in lower_text:
                logger.warning(f"Completeness check failed: Requirement keyword '{kw}' is missing in output.")
                return False
                
        logger.info("Completeness validation passed successfully.")
        return True

# Singleton global instance
completeness_validator = CompletenessValidator()
