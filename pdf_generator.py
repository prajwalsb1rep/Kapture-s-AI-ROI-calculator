# pdf_generator.py
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors
from config import CURRENCY_SYMBOL, BRANDING_FOOTER
import io
import matplotlib.pyplot as plt
import matplotlib
import numpy as np
matplotlib.use('Agg')

# --- CHARTS ---

def generate_pie_chart(roi_data):
    labels = []
    sizes = []
    for k, v in roi_data["buckets"].items():
        if v["monthly"] > 0:
            labels.append(k.replace(' ', '\n')) 
            sizes.append(v["monthly"])
            
    if not sizes: return None

    fig, ax = plt.subplots(figsize=(4, 3))
    ax.pie(sizes, labels=labels, autopct='%1.0f%%', startangle=90, 
           colors=['#4e79a7','#f28e2b','#e15759','#76b7b2'],
           textprops={'fontsize': 8})
    ax.axis('equal')  
    plt.title("Savings Source", fontsize=10, fontweight='bold')
    
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=100)
    img_buffer.seek(0)
    plt.close(fig)
    return img_buffer

def generate_funnel_chart(funnel_data):
    stages = ['Total Tickets', 'Human Workload', 'AI Resolved']
    values = [funnel_data['total'], funnel_data['human'], funnel_data['deflected']]
    colors_bar = ['#d3d3d3', '#d62728', '#2ca02c']
    
    fig, ax = plt.subplots(figsize=(5, 3))
    y_pos = np.arange(len(stages))
    bars = ax.barh(y_pos, values, align='center', color=colors_bar)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(stages, fontsize=9, fontweight='bold')
    ax.invert_yaxis() 
    ax.set_title("Workload Funnel", fontsize=10, fontweight='bold')
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    
    for i, bar in enumerate(bars):
        width = bar.get_width()
        label_x = width + (funnel_data['total'] * 0.05) 
        ax.text(label_x, bar.get_y() + bar.get_height()/2, 
                f"{int(width):,}", 
                va='center', fontsize=9, fontweight='bold', color='black')
        if i == 2 and funnel_data['total'] > 0:
             pct = (width / funnel_data['total']) * 100
             ax.text(width/2, bar.get_y() + bar.get_height()/2, 
                f"{pct:.0f}%", 
                va='center', ha='center', fontsize=9, fontweight='bold', color='white')

    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=100)
    img_buffer.seek(0)
    plt.close(fig)
    return img_buffer

def generate_line_chart(roi_data, kapture_cost):
    months = list(range(13))
    cumulative_values = []
    current_val = -kapture_cost
    monthly_gain = roi_data["summary"]["total_monthly"]
    for m in months:
        cumulative_values.append(current_val)
        if m > 0: current_val += monthly_gain
        
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.fill_between(months, cumulative_values, 0, where=(np.array(cumulative_values) >= 0), color='#e6f9e6', alpha=0.5)
    ax.fill_between(months, cumulative_values, 0, where=(np.array(cumulative_values) < 0), color='#f9e6e6', alpha=0.5)
    ax.plot(months, cumulative_values, color='#2ca02c', linewidth=2, marker='o', markersize=4)
    ax.axhline(0, color='grey', linestyle='--', linewidth=1)
    ax.set_title("Cash Flow J-Curve", fontsize=10, fontweight='bold')
    ax.set_xlabel("Months", fontsize=8)
    ax.set_ylabel(f"Value ({CURRENCY_SYMBOL})", fontsize=8)
    ax.grid(True, linestyle=':', alpha=0.6)
    
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=100)
    img_buffer.seek(0)
    plt.close(fig)
    return img_buffer

def generate_cpt_chart(roi_data, kapture_cost, monthly_tickets):
    monthly_license = kapture_cost / 12
    monthly_savings = roi_data["summary"]["total_monthly"]
    net_savings = monthly_savings - monthly_license
    cpt_reduction = net_savings / monthly_tickets if monthly_tickets > 0 else 0
    cpt_before = roi_data["metrics"]["cpt_before"]
    cpt_after = max(0, cpt_before - cpt_reduction)
    
    fig, ax = plt.subplots(figsize=(4, 3))
    bars = ax.bar(["Before", "After"], [cpt_before, cpt_after], color=['#d62728', '#2ca02c'], width=0.5)
    ax.set_title("Cost/Ticket", fontsize=10, fontweight='bold')
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}', ha='center', va='bottom', fontweight='bold')
    
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=100)
    img_buffer.seek(0)
    plt.close(fig)
    return img_buffer

