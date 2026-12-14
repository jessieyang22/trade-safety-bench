"""Fernstone's listed verticals (fernstone.com, read 2026-12-13) mapped to BLS SOII industry codes.

Each entry: key -> (supersector, soii_industry_code, label, fernstone_vertical).
Codes come from https://download.bls.gov/pub/time.series/is/is.industry (copied to data/bls_codes/).
Where Fernstone names a business type that has no SOII row of its own, the closest published
parent industry is used, and the note says so.
"""

VERTICALS = {
    # Specialty services / trades
    "roofing": ("CON", "238160", "Roofing contractors", "Roofing"),
    "plumbing_hvac": ("CON", "238220", "Plumbing, heating, and air-conditioning contractors", "Plumbing"),
    "site_prep": ("CON", "238910", "Site preparation contractors", "Excavators"),
    "electrical": ("CON", "238210", "Electrical contractors and other wiring installation contractors", "Fire and life safety (closest: electrical/alarm wiring)"),
    "commercial_gc": ("CON", "236200", "Nonresidential building construction", "General contractors (236220 has no SOII series)"),
    "res_remodel": ("CON", "236100", "Residential building construction", "Contractors (236118 has no SOII series)"),
    "specialty_trades": ("CON", "238000", "Specialty trade contractors", "Contractors"),
    "landscaping": ("PBS", "561730", "Landscaping services", "Landscaping"),
    "bldg_services": ("PBS", "561790", "Other services to buildings and dwellings", "Pool care, snow removal"),
    "pest_control": ("PBS", "561710", "Exterminating and pest control services", "Pest control"),
    "security_guards": ("PBS", "561612", "Security guards and patrol services", "Security"),
    "security_systems": ("PBS", "561620", "Security systems services", "Fire and life safety (alarm systems)"),
    "self_storage": ("FIA", "531130", "Lessors of miniwarehouses and self-storage units", "Self-storage"),
    # Automotive and staffing
    "auto_repair": ("OTS", "811100", "Automotive repair and maintenance", "Garage, fleet repair"),
    "temp_staffing": ("PBS", "561320", "Temporary help services", "Industrial and healthcare staffing"),
    # Hospitality
    "full_service_rest": ("LEH", "722511", "Full-service restaurants", "Bars and restaurants"),
    "limited_service_rest": ("LEH", "722513", "Limited-service restaurants", "Bars and restaurants"),
    "bars": ("LEH", "722400", "Drinking places (alcoholic beverages)", "Bars, nightlife"),
    "hotels": ("LEH", "721110", "Hotels (except casino hotels) and motels", "Hotels"),
    "grocery_convenience": ("TTU", "445100", "Grocery and convenience retailers", "Corner stores and bodegas"),
    # Care and wellbeing
    "fitness": ("LEH", "713940", "Fitness and recreational sports centers", "Fitness centers and class studios"),
    "personal_care": ("OTS", "812100", "Personal care services", "Tattoo parlors (812199 rolls up here, 812190 has no SOII series)"),
    "home_health": ("EHS", "621600", "Home health care services", "Home health care"),
    "child_care": ("EHS", "624400", "Child care services", "Childcare"),
    "assisted_living": ("EHS", "623300", "Continuing care retirement communities and assisted living", "Residential care (623312 has no SOII series)"),
    # Reference rows
    "all_private": ("000", "000000", "All industries", "Reference"),
    "construction": ("CON", "GP1CON", "Construction (sector)", "Reference"),
}

# SOII establishment size classes (BLS SOII summary tables, "establishment size" breakouts)
SIZE_CLASSES = {
    1: "1-10 employees",
    2: "11-49 employees",
    3: "50-249 employees",
    4: "250-999 employees",
    5: "1,000+ employees",
}

# data_type codes for "rate of injury and illness cases per 100 FTE" by size class (data/bls_codes/is.data_type)
RATE_DTYPE = {0: "3", 1: "8", 2: "E", 3: "K", 4: "Q", 5: "W"}

# case_type codes (data/bls_codes/is.case_type)
CASE_TRC = "1"    # total recordable cases
CASE_DART = "2"   # days away, restricted, or transferred
CASE_DAFW = "3"   # days away from work
CASE_RSE_TRC = "0"

AREA_US_PRIVATE = "100"
AREA_NY_PRIVATE = "136"
AREA_NJ_PRIVATE = "134"


def series_id(supersector, industry, dtype, case, area=AREA_US_PRIVATE):
    sid = f"ISU{supersector}{industry}{dtype}{case}{area}"
    assert len(sid) == 17, sid
    return sid
