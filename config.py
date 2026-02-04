# config.py
APP_TITLE = "AI ROI Calculator"
CURRENCY_SYMBOL = "₹" 
BRANDING_FOOTER = "Powered by Prajwal Labs"

AI_PRODUCTS = [
    "AI Voice Agents",
    "AI Non-Voice / Chat Bots",
    "Self-Serve Knowledge AI",
    "Agent Co-Pilot",
    "Smart Routing & Auto Classification",
    "AutoQA",
    "AI Customer Feedback & Insights"
]

INDUSTRIES = [
    "E-commerce", "BFSI", "Travel & Hospitality", "Consumer Electronics", 
    "Healthcare", "Logistics", "SaaS/B2B"
]

RISK_PROFILES = ["Conservative", "Base", "Aggressive"]

ASSUMPTIONS = {
    "AI Voice Agents": {"uplift": {"Conservative": 0.15, "Base": 0.30, "Aggressive": 0.45}},
    "AI Non-Voice / Chat Bots": {"uplift": {"Conservative": 0.15, "Base": 0.30, "Aggressive": 0.45}},
    "Agent Co-Pilot": {"efficiency": {"Conservative": 0.08, "Base": 0.18, "Aggressive": 0.28}},
    "AutoQA": {"cost_reduction": {"Conservative": 0.30, "Base": 0.50, "Aggressive": 0.70}},
    "Smart Routing & Auto Classification": {"fcr_lift": {"Conservative": 0.05, "Base": 0.12, "Aggressive": 0.20}},
    "default": {"impact": {"Conservative": 0.05, "Base": 0.10, "Aggressive": 0.15}}
}
