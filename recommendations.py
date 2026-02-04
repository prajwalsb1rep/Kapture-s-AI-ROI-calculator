# recommendations.py

def generate_recommendations(profile, costs, metrics):
    recs = []
    
    if profile.monthly_tickets > 15000:
        recs.append({
            "product": "AI Voice / Chat Bots",
            "reason": "High volume detects a 'Deflection Opportunity'. Automating top 3 intents can save 30% of headcount.",
            "impact": "High",
            "time_to_value": "3-4 Months"
        })
        
    if metrics.aht_minutes > 6:
        recs.append({
            "product": "Agent Co-Pilot",
            "reason": f"AHT of {metrics.aht_minutes}m indicates high search/summary time. Co-Pilot brings answers to the agent instantly.",
            "impact": "Medium",
            "time_to_value": "1-2 Months"
        })
        
    ops_cost = (profile.monthly_tickets * (metrics.aht_minutes/60) * costs.agent_hourly_rate)
    qa_total = costs.qa_team_size * costs.qa_monthly_cost
    if ops_cost > 0 and (qa_total / ops_cost) > 0.03:
        recs.append({
            "product": "AutoQA",
            "reason": "You are spending significant budget on manual sampling (QA). AutoQA covers 100% of tickets for less.",
            "impact": "High",
            "time_to_value": "1 Month"
        })
        
    return recs

def generate_roadmap():
    return {
        "Month 1: Foundation": ["Deploy AutoQA to audit 100% of conversations", "Identify top 5 intents for Automation"],
        "Month 2: Deflection": ["Launch Chat/Voice Bot for Top 5 Intents", "Integrate CRM for personalized self-serve"],
        "Month 3: Augmentation": ["Activate Agent Co-Pilot for complex queries", "Enable Smart Routing based on sentiment"]
    }