def generate_hc_chart(num_agents):
    years = [0, 1, 2, 3]
    growth_rate = 0.15
    hc_linear = [num_agents * ((1 + growth_rate) ** y) for y in years]
    ai_impact = 0.20
    hc_ai = [num_agents * ((1 + (growth_rate * (1-ai_impact))) ** y) for y in years]
    
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.fill_between(years, hc_linear, hc_ai, color='#e6f9e6', alpha=0.5)
    ax.plot(years, hc_linear, color='#d62728', linestyle='--', label='No AI')
    ax.plot(years, hc_ai, color='#2ca02c', linewidth=2, label='AI')
    ax.set_title("Headcount Scale", fontsize=10, fontweight='bold')
    ax.legend(fontsize=8)
    ax.grid(True, linestyle=':', alpha=0.6)
    ax.set_xticks(years)
    
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=100)
    img_buffer.seek(0)
    plt.close(fig)
    return img_buffer

def create_pdf(profile, costs, roi_data, roadmap, kapture_cost):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # --- HEADER ---
    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, height - 50, "Kapture CX - Strategic Value Report")
    
    c.setFont("Helvetica", 10)
    c.setFillColor(colors.grey)
    c.drawString(40, height - 65, f"Analysis for {profile.industry} | {BRANDING_FOOTER}")
    c.setFillColor(colors.black)
    
    # --- METRICS STRIP ---
    c.setFillColor(colors.whitesmoke)
    c.rect(0, height - 130, width, 50, stroke=0, fill=1)
    
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(40, height - 100, "ANNUAL NET BENEFIT")
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.green)
    c.drawString(40, height - 115, f"{CURRENCY_SYMBOL}{(roi_data['summary']['total_annual'] - kapture_cost):,.0f}")
    
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(220, height - 100, "CAPACITY ADDED")
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.blue)
    c.drawString(220, height - 115, f"{roi_data['summary']['fte_equivalent']:.1f} FTEs")
    
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(400, height - 100, "BREAK-EVEN")
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.black)
    payback = (kapture_cost / roi_data['summary']['total_monthly']) if roi_data['summary']['total_monthly'] else 0
    c.drawString(400, height - 115, f"{payback:.1f} Months")

    # --- ROW 1: Funnel & J-Curve ---
    y_row1 = height - 320
    funnel_img = generate_funnel_chart(roi_data['funnel'])
    if funnel_img:
        c.drawImage(ImageReader(funnel_img), 30, y_row1, width=250, height=170, mask='auto')
        
    line_img = generate_line_chart(roi_data, kapture_cost)
    if line_img:
        c.drawImage(ImageReader(line_img), 300, y_row1, width=280, height=170, mask='auto')

    # --- ROW 2: Pie & Headcount ---
    y_row2 = height - 500
    pie_img = generate_pie_chart(roi_data) 
    if pie_img:
        c.drawImage(ImageReader(pie_img), 30, y_row2, width=250, height=170, mask='auto')

    hc_img = generate_hc_chart(costs.num_agents)
    if hc_img:
         c.drawImage(ImageReader(hc_img), 300, y_row2, width=280, height=170, mask='auto')

    # --- ROW 3: CPT & Roadmap ---
    y_row3 = height - 670
    cpt_img = generate_cpt_chart(roi_data, kapture_cost, profile.monthly_tickets)
    if cpt_img:
        c.drawImage(ImageReader(cpt_img), 30, y_row3, width=220, height=150, mask='auto')

    # ROADMAP (Bottom Right)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(280, y_row2 - 25, "Implementation Roadmap") 
    
    y_pos = y_row2 - 45
    # Use simpler 1-column list for space
    c.setFont("Helvetica", 9)
    for phase, steps in roadmap.items():
        c.setFont("Helvetica-Bold", 9)
        c.drawString(280, y_pos, phase)
        y_pos -= 12
        c.setFont("Helvetica", 8)
        for step in steps:
            c.drawString(290, y_pos, f"- {step}")
            y_pos -= 12
        y_pos -= 5

    # --- FOOTER ---
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(colors.grey)
    c.drawCentredString(width/2, 20, BRANDING_FOOTER)
    
    c.save()
    buffer.seek(0)
    return buffer
