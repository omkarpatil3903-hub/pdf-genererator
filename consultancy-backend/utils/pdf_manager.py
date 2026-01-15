"""
PDF Manager Module
==================
This module provides PDF generation capabilities for consultancy reports
using FPDF2 library.

Classes:
    ConsultancyPDF - Main class for generating consultancy report PDFs
"""

from fpdf import FPDF
from typing import List, Dict, Any, Optional
from datetime import datetime
import os


class ConsultancyPDF(FPDF):
    """
    A class for generating consultancy report PDFs using FPDF2.
    
    This class extends FPDF to provide custom styling and layout
    for professional consultancy reports including executive summaries,
    strategic observations, diagrams, and charts.
    """
    
    def __init__(self, report_title: str = "Consultancy Report", company_name: str = ""):
        """
        Initialize ConsultancyPDF with custom settings.
        
        Args:
            report_title: Title displayed on the report cover
            company_name: Client company name for the report
        """
        super().__init__()
        self.report_title = report_title
        self.company_name = company_name
        self.generated_date = datetime.now().strftime("%B %d, %Y")
        
        # Set document properties
        self.set_auto_page_break(auto=True, margin=25)
        self.set_margins(left=20, top=20, right=20)
        
    def header(self):
        """Generate page header with report title and page number."""
        if self.page_no() > 1:
            self.set_font("Helvetica", "B", 9)
            self.set_text_color(100, 100, 100)
            self.cell(0, 8, self.report_title, align="L", new_x="LEFT")
            self.cell(0, 8, f"Page {self.page_no()}", align="R")
            self.ln(12)
    
    def footer(self):
        """Generate page footer with date and confidentiality notice."""
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Generated: {self.generated_date} | Confidential", align="C")
    
    def add_cover_page(self):
        """Add a professional cover page to the report."""
        self.add_page()
        
        # Blue header bar
        self.set_fill_color(37, 99, 235)  # Blue-600
        self.rect(0, 0, 210, 60, style="F")
        
        # Title on blue background
        self.set_y(20)
        self.set_font("Helvetica", "B", 32)
        self.set_text_color(255, 255, 255)
        self.cell(0, 15, self.report_title, align="C", new_x="LMARGIN", new_y="NEXT")
        
        # Subtitle
        self.set_font("Helvetica", "", 14)
        self.cell(0, 10, "Strategic Analysis Report", align="C")
        
        # Company name section
        self.set_y(100)
        self.set_text_color(33, 37, 41)
        if self.company_name:
            self.set_font("Helvetica", "", 14)
            self.set_text_color(100, 100, 100)
            self.cell(0, 10, "Prepared for:", align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_font("Helvetica", "B", 20)
            self.set_text_color(33, 37, 41)
            self.cell(0, 15, self.company_name, align="C", new_x="LMARGIN", new_y="NEXT")
        
        # Date
        self.set_y(160)
        self.set_font("Helvetica", "", 12)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, self.generated_date, align="C")
        
        # Footer line
        self.set_y(250)
        self.set_font("Helvetica", "I", 10)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, "Powered by Consultancy AI", align="C")
    
    def add_section_title(self, title: str, emoji: str = ""):
        """Add a styled section title with optional emoji."""
        self.ln(8)
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(37, 99, 235)  # Blue-600
        display_title = f"{emoji} {title}" if emoji else title
        self.cell(0, 12, display_title, new_x="LMARGIN", new_y="NEXT")
        
        # Blue underline
        self.set_draw_color(37, 99, 235)
        self.set_line_width(0.8)
        self.line(20, self.get_y(), 100, self.get_y())
        self.ln(10)
    
    def add_executive_summary(self, summary: str):
        """Add the executive summary section."""
        self.add_page()
        self.add_section_title("Executive Summary", "📋")
        
        # Summary box
        self.set_fill_color(248, 250, 252)  # Slate-50
        self.set_draw_color(226, 232, 240)  # Slate-200
        
        x = self.get_x()
        y = self.get_y()
        
        # Calculate height needed
        self.set_font("Helvetica", "", 11)
        self.set_text_color(51, 65, 85)  # Slate-700
        
        # Add padding
        self.set_xy(x + 5, y + 5)
        self.multi_cell(160, 7, summary)
        
        end_y = self.get_y() + 5
        self.rect(x, y, 170, end_y - y, style="D")
        self.set_y(end_y + 5)
    
    def add_strategic_observations(self, observations: List[str]):
        """Add the strategic observations section with numbered items."""
        self.add_section_title("Strategic Observations", "💡")
        
        for i, observation in enumerate(observations, 1):
            # Number circle
            self.set_fill_color(37, 99, 235)  # Blue-600
            x = self.get_x()
            y = self.get_y()
            self.ellipse(x, y, 8, 8, style="F")
            
            # Number in circle
            self.set_font("Helvetica", "B", 9)
            self.set_text_color(255, 255, 255)
            self.set_xy(x, y + 1)
            self.cell(8, 6, str(i), align="C")
            
            # Observation text
            self.set_xy(x + 12, y)
            self.set_font("Helvetica", "", 11)
            self.set_text_color(51, 65, 85)
            self.multi_cell(155, 7, observation)
            self.ln(4)
    
    def add_mermaid_code_section(self, mermaid_code: str):
        """Add the mermaid diagram code as formatted text."""
        self.add_section_title("Process Diagram Code", "📊")
        
        self.set_font("Helvetica", "I", 10)
        self.set_text_color(100, 100, 100)
        self.multi_cell(0, 6, "The following Mermaid code can be rendered at mermaid.live or in the web interface:")
        self.ln(5)
        
        # Code box
        self.set_fill_color(30, 41, 59)  # Slate-800
        self.set_text_color(248, 250, 252)  # Slate-50
        self.set_font("Courier", "", 9)
        
        x = self.get_x()
        y = self.get_y()
        
        # Clean the mermaid code for display
        clean_code = mermaid_code.replace("%%{init:", "\n%%{init:").strip()
        
        self.set_xy(x + 5, y + 5)
        self.multi_cell(160, 5, clean_code)
        
        end_y = self.get_y() + 5
        self.set_fill_color(30, 41, 59)
        self.rect(x, y, 170, end_y - y, style="F")
        
        # Re-render text on top
        self.set_xy(x + 5, y + 5)
        self.set_text_color(248, 250, 252)
        self.multi_cell(160, 5, clean_code)
        
        self.set_y(end_y + 10)
    
    def add_chart_data_table(self, chart_data: List[Dict[str, Any]]):
        """Add a professional data table for the chart data."""
        self.add_section_title("Impact Analysis Data", "📈")
        
        if not chart_data:
            self.set_font("Helvetica", "I", 11)
            self.set_text_color(100, 100, 100)
            self.cell(0, 10, "No chart data available.")
            return
        
        # Table header
        self.set_font("Helvetica", "B", 11)
        self.set_fill_color(37, 99, 235)  # Blue-600
        self.set_text_color(255, 255, 255)
        self.cell(100, 12, "Category", border=1, fill=True, align="C")
        self.cell(70, 12, "Value", border=1, fill=True, align="C")
        self.ln()
        
        # Table rows with alternating colors
        self.set_font("Helvetica", "", 11)
        fill = False
        
        for item in chart_data:
            if fill:
                self.set_fill_color(248, 250, 252)  # Slate-50
            else:
                self.set_fill_color(255, 255, 255)
            
            self.set_text_color(51, 65, 85)
            label = str(item.get("label", ""))
            value = str(item.get("value", ""))
            
            self.cell(100, 10, label, border=1, fill=True)
            self.cell(70, 10, value, border=1, fill=True, align="R")
            self.ln()
            fill = not fill
        
        # Visual bar representation
        self.ln(10)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(33, 37, 41)
        self.cell(0, 10, "Visual Representation:", new_x="LMARGIN", new_y="NEXT")
        self.ln(5)
        
        max_value = max((item.get("value", 0) for item in chart_data), default=1)
        if max_value == 0:
            max_value = 1
            
        colors = [
            (59, 130, 246),   # Blue
            (16, 185, 129),   # Green
            (245, 158, 11),   # Amber
            (239, 68, 68),    # Red
            (139, 92, 246),   # Purple
            (6, 182, 212),    # Cyan
        ]
        
        for i, item in enumerate(chart_data):
            label = str(item.get("label", ""))[:20]
            value = float(item.get("value", 0))
            bar_width = (value / max_value) * 100
            
            color = colors[i % len(colors)]
            self.set_fill_color(*color)
            
            # Label
            self.set_font("Helvetica", "", 9)
            self.set_text_color(51, 65, 85)
            self.cell(40, 8, label)
            
            # Bar
            x = self.get_x()
            y = self.get_y()
            self.rect(x, y + 1, bar_width, 6, style="F")
            
            # Value
            self.set_x(x + 105)
            self.set_font("Helvetica", "B", 9)
            self.cell(20, 8, str(item.get("value", "")), align="R")
            self.ln(10)
    
    def generate_report(
        self,
        analysis_data: Dict[str, Any],
        diagram_image_path: Optional[str] = None,
        chart_image_path: Optional[str] = None,
        output_path: str = "consultancy_report.pdf"
    ) -> str:
        """
        Generate a complete consultancy report PDF from analysis data.
        
        Args:
            analysis_data: Dictionary containing Gemini analysis results
            diagram_image_path: Optional path to pre-rendered diagram image
            chart_image_path: Optional path to pre-rendered chart image
            output_path: File path for the output PDF
            
        Returns:
            Path to the generated PDF file
        """
        # Cover page
        self.add_cover_page()
        
        # Executive Summary
        summary = analysis_data.get("executive_summary", "No summary available.")
        self.add_executive_summary(summary)
        
        # Strategic Observations
        observations = analysis_data.get("strategic_observations", [])
        if observations:
            self.add_strategic_observations(observations)
        
        # Mermaid Code Section
        mermaid_code = analysis_data.get("mermaid_code", "")
        if mermaid_code:
            self.add_page()
            self.add_mermaid_code_section(mermaid_code)
        
        # Chart Data Table
        chart_data = analysis_data.get("chart_data", [])
        if chart_data:
            self.add_page()
            self.add_chart_data_table(chart_data)
        
        # Save PDF
        self.output(output_path)
        
        return output_path


# Testing
if __name__ == "__main__":
    sample_data = {
        "executive_summary": "This is a sample executive summary for testing the PDF generation. "
                            "The analysis reveals significant opportunities for operational improvement "
                            "and strategic repositioning in the current market landscape.",
        "strategic_observations": [
            "Current operational processes show room for 30% efficiency improvement",
            "Market positioning needs realignment with emerging customer segments",
            "Technology infrastructure requires modernization to support growth",
            "Talent acquisition strategy should focus on digital capabilities"
        ],
        "mermaid_code": "%%{init: {'theme': 'base', 'look': 'handDrawn'}}%%\nflowchart TD\n    A[Start] --> B[Process]\n    B --> C[End]",
        "chart_data": [
            {"label": "Revenue Growth", "value": 25},
            {"label": "Cost Reduction", "value": 15},
            {"label": "Market Share", "value": 8},
            {"label": "Customer Satisfaction", "value": 92}
        ]
    }
    
    pdf = ConsultancyPDF(
        report_title="Strategic Analysis Report",
        company_name="Sample Corp"
    )
    
    output_file = pdf.generate_report(sample_data, output_path="test_report.pdf")
    print(f"✅ Test PDF generated: {output_file}")
