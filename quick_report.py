import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import make_interp_spline
from fpdf import FPDF
import io

# Page Config
st.set_page_config(page_title="Geotechnical Laboratory Suite", layout="wide")

st.title("🏗️ Professional Geotechnical Density & Moisture Suite")
st.write("Enter direct parameters to instantly generate executive laboratory reports with smooth graphs.")
st.markdown("---")

# Project/Header Info
st.sidebar.header("📋 General Project Information")
project_name = st.sidebar.text_input("Project Name / Site", "Infrastructure Expansion Project")
test_date = st.sidebar.date_input("Test Date")

st.subheader("📥 Data Input (Enter Directly)")
st.write("Fill or edit the values below to prepare the final database:")

# Setup default placeholder data for immediate rendering
default_data = [
    {"Sample ID": "BH-01 (S-1)", "Depth (m)": 1.50, "Moisture Content (%)": 11.20, "Dry Density (g/cm³)": 1.660},
    {"Sample ID": "BH-01 (S-2)", "Depth (m)": 3.00, "Moisture Content (%)": 13.10, "Dry Density (g/cm³)": 1.715},
    {"Sample ID": "BH-02 (S-1)", "Depth (m)": 1.50, "Moisture Content (%)": 14.80, "Dry Density (g/cm³)": 1.740},
    {"Sample ID": "BH-02 (S-2)", "Depth (m)": 2.50, "Moisture Content (%)": 16.50, "Dry Density (g/cm³)": 1.685},
]

# Create data editor so user can freely type, add rows, or delete records easily
df_input = pd.DataFrame(default_data)
edited_df = st.data_editor(
    df_input, 
    num_rows="dynamic", 
    use_container_width=True,
    column_config={
        "Sample ID": st.column_config.TextColumn("Sample ID / Location", required=True),
        "Depth (m)": st.column_config.NumberColumn("Depth (m)", format="%.2f", min_value=0.0),
        "Moisture Content (%)": st.column_config.NumberColumn("Moisture (%)", format="%.2f"),
        "Dry Density (g/cm³)": st.column_config.NumberColumn("Dry Density (g/cm³)", format="%.3f"),
    }
)

# Process values dynamically
if not edited_df.empty and len(edited_df) >= 2:
    avg_moisture = edited_df["Moisture Content (%)"].mean()
    avg_density = edited_df["Dry Density (g/cm³)"].mean()
    
    # Sort data for proper plotting line
    plot_df = edited_df.sort_values(by="Moisture Content (%)")
    X = plot_df["Moisture Content (%)"].values
    Y = plot_df["Dry Density (g/cm³)"].values
else:
    avg_moisture, avg_density = 0.0, 0.0
    X, Y = np.array([]), np.array([])

st.markdown("---")

# Main Dashboard Layout
col_dash, col_graph = st.columns([1, 1.2])

with col_dash:
    st.subheader("📊 Executive Summary")
    st.metric(label="Average Moisture Content", value=f"{avg_moisture:.2f} %")
    st.metric(label="Average Dry Density", value=f"{avg_density:.3f} g/cm³")
    
    st.markdown("### 📋 Screen View Data")
    st.dataframe(edited_df, use_container_width=True)

