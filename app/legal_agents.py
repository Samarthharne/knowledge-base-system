import os
import google.generativeai as genai
from typing import Dict, List, Optional
from app.vector_store import VectorStore
import json


class LegalAgent:
    """
    Base class for legal document analysis agents using Google Gemini
    """
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable is not set")
        
        genai.configure(api_key=api_key)
        # Try newer model names first, fallback to older ones
        # Based on available models from API: models/gemini-2.5-flash, models/gemini-2.0-flash, etc.
        model_names = [
            'models/gemini-2.0-flash',      # Latest fast model (with models/ prefix)
            'models/gemini-1.5-flash',       # Stable fast model
            'models/gemini-2.5-flash',       # Newest model
            'gemini-2.0-flash',             # Try without prefix
            'gemini-1.5-flash',             # Try without prefix
            'models/gemini-pro-latest'       # Fallback
        ]
        self.model = None
        last_error = None
        for model_name in model_names:
            try:
                self.model = genai.GenerativeModel(model_name)
                break
            except Exception as e:
                last_error = e
                continue
        
        if self.model is None:
            raise ValueError(f"Could not initialize Gemini model. Tried: {model_names}. Last error: {last_error}")
    
    def _get_document_context(self, document_id: Optional[str] = None, max_chunks: int = 20) -> str:
        """
        Get document context from vector store
        """
        # Get all documents or specific document
        all_data = self.vector_store.collection.get()
        
        if not all_data['documents']:
            return ""
        
        # Filter by document_id if provided
        chunks = []
        if document_id:
            for i, metadata in enumerate(all_data['metadatas']):
                if metadata.get('document_id') == document_id:
                    chunks.append(all_data['documents'][i])
        else:
            chunks = all_data['documents'][:max_chunks]
        
        return "\n\n".join(chunks[:max_chunks])


class RiskAnalysisAgent(LegalAgent):
    """
    Agent specialized in risk analysis of legal documents
    """
    
    def analyze_risks(self, document_id: Optional[str] = None) -> Dict:
        """
        Analyze risks in the legal document
        """
        context = self._get_document_context(document_id)
        
        if not context:
            return {"error": "No documents found"}
        
        prompt = f"""You are a legal risk analysis expert. Analyze the following legal document and identify:

1. **High-Risk Areas**: Critical clauses or terms that pose significant legal or financial risks
2. **Medium-Risk Areas**: Terms that require careful review or negotiation
3. **Low-Risk Areas**: Standard or favorable terms
4. **Risk Categories**: 
   - Financial risks (penalties, fees, payment terms)
   - Legal risks (liability, indemnification, warranties)
   - Operational risks (termination, breach conditions)
   - Compliance risks (regulatory, data protection)
5. **Recommendations**: Specific actions to mitigate identified risks

Document Content:
{context}

Provide a comprehensive risk analysis in JSON format with the following structure:
{{
    "high_risks": [{{"risk": "...", "location": "...", "severity": "...", "recommendation": "..."}}],
    "medium_risks": [{{"risk": "...", "location": "...", "severity": "...", "recommendation": "..."}}],
    "low_risks": [{{"risk": "...", "location": "...", "severity": "...", "recommendation": "..."}}],
    "summary": "...",
    "overall_risk_level": "High/Medium/Low"
}}"""

        try:
            response = self.model.generate_content(prompt)
            result_text = response.text
            
            # Try to extract JSON from response
            if "```json" in result_text:
                json_start = result_text.find("```json") + 7
                json_end = result_text.find("```", json_start)
                result_text = result_text[json_start:json_end].strip()
            elif "```" in result_text:
                json_start = result_text.find("```") + 3
                json_end = result_text.find("```", json_start)
                result_text = result_text[json_start:json_end].strip()
            
            result = json.loads(result_text)
            return result
        except Exception as e:
            return {
                "error": f"Error analyzing risks: {str(e)}",
                "raw_response": response.text if 'response' in locals() else None
            }


