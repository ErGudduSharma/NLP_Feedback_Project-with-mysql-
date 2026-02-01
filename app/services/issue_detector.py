class IssueDetector:
    def detect(self, text: str) -> str:
        if "payment" in text or "refund" in text:
            return "PAYMENT"
        if "login" in text or "crash" in text or "error" in text:
            return "TECHNICAL"
        if "access" in text or "locked" in text:
            return "ACCESS"
        return "GENERAL"
