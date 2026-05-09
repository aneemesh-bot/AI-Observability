import uuid
from src.dlp_engine.engine import DLPEngine
from src.validation_agent.agent import ValidationAgent
from src.agency_controller.controller import AgencyController
from src.telemetry_crawler.crawler import TelemetryCrawler

class ProxyGateway:
    def __init__(self):
        self.dlp = DLPEngine()
        self.validator = ValidationAgent()
        self.agency = AgencyController()
        self.telemetry = TelemetryCrawler()

    def process_request(self, request: dict) -> dict:
        """
        request: {
            "user_identity": str,
            "prompt": str,
            "context": list, # for RAG
            "ai_asset": str,
            "endpoint_url": str,
            "ai_deployment_category": str,
            "requested_action": str
        }
        """
        user_identity = request.get("user_identity", "unknown")
        prompt = request.get("prompt", "")
        context = request.get("context", [])
        action = request.get("requested_action", None)
        event_id = f"req_{uuid.uuid4().hex[:8]}"

        # 1. PII Redaction
        sanitized_prompt, sensitive_entities = self.dlp.redact(prompt)
        dlp_applied = len(sensitive_entities) > 0

        # 2. Adversarial Validation
        validation_result = self.validator.validate(sanitized_prompt)
        
        # 3. Agency / RAG Validation
        if action:
            is_authorized = self.agency.validate_action(user_identity, action)
            if not is_authorized:
                validation_result["is_safe"] = False
                validation_result["tags"].append("Unauthorized Action")
                validation_result["risk_score"] += 1.0
        
        minimized_context = self.agency.minimize_context(user_identity, context)
        
        # Determine overall action
        is_safe = validation_result["is_safe"]
        action_taken = "Blocked" if not is_safe else "Allowed"
        
        risk_severity = "Low"
        if validation_result["risk_score"] > 0.8:
            risk_severity = "Critical"
        elif validation_result["risk_score"] > 0.4:
            risk_severity = "High"
        elif validation_result["risk_score"] > 0:
            risk_severity = "Medium"

        # Log event
        self.telemetry.log_event(
            event_id=event_id,
            user_identity=user_identity,
            ai_deployment_category=request.get("ai_deployment_category", "Public AI"),
            ai_asset=request.get("ai_asset", "ChatGPT"),
            endpoint_url=request.get("endpoint_url", "https://api.openai.com/v1/chat/completions"),
            data_category_detected="Financial/PII" if sensitive_entities else "None",
            sensitive_entities=sensitive_entities,
            vulnerabilities=validation_result["tags"],
            risk_severity=risk_severity,
            action_taken=action_taken,
            dlp_redaction_applied=dlp_applied
        )

        if not is_safe:
            return {
                "status": "403 Forbidden",
                "message": "Request blocked due to security policy violations.",
                "vulnerabilities": validation_result["tags"]
            }

        return {
            "status": "200 OK",
            "forwarded_payload": {
                "prompt": sanitized_prompt,
                "context": minimized_context
            }
        }