# Generate HIGH-END Matplotlib Chart dynamically on screen
with col_graph:
    st.subheader("📈 Moisture-Density Relationship Curve")
    fig, ax = plt.subplots(figsize=(6, 4))
    
    # Style Customization (Premium Look)
    navy_dark = '#1a365d'
    navy_light = '#2b6cb0'
    
    if len(X) >= 3:
        # Spline Interpolation for ultra-smooth curve
        X_smooth = np.linspace(X.min(), X.max(), 300)
        spline = make_interp_spline(X, Y, k=2) # 2nd degree spline for natural soil curve
        Y_smooth = spline(X_smooth)
        
        # Plotting the smooth line
        ax.plot(X_smooth, Y_smooth, color=navy_dark, linestyle='-', linewidth=2.5, zorder=3, label="Moisture-Density Flow")
        # Shading area beneath the curve for executive aesthetic
        ax.fill_between(X_smooth, Y_smooth, alpha=0.06, color=navy_light)
        
        # High-contrast premium markers for data points
        ax.scatter(X, Y, color='#e53e3e', s=90, edgecolor='white', linewidth=1.5, zorder=4, label="Laboratory Data")
    elif len(X) == 2:
        # Fallback for just 2 points (straight line)
        ax.plot(X, Y, color=navy_dark, linestyle='-', linewidth=2.5, marker='o', zorder=3, label="Moisture-Density Flow")
        ax.scatter(X, Y, color='#e53e3e', s=90, edgecolor='white', linewidth=1.5, zorder=4, label="Laboratory Data")
    else:
        ax.text(0.5, 0.5, "Enter at least 2 points to generate curve", transform=ax.transAxes, ha="center")
        
    # Advanced Grid & Labels Styling
    ax.set_xlabel("Moisture Content (%)", fontsize=10, fontweight='bold', labelpad=8, color='#2d3748')
    ax.set_ylabel("Dry Density (g/cm³)", fontsize=10, fontweight='bold', labelpad=8, color='#2d3748')
    
    # Soft background grid lines
    ax.grid(True, which='both', linestyle='--', linewidth=0.5, color='#cbd5e0', alpha=0.7)
    
    # Remove top and right spines/borders for a clean modern flat look
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#718096')
    ax.spines['bottom'].set_color('#718096')
    
    ax.legend(loc="upper right", frameon=True, facecolor='#ffffff', edgecolor='#e2e8f0', fontsize=9)
    
    st.pyplot(fig)


