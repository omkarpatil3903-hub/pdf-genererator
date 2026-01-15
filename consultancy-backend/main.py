"""
Consultancy Backend - FastAPI Application
==========================================
This module provides the main FastAPI application for consultancy analysis.
It uses Google's Gemini AI (gemini-2.0-flash) to analyze client documents,
questionnaires, and observations to generate strategic insights.

Endpoints:
    POST /analyze - Analyzes consultancy input and returns structured JSON response
"""

import os
import json
import re
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env file
load_dotenv()

# Configure Gemini API using new google-genai SDK
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY or GOOGLE_API_KEY == "your_gemini_api_key_here":
    print("⚠️  WARNING: GOOGLE_API_KEY not configured. Please update your .env file.")
    client = None
else:
    client = genai.Client(api_key=GOOGLE_API_KEY)

# Initialize FastAPI app
app = FastAPI(
    title="Consultancy Analysis API",
    description="API for analyzing consultancy documents using Gemini AI",
    version="1.0.0"
)

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Pydantic Models
# ============================================================================

class ConsultancyInput(BaseModel):
    """
    Input model for consultancy analysis endpoint.
    
    Attributes:
        client_docs: Client-provided documents and information
        questionnaire: Responses from client questionnaire
        observations: Consultant's observations and notes
    """
    client_docs: str = Field(..., description="Client-provided documents and information")
    questionnaire: str = Field(..., description="Responses from client questionnaire")
    observations: str = Field(..., description="Consultant's observations and notes")


class ChartDataItem(BaseModel):
    """Individual data point for chart visualization."""
    label: str
    value: float


class AnalysisResponse(BaseModel):
    """
    Response model for the analysis endpoint.
    
    Attributes:
        executive_summary: High-level summary of the analysis
        strategic_observations: List of strategic insights and recommendations
        mermaid_code: Mermaid diagram code with handDrawn theme
        chart_data: Array of data points for chart visualization
    """
    executive_summary: str
    strategic_observations: List[str]
    mermaid_code: str
    chart_data: List[ChartDataItem]


# ============================================================================
# Gemini AI Configuration
# ============================================================================

# System instruction for Gemini to ensure consistent JSON output
SYSTEM_INSTRUCTION = """You are a strategic business consultant AI assistant. 
Your task is to analyze client documents, questionnaire responses, and consultant observations 
to provide strategic insights and recommendations.

You MUST respond with a valid JSON object containing exactly these fields:
1. "executive_summary": A concise paragraph summarizing the key findings and overall assessment
2. "strategic_observations": An array of 3-5 strategic observations or recommendations as strings
3. "mermaid_code": A Mermaid diagram code that visualizes the business process, strategy, or organizational structure. 
   IMPORTANT: Always prefix the mermaid code with: %%{init: {'theme': 'base', 'look': 'handDrawn'}}%%
   CRITICAL: If node labels contain parentheses (), brackets [], or special characters, you MUST wrap the label in double quotes. 
   Example: Use id["Label (Details)"] instead of id[Label (Details)].
4. "chart_data": An array of objects, each with "label" (string) and "value" (number) for data visualization

Ensure your response is ONLY the JSON object, with no additional text, markdown formatting, or code blocks.
The mermaid diagram should be relevant to the analysis and use flowchart, mindmap, or other appropriate diagram types.
"""


