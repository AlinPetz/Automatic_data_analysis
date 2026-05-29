import re
from config.platform_rules import (
    pickup_patterns,
    pure_van_patterns,
    chassis_capable_patterns,
    truck_patterns
)


pickup_pattern = "|".join(pickup_patterns)
pure_van_pattern = "|".join(pure_van_patterns)
chassis_pattern = "|".join(chassis_capable_patterns)
truck_pattern = "|".join(truck_patterns)

def safe_search(pattern, text):
    if not pattern:
        return False

    return bool(re.search(pattern, text))

def classify_vehicle(row):
    desc = str(row.get("commercial_description", "") or "").upper().strip()
    subcat = str(row.get("subcategory", "") or "").upper().strip()
    category = str(row.get("category", "") or "").upper().strip()

    if category == "N1G":
        return "PICKUP", "N1G"

    if safe_search(pickup_pattern, desc):
        return "PICKUP", "PICKUP_PATTERN"

    if safe_search(truck_pattern, desc):
        return "TRUCK", "TRUCK_PATTERN"

    if safe_search(pure_van_pattern, desc):
        return "VAN", "PURE_VAN_PATTERN"

    if safe_search(chassis_pattern, desc):
        
        if "FURGON" in subcat:
            return "VAN", "FURGON_BODY"
        
        if subcat.startswith("BB"):
            return "VAN", "BB_BODY"

        if subcat.startswith("BX"):
            return "CHASSIS", "BX_BODY"

        if subcat.startswith("BA"):
            return "CHASSIS", "BA_BODY"

        return "UNKNOWN", "CHASSIS_PLATFORM_UNKNOWN"

    if subcat.startswith("BB"):
        return "VAN", "BB_BODY"

    if subcat.startswith("BX"):
        return "CHASSIS", "BX_BODY"

    if subcat.startswith("BA"):
        return "CHASSIS", "BA_BODY"

    if category in ["N2", "N3"]:
        return "TRUCK", "N2_N3"

    return "UNKNOWN", "NO_RULE"