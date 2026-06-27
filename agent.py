# agent.py
from enum import Enum, auto
import api_client
from llm_extractor import extract_entities
from typing import Optional, Tuple
from datetime import datetime

def parse_expiry_date(card_expiry: Optional[str]) -> Tuple[Optional[int], Optional[int]]:
    """
    Parses an expiry date string (e.g., '12/27' or '12/2027') into integer month and year.
    Returns (None, None) if the format is invalid or missing.
    """
    if not card_expiry or "/" not in card_expiry:
        return None, None
        
    try:
        parts = card_expiry.split("/")
        month = int(parts[0].strip())
        year_str = parts[1].strip()
        
        year = int(year_str)

        if len(year_str) != 4 :
            year += 2000
            
        if not (1 <= month <= 12):
            return None, None
            
        return month, year
    except (ValueError, IndexError):
        return None, None


class AgentState(Enum):
    AWAITING_ACCOUNT_ID = auto()
    AWAITING_VERIFICATION = auto()
    AWAITING_PAYMENT_DETAILS = auto()  
    COMPLETED = auto()
    TERMINATED = auto()

class Agent:
    def __init__(self):
        self.state = AgentState.AWAITING_ACCOUNT_ID
        self.account_data = None
        self.retry_count = 0
        self.max_retries = 3
        self.status ="ACTIVE"
        self.argument_count = 0

    # Accumulate data across turns so we don't re-ask 
        self.extracted_profile = {
            "account_id": None, 
            "full_name": None, 
            "dob": None, 
            "aadhaar_last4": None, 
            "pincode": None,
            "amount": None,
            "card_number":None,
            "expiry": None,
            "cvv":None
        }

    def _is_valid_date(self, date_str: str) -> bool:
        
        """Validates if a YYYY-MM-DD string is a real calendar date (handles leap years)."""
        if not date_str:
            return False
        try:
           
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def next(self, user_input: str) -> dict:

        # Protects against wasteful api calls
        if not user_input or not user_input.strip():
            return {"message": "I didn't catch that. Please enter your message or account details to proceed."}
            
        # Protect against buffer overflow or token spam attacks
        if len(user_input) > 500:
            return {"message": "Your input is too long. Please provide your details concisely in a shorter sentence."}

        # Call the LLM to pull entitiesrequired from the user input
        entities = extract_entities(user_input)
      
        # Merge newly found data into our conversation memory 
        if entities.account_id: self.extracted_profile["account_id"] = entities.account_id
        if entities.full_name: self.extracted_profile["full_name"] = entities.full_name
        if entities.dob: self.extracted_profile["dob"] = entities.dob
        if entities.aadhaar_last4: self.extracted_profile["aadhaar_last4"] = entities.aadhaar_last4
        if entities.pincode: self.extracted_profile["pincode"] = entities.pincode
        if entities.amount is not None :self.extracted_profile["amount"] = entities.amount

        if entities.card_number: self.extracted_profile["card_number"] = entities.card_number
        if entities.expiry: self.extracted_profile["expiry"] = entities.expiry
        if entities.cvv:self.extracted_profile["cvv"] = entities.cvv

       
        # Awaiting Account ID
        if self.state == AgentState.AWAITING_ACCOUNT_ID and self.status== "ACTIVE":
            account_id = self.extracted_profile["account_id"]
         
            if account_id:
                self.account_data = api_client.lookup_account(account_id)
                if not self.account_data or "error" in self.account_data or "error_code" in self.account_data:
                    
                    # Clear out the bad ID from memory so they can retry
                    self.extracted_profile["account_id"] = None
                    return {"message": "I couldn't find an account with that ID. Please check the number and try again."}
                else:
                    
                    self.state = AgentState.AWAITING_VERIFICATION
                
            else:
                return {"message": "Hello! Please share your account ID to get started."}
        
         # Awaiting Verification
        if self.state == AgentState.AWAITING_VERIFICATION and self.status== "ACTIVE":
            expected_name = self.account_data["full_name"]
            provided_name = self.extracted_profile["full_name"]
            
            if provided_name:
                # 1. Check for exact match first (in case it's already perfect)
                if provided_name != expected_name:
                    
                    # Casing mismatch check 
                    if provided_name.lower() == expected_name.lower():
                        return {
                            "message": f"I see you entered '{provided_name}'. To proceed, please provide your name with the first letter of each word capitalized (e.g., 'Nithin Jain')."
                        }
                    
                    # Missing last name check or prefix attached to full name 
                    if (" " not in provided_name and provided_name.lower() in expected_name.lower()) or (expected_name.lower() in provided_name.lower()):
                        return {
                            "message": "Please provide your complete registered full name."
                        }
            else:
                return {"message": f"Could you please confirm your full name?"}
                
            
            # Secondary factors evaluation
            if not any([self.extracted_profile.get("dob") ,self.extracted_profile.get("aadhaar_last4") , self.extracted_profile.get("pincode")]):
                return {
                    "message": f"Thanks, {provided_name}. To complete verification, please provide either your Date of Birth (YYYY-MM-DD), Pincode, or the last 4 digits of your Aadhaar card."
                }

            
            dob_valid = self._is_valid_date(self.extracted_profile.get("dob")) and (self.extracted_profile.get("dob") == self.account_data.get("dob"))
            aadhaar_valid = (self.extracted_profile.get("aadhaar_last4") == self.account_data.get("aadhaar_last4"))
            pincode_valid =None
            # Tried to solve the issue of pincode with spaced digits 
            if(self.extracted_profile.get("pincode") ):
                pincode_valid = ("".join(self.extracted_profile.get("pincode").split()) == self.account_data.get("pincode"))
           
            #any one of the given parameters can be valid for verification
            secondary_valid = dob_valid or aadhaar_valid or pincode_valid
           
            if (provided_name == expected_name) and secondary_valid:
                self.state = AgentState.AWAITING_PAYMENT_DETAILS
                balance = self.account_data["balance"]
                return {"message": f"Identity verified. Your outstanding balance is ₹{balance}."}
            else:
                # Handle failure rules & retry limits 
                if provided_name: # Only count as a failed try if they actually gave a name
                    self.retry_count += 1
                    if self.retry_count >= self.max_retries:
                        self.state = AgentState.TERMINATED
                        self.status ="AWAITING_TRANSFER"  # re route the user with his/her permission instead of exiting abruptly

                        return {"message": "For your security, we've paused automatic verification attempts after 3 unmatched entries. "
                                "Don't worry—your account isn't closed! To safely verify your identity, I just need to connect "
                                "you with our specialized verification team."
                                "Would you like me to transfer you to a live specialist right now?"}
                    return {"message": f"Verification details didn't match. Please try again. (Attempt {self.retry_count}/{self.max_retries})"}

            return {"message": "Please provide your full name for verification."}

        if self.state == AgentState.AWAITING_PAYMENT_DETAILS and self.status== "ACTIVE":

            account_id = self.extracted_profile.get("account_id")
            balance = float(self.account_data.get("balance", 0))
            extracted_amount = self.extracted_profile.get("amount")
           
            
            # Handle generic full payment confirmation phrases
            intent_words = user_input.lower()
            if not extracted_amount and any(word in intent_words for word in ["full", "clear", "entire", "all", "yes"]):
                extracted_amount = balance
                self.extracted_profile["amount"] = extracted_amount

            # Checks if user becomes aggressive or denies payment after verification 
            if hasattr(entities, "is_hostile") and entities.is_hostile is True:
                self.argument_count += 1
                
                # Wipe any accidental partial extraction attributes from an angry sentence
                self.extracted_profile["amount"] = None
                
                if self.argument_count >= 2:
                    self.state = AgentState.TERMINATED
                    self.status = "AWAITING_TRANSFER"
                    return {
                        "message": "I understand your frustration. Since we cannot resolve this automatically, I am pausing this automated session. Would you like me to transfer you to a supervisor from our billing resolution team right now?"
                    }
                
                return {
                    "message": f"I recognize you have concerns regarding this bill. However, our records indicate an outstanding balance of ₹{balance:.2f}. Please specify an amount you would like to settle today to keep your account in good standing."
                }
            else:
                self.argument_count =0  # if the user becomes cooperative reset the counter 

            # if getattr(entities, "is_financial_hardship", False) is True:
            #     # Instead of a waiver, divide the balance into 3 clean monthly parts
            #     installment_amount = round(balance / 3, 2)
                
            #     # Update the target extraction amount to just the first installment
            #     self.extracted_profile["amount"] = installment_amount
                
            #     return {
            #         "message": f"We understand that times can be financially difficult. To help you manage this, "
            #                    f"our hardship policy allows us to restructure your ₹{balance:.2f} balance into "
            #                    f"3 monthly, interest-free installments. "
            #                    f"To activate this plan, you only need to clear the first installment of ₹{installment_amount:.2f} today. "
            #                    f"If this works for you, please provide your card details to process the initial payment."
            #     }
            
            # Validate Payment Amount Presence
            if extracted_amount is None:
                return {
                    "message": f"Your outstanding balance is ₹{balance:.2f}. Please specify the amount you would like to pay."
                }
                
            try:
                # Check for the correct format of payment amount
                payment_float = float(extracted_amount)
            except (ValueError, TypeError):
                self.extracted_profile["amount"] = None
                return {"message": "Invalid payment format. Please enter a valid numerical amount."}

            if payment_float <= 0 or payment_float > balance or round(payment_float, 2) != payment_float:
                self.extracted_profile["amount"] = None
                return {"message": f"Invalid amount. Please enter a value between ₹0.01 and ₹{balance:.2f}."}

            # Check for Card Details Presence in Session Memory
            card_num = self.extracted_profile.get("card_number")
            card_exp = self.extracted_profile.get("expiry")
            card_cvv = self.extracted_profile.get("cvv")
            holder_name = self.extracted_profile.get("full_name")
            expiry_month, expiry_year = parse_expiry_date(card_exp)

           
            
            if not all([card_num, card_exp, card_cvv]):
                return {
                    "message": f"To process the payment of ₹{payment_float}, please provide your card details (Card Number, Expiry Date, and CVV). Card_holder name is defaulted to verification name."
                }
            
            if expiry_month is None or expiry_year is None:
                return {"message": "The provided expiry date format is invalid. Please use MM/YY format."}


            inner_card_dict = {
                "cardholder_name": holder_name,
                "card_number": card_num,
                "cvv": card_cvv,
                "expiry_month": expiry_month,
                "expiry_year": expiry_year
            }
           
            try:
                # Pass card details as a dict parameter
                api_response = api_client.process_payment(
                    account_id=account_id,
                    amount=payment_float,
                    card_data=inner_card_dict)
                
                if api_response.get("status") == "success" or api_response.get("success") is True:
                    self.state = AgentState.COMPLETED

                    remaining_balance = api_response.get("updated_balance", balance - payment_float)
                    self.account_data["balance"] = remaining_balance
                    
                    #partial payments are also valid 
                    if remaining_balance <= 0:
                        return {"message": f"Payment of ₹{payment_float:.2f} processed successfully! Your full balance has been cleared."}
                    else:
                        return {"message": f"Partial payment of ₹{payment_float:.2f} processed successfully. Remaining balance: ₹{remaining_balance:.2f}."}
                else:
                    error_reason = api_response.get("error_code", "unknown_decline")

                    # Wipe single-use secure payment variables for security retries
                    self.extracted_profile["card_cvv"] = None
                    # Handling all error code 
                    # Invalid_args not mentioned in pdf so keeping it as it is
                    error_mapping = {
                            "account_not_found": "The account identification profile could not be found.",
                            "invalid_amount": "The amount specified contains an invalid decimal format.",
                            "insufficient_balance": "Transaction failed. The amount exceeds your available balance.",
                            "invalid_card": "The card number provided is invalid. Please double-check the digits.",
                            "invalid_cvv": "The security code (CVV) is incorrect.",
                            "invalid_expiry": "The card expiration date is invalid or has expired."
                        }
                        
                    user_friendly_message = error_mapping.get(error_reason, f". Payment declined: {error_reason}")
                    return {"message": f"{user_friendly_message} Please verify your details and try again."}
                    
            except Exception as api_err:
               
                return {
                    "message": "We encountered an unexpected connection error processing your transaction. Please try again shortly."
                }


        if self.state == AgentState.COMPLETED:  # payment was a success 
            # Explicitly wipe profile data caches from memory for banking compliance privacy
            self.extracted_profile = {k: None for k in self.extracted_profile}
            return {
                "message": "This secure payment session has been successfully processed and closed. For your security, your session memory has been cleared. Thank you for using our self-service portal."
            }


        if self.state == AgentState.TERMINATED:
            
            user_response = user_input.lower()
            # check if user willing to transfer the conversation to a human 
            if (self.status == "AWAITING_TRANSFER"):
                if (getattr(entities, "wants_human_transfer", False) is True)  or(any(phrase in user_response for phrase in ["yes", "sure", "ok", "fine", "go ahead", "connect", "transfer"])):
                    self.status = "SUSPENDED"
                    return {"message": " Connecting you to a live compliance specialist now. Please hold while I transfer your data..."}
                else:
                    # If they say No or anything else, we still lock them out out of security precaution
                    self.status = "SUSPENDED"
                    return {"message": 
                            "For your data protection, online self-service is now disabled for this session. "
                            "You can restart the verification process tomorrow or visit a physical branch."
                    }
            if self.status == "SUSPENDED":
                return {
                    "message": "This verification session is completely closed and locked. Please refresh your interface or re-authenticate to begin a new request."
                }
        
            
            return {"message": "This session has been  deactivated."}

        return {"message": "Something went wrong. Please refresh or try again later."}  