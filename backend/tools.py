"""
Tools for the pharmacy agent.
"""
from langchain_core.tools import tool
from database import get_medication_info, check_stock, verify_user_prescription


@tool
def get_med_info(medication_name: str) -> str:
    """
    Get detailed information about a medication including description, side effects, and warnings.
    
    Args:
        medication_name: The name of the medication to look up
        
    Returns:
        Detailed information about the medication or error message if not found
    """
    med_info = get_medication_info(medication_name)
    
    if not med_info:
        return f"Medication '{medication_name}' not found in our database. Please check the spelling or try another medication name."
    
    response = f"""
Medication: {med_info['name']}
Type: {'Prescription Required (Rx)' if med_info['category'] == 'Rx' else 'Over-the-Counter (OTC)'}
Price: ${med_info['price']:.2f}

Description:
{med_info['description']}

Possible Side Effects:
{med_info['side_effects']}

Important Warnings:
{med_info['warnings']}

Note: This information is for educational purposes only. Always consult with a healthcare professional before taking any medication.
"""
    return response.strip()


@tool
def check_inventory(medication_name: str) -> str:
    """
    Check if a medication is in stock and get availability details.
    
    Args:
        medication_name: The name of the medication to check
        
    Returns:
        Stock availability information or error message if not found
    """
    stock_info = check_stock(medication_name)
    
    if not stock_info:
        return f"Medication '{medication_name}' not found in our inventory. Please check the spelling or try another medication name."
    
    availability = "In Stock" if stock_info['in_stock'] else "Out of Stock"
    quantity = stock_info['stock_quantity']
    
    response = f"""
Medication: {stock_info['name']}
Status: {availability}
Quantity Available: {quantity} units
Type: {'Prescription Required' if stock_info['category'] == 'Rx' else 'Over-the-Counter'}
Price: ${stock_info['price']:.2f}
"""
    
    if stock_info['category'] == 'Rx':
        response += "\nNote: This medication requires a valid prescription. Please provide your prescription details to proceed."
    
    return response.strip()


@tool
def verify_prescription(user_name: str, medication_name: str) -> str:
    """
    Verify if a user has a valid prescription for a specific medication.
    
    Args:
        user_name: The full name of the user/patient
        medication_name: The name of the medication
        
    Returns:
        Prescription validation information
    """
    prescription = verify_user_prescription(user_name, medication_name)
    
    if not prescription.get('is_valid'):
        return f"""
No active prescription found for {user_name} for medication '{medication_name}'.

Possible reasons:
- No prescription on file
- Prescription has expired
- Name or medication spelling may be incorrect

Please consult with your healthcare provider to obtain a valid prescription.
"""
    
    response = f"""
✓ Valid Prescription Found

Patient: {prescription['user_name']}
Medication: {prescription['medication_name']}
Prescribed Date: {prescription['prescribed_date']}
Expiry Date: {prescription['expiry_date']}
Refills Remaining: {prescription['refills_remaining']}
Status: {prescription['status'].upper()}

Your prescription is active and valid. You may proceed with filling it at our pharmacy.
"""
    
    return response.strip()
