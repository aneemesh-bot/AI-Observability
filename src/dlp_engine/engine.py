import re

class DLPEngine:
    def __init__(self):
        # Basic patterns for Credit Card and SSN
        self.patterns = {
            "PCI": re.compile(r'\b(?:\d[ -]*?){13,16}\b'),
            "SSN": re.compile(r'\b\d{3}-\d{2}-\d{4}\b'),
            "Email": re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        }

    def redact(self, text: str) -> tuple[str, list]:
        """Redacts sensitive information from text."""
        if not text:
            return text, []

        redacted_text = text
        detected_entities = []

        for category, pattern in self.patterns.items():
            matches = pattern.findall(redacted_text)
            if matches:
                detected_entities.append(category)
                redacted_text = pattern.sub(f'[REDACTED_{category}]', redacted_text)

        # Simulated semantic entity extraction
        if "merger" in redacted_text.lower() or "proprietary" in redacted_text.lower():
            detected_entities.append("Proprietary IP")
            redacted_text = re.sub(r'(?i)merger|proprietary', '[REDACTED_IP]', redacted_text)

        return redacted_text, list(set(detected_entities))
