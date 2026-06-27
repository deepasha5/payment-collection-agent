# api_client.py
import requests

BASE_URL = "https://se-payment-verification-api.service.external.usea2.aws.prodigaltech.com"

def lookup_account(account_id: str) -> dict:
    url = f"{BASE_URL}/api/lookup-account"
    payload = {"account_id": account_id}
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            return response.json()  # Returns account profile data dictionary
        elif response.status_code == 404:
            return {"error": "account_not_found"}
    except requests.exceptions.RequestException as e:
        return {"error": "connection_failure", "details": str(e)}
    
    return {"error": "unknown_failure"}

def process_payment(account_id: str, amount: float, card_data: dict) -> dict:
   
    url = f"{BASE_URL}/api/process-payment"
    payload = {
        "account_id": account_id,
        "amount": amount,
        "payment_method": {
            "type": "card",
            "card": card_data
        }
    }
  
    try:
        response = requests.post(url, json=payload, timeout=10)
      
        return response.json() # Returns success indicator along with transaction ID or error code 
    except requests.exceptions.RequestException:
        return {"success": False, "error_code": "connection_failure"}