def parse_gemini_response(response_text: str) -> dict:
    """
    Parse and validate Gemini's response to extract JSON data.
    
    Args:
        response_text: Raw response text from Gemini
        
    Returns:
        Parsed JSON dictionary
        
    Raises:
        ValueError: If response cannot be parsed as valid JSON
    """
    # Clean the response - remove markdown code blocks if present
    cleaned_text = response_text.strip()
    
    # Remove ```json ... ``` wrapper if present
    if cleaned_text.startswith("```"):
        # Find the first newline after ``` and the last ```
        json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', cleaned_text, re.DOTALL)
        if json_match:
            cleaned_text = json_match.group(1).strip()
    
    try:
        parsed_data = json.loads(cleaned_text)
        
        # Validate required fields
        required_fields = ["executive_summary", "strategic_observations", "mermaid_code", "chart_data"]
        for field in required_fields:
            if field not in parsed_data:
                raise ValueError(f"Missing required field: {field}")
        
        # Ensure mermaid_code has the required prefix
        mermaid_prefix = "%%{init: {'theme': 'base', 'look': 'handDrawn'}}%%"
        if not parsed_data["mermaid_code"].startswith(mermaid_prefix):
            parsed_data["mermaid_code"] = mermaid_prefix + "\n" + parsed_data["mermaid_code"]
        
        return parsed_data
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON response: {str(e)}")


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Consultancy Analysis API",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint that also verifies Gemini API connectivity.
    """
    api_status = "configured" if GOOGLE_API_KEY and GOOGLE_API_KEY != "your_gemini_api_key_here" else "not_configured"
    return {
        "status": "healthy",
        "gemini_api": api_status
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_consultancy(input_data: ConsultancyInput):
    """
    Analyze consultancy input using Gemini AI.
    
    This endpoint takes client documents, questionnaire responses, and consultant
    observations, sends them to Gemini for analysis, and returns structured
    strategic insights including an executive summary, observations, diagram code,
    and chart data.
    
    Args:
        input_data: ConsultancyInput containing client_docs, questionnaire, and observations
        
    Returns:
        AnalysisResponse with executive_summary, strategic_observations, mermaid_code, and chart_data
        
    Raises:
        HTTPException: If API key not configured or Gemini API fails
    """
    # Validate client is configured
    if client is None:
        raise HTTPException(
            status_code=500,
            detail="GOOGLE_API_KEY not configured. Please update your .env file."
        )
    
    # Prepare the prompt
    user_prompt = f"""Please analyze the following consultancy information and provide strategic insights:

## Client Documents
{input_data.client_docs}

## Questionnaire Responses
{input_data.questionnaire}

## Consultant Observations
{input_data.observations}

Provide your analysis as a JSON object with executive_summary, strategic_observations, mermaid_code, and chart_data.
"""

    try:
        # Generate response using new google-genai SDK
        # Using gemini-2.5-flash with full model path
        response = client.models.generate_content(
            model="models/gemini-2.5-flash",
            contents=user_prompt,
            config=genai.types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION
            )
        )
        
        # Parse and validate the response
        parsed_response = parse_gemini_response(response.text)
        
        # Convert chart_data to proper format
        chart_data = [
            ChartDataItem(label=item["label"], value=item["value"])
            for item in parsed_response["chart_data"]
        ]
        
        return AnalysisResponse(
            executive_summary=parsed_response["executive_summary"],
            strategic_observations=parsed_response["strategic_observations"],
            mermaid_code=parsed_response["mermaid_code"],
            chart_data=chart_data
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse Gemini response: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Gemini API error: {str(e)}"
        )


@app.post("/generate-pdf")
async def generate_pdf(analysis_data: AnalysisResponse):
    """
    Generate a PDF report from analysis data.
    
    Args:
        analysis_data: AnalysisResponse containing the Gemini analysis results
        
    Returns:
        PDF file as binary response
    """
    import tempfile
    import os as os_module
    from fastapi.responses import FileResponse
    from utils.pdf_manager import ConsultancyPDF
    
    try:
        # Create temporary file for PDF
        temp_dir = tempfile.gettempdir()
        pdf_path = os_module.path.join(temp_dir, f"consultancy_report_{id(analysis_data)}.pdf")
        
        # Convert Pydantic model to dict
        data_dict = {
            "executive_summary": analysis_data.executive_summary,
            "strategic_observations": analysis_data.strategic_observations,
            "mermaid_code": analysis_data.mermaid_code,
            "chart_data": [{"label": item.label, "value": item.value} for item in analysis_data.chart_data]
        }
        
        # Generate PDF
        pdf = ConsultancyPDF(
            report_title="Strategic Analysis Report",
            company_name="Consultancy AI"
        )
        pdf.generate_report(data_dict, output_path=pdf_path)
        
        # Return file response
        return FileResponse(
            path=pdf_path,
            filename="consultancy_report.pdf",
            media_type="application/pdf"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"PDF generation error: {str(e)}"
        )


# ============================================================================
# Development Server
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Consultancy Analysis API...")
    print("📍 API docs available at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
