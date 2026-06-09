import logging

logger = logging.getLogger(__name__)

# Categories and their keyword triggers
CATEGORY_KEYWORDS = {
    "Meals & Entertainment": [
        "starbucks", "mcdonald", "cafe", "coffee", "restaurant", "pizza", "burger", 
        "sushi", "bakery", "eats", "uber eats", "doordash", "grubhub", "diner", "bistro",
        "pub", "bar", "food", "catering", "dining"
    ],
    "Travel & Transport": [
        "uber", "lyft", "taxi", "cab", "flight", "airline", "delta", "united", "lufthansa",
        "railway", "train", "amtrak", "hotel", "motel", "hostel", "booking.com", "airbnb", 
        "parking", "subway", "transit", "toll"
    ],
    "Auto & Fuel": [
        "shell", "chevron", "bp", "exxon", "mobil", "gas", "fuel", "petrol", "auto", 
        "car wash", "mechanic", "garage", "tire"
    ],
    "Office Supplies": [
        "staples", "office depot", "office max", "paper", "pen", "notebook", "printer", 
        "ink", "toner", "envelope", "scissors", "tape", "stationery"
    ],
    "Software & SaaS": [
        "aws", "amazon web services", "google cloud", "azure", "github", "slack", "zoom", 
        "microsoft", "adobe", "heroku", "openai", "mailchimp", "figma", "atlassian", 
        "jira", "dropbox", "salesforce", "canva", "notion"
    ],
    "Utilities & Telecom": [
        "electric", "power", "water", "gas utility", "comcast", "verizon", "at&t", 
        "t-mobile", "vodafone", "telecom", "internet", "broadband", "mobile phone"
    ],
    "Marketing & Advertising": [
        "google ads", "facebook ads", "meta ads", "advertising", "marketing", 
        "newsletter", "promo", "flyer", "adwords"
    ],
    "Professional Services": [
        "legal", "consulting", "lawyer", "notary", "accounting", "accountant", 
        "auditor", "advisory", "attorney"
    ],
    "Merchant & Goods": [
        "amazon", "walmart", "target", "costco", "whole foods", "supermarket", 
        "grocery", "ikea", "home depot", "lowes"
    ]
}

DEFAULT_CATEGORY = "General Expense"

def suggest_category(vendor: str | None, line_items: list[dict] | None = None) -> str:
    """
    Suggest an expense category based on the vendor name and line items.
    """
    if not vendor:
        return DEFAULT_CATEGORY
        
    vendor_lower = vendor.lower()
    
    # 1. Match vendor name
    for category, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in vendor_lower:
                return category
                
    # 2. Match line item descriptions if available
    if line_items:
        for item in line_items:
            desc = item.get("description", "").lower()
            if not desc:
                continue
            for category, keywords in CATEGORY_KEYWORDS.items():
                for kw in keywords:
                    if kw in desc:
                        return category
                        
    return DEFAULT_CATEGORY
