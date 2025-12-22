from typing import Annotated
from langchain_core.tools import tool
from database import Database


# Initialize database instance
db = Database()


@tool
def get_med_info(medication_name: str) -> dict:
    """
    Get detailed information about a medication including its uses, side effects, and contraindications.
    
    Args:
        medication_name: The name of the medication to look up (generic or brand name)
        
    Returns:
        Dictionary with medication details or None if not found
    """
    result = db.get_medication_info(medication_name)
    if result:
        return {
            "status": "success",
            "data": result
        }
    return {
        "status": "not_found",
        "message": f"Medication '{medication_name}' not found in our database."
    }


@tool
def check_inventory(medication_name: str) -> dict:
    """
    Check the current inventory status and availability of a medication.
    
    Args:
        medication_name: The name of the medication to check inventory for
        
    Returns:
        Dictionary with stock information including quantity, price, and availability
    """
    result = db.check_inventory(medication_name)
    if result:
        return {
            "status": "success",
            "data": result
        }
    return {
        "status": "not_found",
        "message": f"Medication '{medication_name}' not found in inventory."
    }


@tool
def verify_prescription(user_name: str, medication_name: str) -> dict:
    """
    Verify if a user has an active prescription for a specific medication.
    
    Args:
        user_name: Full name of the user/patient
        medication_name: Name of the medication to verify prescription for
        
    Returns:
        Dictionary with prescription details if valid, or error message if not found
    """
    result = db.verify_prescription(user_name, medication_name)
    if result.get("is_valid"):
        return {
            "status": "success",
            "data": result
        }
    return {
        "status": "not_found",
        "message": result.get("message", "No active prescription found.")
    }


# Export all tools as a list
pharmacy_tools = [get_med_info, check_inventory, verify_prescription]
