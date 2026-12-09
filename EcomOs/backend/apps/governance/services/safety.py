import logging
import requests
import json
from django.conf import settings

logger = logging.getLogger(__name__)

class SafetyService:
    """
    Agentic Safety Service.
    Uses LLM-based heuristic analysis (via Groq) to audit transactions and addresses.
    """

    @staticmethod
    def _groq_audit(prompt):
        """Helper to call Groq for a security decision."""
        if not getattr(settings, 'GROQ_API_KEY', None) or 'your_groq_key' in settings.GROQ_API_KEY:
            logger.warning("Groq API key missing. Defaulting to FAIL-SAFE (BLOCK).")
            return False, "Security engine offline."

        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {
                    "role": "system", 
                    "content": "You are the EcomOs Security Oracle. Your job is to analyze blockchain transactions for risk. Respond ONLY with a JSON object: {\"safe\": boolean, \"reason\": \"string\", \"risk_score\": 0.0-1.0}"
                },
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"}
        }

        try:
            response = requests.post(url, json=payload, headers=headers)
            result = response.json()
            if 'choices' not in result:
                logger.error(f"Groq Safety API Error Response: {result}")
                return False, f"Groq Error: {result.get('error', 'Unknown')}"
            decision = json.loads(result['choices'][0]['message']['content'])
            return decision.get('safe', False), decision
        except Exception as e:
            logger.error(f"Groq Audit Failed: {e}")
            return False, str(e)

    @staticmethod
    def simulate_transaction(from_address, to_address, value, data=None, is_malicious_test=False):
        """Uses LLM to perform a heuristic audit of a transaction."""
        if is_malicious_test:
            return False, {"reason": "Simulated malicious transaction block", "risk_score": 1.0}
            
        prompt = f"""
        Analyze this transaction for potential 'drainer' or 'scam' patterns:
        - From: {from_address}
        - To: {to_address}
        - Value: {value} USDC
        - Data: {data or 'No hex data'}
        
        Context: This is a verified platform simulation.
        Consider: Is the 'To' address a known burn address? Is the value suspiciously high?
        """
        
        safe, details = SafetyService._groq_audit(prompt)
        logger.info(f"LLM Security Audit Result: {'SAFE' if safe else 'BLOCKED'} - {details}")
        return safe, details

    @staticmethod
    def screen_address(address):
        """Uses LLM to evaluate the risk of a specific wallet address."""
        prompt = f"Audit this wallet address for risk of sanctions or malicious activity: {address}"
        
        safe, details = SafetyService._groq_audit(prompt)
        logger.info(f"LLM Address Screening: {'CLEAN' if safe else 'FLAGGED'} - {details}")
        return safe, details
