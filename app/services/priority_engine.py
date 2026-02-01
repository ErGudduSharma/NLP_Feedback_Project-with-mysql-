class PriorityEngine:
    def decide(self, sentiment: str, issue: str, text: str) -> str:

        complaint_keywords = [
            "deducted", "locked", "not working",
            "unable", "refund", "error", "failed"
        ]

        # 🔥 Business override
        if any(word in text for word in complaint_keywords):
            if issue in ["PAYMENT", "ACCESS"]:
                return "HIGH"

        # Normal ML-based logic
        if sentiment == "NEGATIVE" and issue in ["PAYMENT", "ACCESS"]:
            return "HIGH"
        if sentiment == "NEGATIVE":
            return "MEDIUM"
        if sentiment == "NEUTRAL":
            return "MEDIUM"
        return "LOW"

    def recommend_action(self, priority: str) -> str:
        if priority == "HIGH":
            return "Immediate support intervention"
        if priority == "MEDIUM":
            return "Review and follow-up"
        return "No action required"
