# calculations.py
from config import ASSUMPTIONS

def calculate_roi(profile, costs, metrics, selected_products, risk_level):
    results = {
        "buckets": {},
        "summary": {"total_monthly": 0, "total_annual": 0, "fte_equivalent": 0},
        "metrics": {"cpt_before": 0, "cpt_after": 0},
        "funnel": {"total": 0, "deflected": 0, "human": 0}
    }
    
    # Base Costs
    monthly_ops_cost = (costs.num_agents * costs.agent_monthly_cost) + (costs.qa_team_size * costs.qa_monthly_cost)
    results["metrics"]["cpt_before"] = monthly_ops_cost / profile.monthly_tickets if profile.monthly_tickets > 0 else 0

    # 1. Deflection
    deflection_products = ["AI Voice Agents", "AI Non-Voice / Chat Bots", "Self-Serve Knowledge AI"]
    active_deflection = [p for p in selected_products if p in deflection_products]
    
    deflection_savings = 0
    deflected_volume = 0
    
    if active_deflection:
        product = active_deflection[0]
        uplift_pct = ASSUMPTIONS.get(product, ASSUMPTIONS["AI Non-Voice / Chat Bots"])["uplift"][risk_level]
        deflected_volume = profile.monthly_tickets * uplift_pct
        cost_per_ticket = (metrics.aht_minutes / 60) * costs.agent_hourly_rate
        deflection_savings = deflected_volume * cost_per_ticket
        
        results["buckets"]["Deflection"] = {
            "monthly": deflection_savings,
            "formula": f"{uplift_pct:.0%} volume deflected"
        }

    # Funnel Logic
    results["funnel"]["total"] = profile.monthly_tickets
    results["funnel"]["deflected"] = deflected_volume
    results["funnel"]["human"] = profile.monthly_tickets - deflected_volume

    # 2. Productivity
    efficiency_savings = 0
    hours_saved = 0
    
    if "Agent Co-Pilot" in selected_products:
        eff_pct = ASSUMPTIONS["Agent Co-Pilot"]["efficiency"][risk_level]
        remaining_tickets = profile.monthly_tickets - deflected_volume
        hours_saved = (remaining_tickets * (metrics.aht_minutes / 60)) * eff_pct
        efficiency_savings = hours_saved * costs.agent_hourly_rate
        
        results["buckets"]["Agent Co-Pilot"] = {
            "monthly": efficiency_savings,
            "formula": f"{eff_pct:.0%} AHT reduction"
        }

    # 3. QA Automation
    qa_savings = 0
    if "AutoQA" in selected_products:
        qa_red_pct = ASSUMPTIONS["AutoQA"]["cost_reduction"][risk_level]
        qa_savings = (costs.qa_team_size * costs.qa_monthly_cost) * qa_red_pct
        results["buckets"]["QA Automation"] = {
            "monthly": qa_savings,
            "formula": f"{qa_red_pct:.0%} manual QA reduction"
        }

    # 4. FCR
    routing_savings = 0
    if "Smart Routing & Auto Classification" in selected_products:
        fcr_lift = ASSUMPTIONS["Smart Routing & Auto Classification"]["fcr_lift"][risk_level]
        avoided_reopens = profile.monthly_tickets * fcr_lift * 0.5
        ticket_cost = (metrics.aht_minutes / 60) * costs.agent_hourly_rate
        routing_savings = avoided_reopens * ticket_cost
        results["buckets"]["Smart Routing"] = {
            "monthly": routing_savings,
            "formula": f"Improved FCR by {fcr_lift:.0%}"
        }

    total_monthly = deflection_savings + efficiency_savings + qa_savings + routing_savings
    
    total_hours_saved = (total_monthly / costs.agent_hourly_rate) if costs.agent_hourly_rate > 0 else 0
    fte_equivalent = total_hours_saved / 160
    
    results["summary"]["total_monthly"] = total_monthly
    results["summary"]["total_annual"] = total_monthly * 12
    results["summary"]["fte_equivalent"] = fte_equivalent
    
    return results