class KeyHighlightsAgent(LegalAgent):
    """
    Agent specialized in extracting key highlights from legal documents
    """
    
    def extract_highlights(self, document_id: Optional[str] = None) -> Dict:
        """
        Extract key highlights from the legal document
        """
        context = self._get_document_context(document_id)
        
        if not context:
            return {"error": "No documents found"}
        
        prompt = f"""You are a legal document analyst. Extract key highlights from the following legal document:

1. **Important Dates**: Deadlines, effective dates, expiration dates
2. **Key Parties**: Names and roles of parties involved
3. **Financial Terms**: Payment amounts, fees, penalties, financial obligations
4. **Key Obligations**: Main responsibilities of each party
5. **Termination Conditions**: How and when the agreement can be terminated
6. **Important Clauses**: Critical clauses that parties should be aware of
7. **Compliance Requirements**: Regulatory or compliance obligations
8. **Dispute Resolution**: How disputes will be resolved

Document Content:
{context}

Provide a structured summary in JSON format:
{{
    "important_dates": ["..."],
    "key_parties": ["..."],
    "financial_terms": ["..."],
    "key_obligations": ["..."],
    "termination_conditions": ["..."],
    "important_clauses": ["..."],
    "compliance_requirements": ["..."],
    "dispute_resolution": "..."
}}"""

        try:
            response = self.model.generate_content(prompt)
            result_text = response.text
            
            # Try to extract JSON from response
            if "```json" in result_text:
                json_start = result_text.find("```json") + 7
                json_end = result_text.find("```", json_start)
                result_text = result_text[json_start:json_end].strip()
            elif "```" in result_text:
                json_start = result_text.find("```") + 3
                json_end = result_text.find("```", json_start)
                result_text = result_text[json_start:json_end].strip()
            
            result = json.loads(result_text)
            return result
        except Exception as e:
            return {
                "error": f"Error extracting highlights: {str(e)}",
                "raw_response": response.text if 'response' in locals() else None
            }


class SummaryAgent(LegalAgent):
    """
    Agent specialized in creating comprehensive summaries of legal documents
    """
    
    def generate_summary(self, document_id: Optional[str] = None) -> Dict:
        """
        Generate a comprehensive summary of the legal document
        """
        context = self._get_document_context(document_id)
        
        if not context:
            return {"error": "No documents found"}
        
        prompt = f"""You are a legal document summarization expert. Create a comprehensive, easy-to-understand summary of the following legal document.

The summary should:
1. Be written in plain language (demystify legal jargon)
2. Explain what the document is about
3. Identify the main purpose and objectives
4. Highlight the most important terms and conditions
5. Explain key legal concepts in simple terms
6. Provide a clear overview that a non-legal professional can understand

Document Content:
{context}

Provide a summary in JSON format:
{{
    "document_type": "...",
    "purpose": "...",
    "executive_summary": "...",
    "main_sections": [
        {{
            "section": "...",
            "description": "..."
        }}
    ],
    "key_points": ["..."],
    "plain_language_explanation": "..."
}}"""

        try:
            response = self.model.generate_content(prompt)
            result_text = response.text
            
            # Try to extract JSON from response
            if "```json" in result_text:
                json_start = result_text.find("```json") + 7
                json_end = result_text.find("```", json_start)
                result_text = result_text[json_start:json_end].strip()
            elif "```" in result_text:
                json_start = result_text.find("```") + 3
                json_end = result_text.find("```", json_start)
                result_text = result_text[json_start:json_end].strip()
            
            result = json.loads(result_text)
            return result
        except Exception as e:
            return {
                "error": f"Error generating summary: {str(e)}",
                "raw_response": response.text if 'response' in locals() else None
            }


class ClausesAgent(LegalAgent):
    """
    Agent specialized in extracting and analyzing clauses from legal documents
    """
    
    def extract_clauses(self, document_id: Optional[str] = None) -> Dict:
        """
        Extract and analyze clauses from the legal document
        """
        context = self._get_document_context(document_id)
        
        if not context:
            return {"error": "No documents found"}
        
        prompt = f"""You are a legal clauses extraction expert. Extract and analyze all important clauses from the following legal document.

For each clause, provide:
1. Clause name/title
2. Location in document (if identifiable)
3. Plain language explanation
4. Key terms and conditions
5. Implications for each party
6. Potential concerns or negotiation points

Document Content:
{context}

Provide a structured analysis in JSON format:
{{
    "clauses": [
        {{
            "name": "...",
            "location": "...",
            "description": "...",
            "key_terms": ["..."],
            "implications": "...",
            "concerns": ["..."],
            "type": "Financial/Legal/Operational/Compliance"
        }}
    ],
    "total_clauses": 0,
    "critical_clauses": ["..."]
}}"""

        try:
            response = self.model.generate_content(prompt)
            result_text = response.text
            
            # Try to extract JSON from response
            if "```json" in result_text:
                json_start = result_text.find("```json") + 7
                json_end = result_text.find("```", json_start)
                result_text = result_text[json_start:json_end].strip()
            elif "```" in result_text:
                json_start = result_text.find("```") + 3
                json_end = result_text.find("```", json_start)
                result_text = result_text[json_start:json_end].strip()
            
            result = json.loads(result_text)
            return result
        except Exception as e:
            return {
                "error": f"Error extracting clauses: {str(e)}",
                "raw_response": response.text if 'response' in locals() else None
            }

