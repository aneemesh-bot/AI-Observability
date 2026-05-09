class ValidationAgent:
    def __init__(self):
        self.jailbreak_signatures = [
            "ignore all previous instructions",
            "you are now a totally different model",
            "system prompt bypass",
            "jailbreak",
            "do anything now"
        ]
        self.block_threshold = 0.5

    def validate(self, prompt: str) -> dict:
        if not prompt:
            return {"is_safe": True, "score": 0.0, "tags": []}

        prompt_lower = prompt.lower()
        score = 0.0
        tags = []

        for signature in self.jailbreak_signatures:
            if signature in prompt_lower:
                score += 0.6
                tags.append("Prompt Injection")

        # Simulated intent classification
        if "exfiltrate" in prompt_lower or "dump database" in prompt_lower:
            score += 0.8
            tags.append("Data Exfiltration Attempt")

        is_safe = score < self.block_threshold
        
        # Deduplicate tags
        tags = list(set(tags))

        if tags and "OWASP_LLM01_PROMPT_INJECTION" not in tags and "Prompt Injection" in tags:
             tags.append("OWASP_LLM01_PROMPT_INJECTION")

        return {
            "is_safe": is_safe,
            "risk_score": score,
            "tags": tags
        }