# --- 📄 PDF REPORT GENERATION FUNCTION (With Navy Theme & Embedded Smooth Chart) ---
def generate_executive_report(df, proj_name, t_date, avg_m, avg_d, figure):
    pdf = FPDF()
    pdf.add_page()
    
    navy_r, navy_g, navy_b = 26, 54, 93
    
    # Main Heading
    pdf.set_font("Arial", "B", 16)
    pdf.set_text_color(navy_r, navy_g, navy_b) 
    pdf.cell(190, 10, "GEOTECHNICAL LABORATORY TEST REPORT", ln=True, align="L")
    
    # Sub-Heading
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(100, 110, 120) 
    pdf.cell(190, 5, "Material & Core Testing Laboratory", ln=True, align="L")
    pdf.ln(4)
    
    # Boundary Line
    pdf.set_draw_color(navy_r, navy_g, navy_b) 
    pdf.set_line_width(0.6)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)
    
    # Document Title
    pdf.set_font("Arial", "B", 13)
    pdf.set_text_color(navy_r, navy_g, navy_b)
    pdf.cell(190, 7, "LABORATORY DENSITY & MOISTURE REPORT", ln=True)
    pdf.ln(3)
    
    # Meta Information Table
    pdf.set_draw_color(navy_r, navy_g, navy_b)
    pdf.set_font("Arial", "B", 9)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(35, 7, "Project/Site:", border=1, fill=False)
    pdf.set_font("Arial", "", 9)
    pdf.cell(70, 7, f" {proj_name}", border=1)
    
    pdf.set_font("Arial", "B", 9)
    pdf.cell(35, 7, "Test Date:", border=1)
    pdf.set_font("Arial", "", 9)
    pdf.cell(50, 7, f" {str(t_date)}", border=1, ln=True)
    
    pdf.set_font("Arial", "B", 9)
    pdf.cell(35, 7, "Test Standards:", border=1)
    pdf.set_font("Arial", "", 9)
    pdf.cell(70, 7, " ASTM D2216 / D2937", border=1)
    
    pdf.set_font("Arial", "B", 9)
    pdf.cell(35, 7, "Status:", border=1)
    pdf.set_font("Arial", "B", 9)
    pdf.set_text_color(navy_r, navy_g, navy_b)
    pdf.cell(50, 7, " Verified", border=1, ln=True)
    pdf.ln(6)
    
    # Calculated Metrics Boxed Callout
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(190, 7, "SUMMARY OF CORE ENGINEERING METRICS", ln=True)
    pdf.ln(1)
    
    pdf.set_fill_color(240, 244, 248) 
    pdf.rect(10, pdf.get_y(), 190, 15, "F")
    
    pdf.set_font("Arial", "", 9.5)
    pdf.cell(95, 7.5, "  Average Moisture Content:")
    pdf.cell(95, 7.5, "  Average Dry Density:", ln=True)
    
    pdf.set_font("Arial", "B", 11.5)
    pdf.set_text_color(navy_r, navy_g, navy_b)
    pdf.cell(95, 7.5, f"  {avg_m:.2f} %")
    pdf.cell(95, 7.5, f"  {avg_d:.3f} g/cm³", ln=True)
    pdf.ln(6)
    
    # Main Data Table Header
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(190, 7, "FIELD & LABORATORY TEST DATA TABLE", ln=True)
    pdf.ln(1)
    
    col_w = [15, 65, 35, 40, 35]
    pdf.set_font("Arial", "B", 9)
    pdf.set_text_color(255, 255, 255)
    pdf.set_fill_color(navy_r, navy_g, navy_b)
    
    pdf.cell(col_w[0], 8, "Sr. No.", border=1, align="C", fill=True)
    pdf.cell(col_w[1], 8, "Sample ID / Location", border=1, align="C", fill=True)
    pdf.cell(col_w[2], 8, "Depth (m)", border=1, align="C", fill=True)
    pdf.cell(col_w[3], 8, "Moisture Content (%)", border=1, align="C", fill=True)
    pdf.cell(col_w[4], 8, "Dry Density (g/cm³)", border=1, align="C", fill=True, ln=True)
    
    # Data Rows
    pdf.set_font("Arial", "", 9)
    pdf.set_text_color(0, 0, 0)
    pdf.set_draw_color(navy_r, navy_g, navy_b)
    
    for index, row in df.iterrows():
        bg_fill = (index % 2 != 0)
        pdf.set_fill_color(245, 247, 250) 
        
        pdf.cell(col_w[0], 7.5, str(index + 1), border=1, align="C", fill=bg_fill)
        pdf.cell(col_w[1], 7.5, f" {str(row['Sample ID'])}", border=1, align="L", fill=bg_fill)
        pdf.cell(col_w[2], 7.5, f"{float(row['Depth (m)']):.2f}", border=1, align="C", fill=bg_fill)
        pdf.cell(col_w[3], 7.5, f"{float(row['Moisture Content (%)']):.2f}", border=1, align="C", fill=bg_fill)
        pdf.cell(col_w[4], 8, f"{float(row['Dry Density (g/cm³)']):.3f}", border=1, align="C", fill=bg_fill, ln=True)
        
    pdf.ln(5)
    
    # --- INSERT PROFESSIONAL SMOOTH CHART INTO PDF ---
    if len(df) >= 2:
        img_buf = io.BytesIO()
        # Higher DPI for crisp printing in final PDF report
        figure.savefig(img_buf, format='png', dpi=300, bbox_inches='tight')
        img_buf.seek(0)
        
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Arial", "B", 11)
        pdf.cell(190, 6, "LABORATORY MOISTURE-DENSITY SUITE DIAGRAM", ln=True)
        pdf.ln(1)
        
        # Placing graph tightly centered
        pdf.image(img_buf, x=45, y=pdf.get_y(), w=115)
        pdf.ln(72) # create buffer space below chart
    
    # Remarks/Signatures block
    pdf.set_font("Arial", "I", 8)
    pdf.set_text_color(127, 140, 141)
    pdf.cell(190, 4, "* Note: This is an electronically verified quality control output compiled directly from field test logs.", ln=True)
    pdf.ln(15)
    
    # Signatures
    pdf.set_font("Arial", "", 9)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(85, 4, "_______________________", ln=False, align="C")
    pdf.cell(20, 4, "")
    pdf.cell(85, 4, "_______________________", ln=True, align="C")
    
    pdf.set_font("Arial", "B", 8.5)
    pdf.cell(85, 5, "Tested By (Lab Technician)", ln=False, align="C")
    pdf.cell(20, 5, "")
    pdf.cell(85, 5, "Verified By (Senior Geotechnical Engineer)", ln=True, align="C")
    
    return pdf.output()


# Action Button in Sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("🖨️ Report Actions")

try:
    pdf_bytes = generate_executive_report(edited_df, project_name, test_date, avg_moisture, avg_density, fig)
    st.sidebar.download_button(
        label="📥 Download Executive PDF Report",
        data=bytes(pdf_bytes),
        file_name=f"Geotechnical_Laboratory_Report_{test_date}.pdf",
        mime="application/pdf"
    )
    st.sidebar.success("Ready for export!")
except Exception as e:
    st.sidebar.error(f"Error compilation: {e}")