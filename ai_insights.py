"""
AI-powered insights using Cohere.
Store this as: server/ai_insights.py
"""

import cohere
from typing import Dict, Any
from datetime import datetime

class AIInsightsGenerator:
    """Generate AI-powered insights using Cohere"""
    
    def __init__(self, cohere_api_key: str):
        self.co = cohere.Client(cohere_api_key)
    
    def generate_insights(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate AI insights and recommendations"""
        
        prompt = self._create_prompt(analysis_data)
        
        try:
            response = self.co.chat(
                message=prompt,
                model="command-r-plus-08-2024",  # Updated model name
                temperature=0.3
            )
            
            ai_insights = {
                "summary": response.text,
                "recommendations": self._extract_recommendations(response.text),
                "generated_at": datetime.now().isoformat()
            }
            
            return ai_insights
            
        except Exception as e:
            return {
                "summary": "AI analysis unavailable",
                "recommendations": [],
                "error": str(e)
            }
    
    def _create_prompt(self, data: Dict[str, Any]) -> str:
        """Create a prompt for the AI"""
        
        prompt = "Analyze this business data and provide insights:\n\n"
        
        if "metadata" in data:
            prompt += f"Dataset: {data['metadata']['total_records']} records\n"
            if data['metadata'].get('date_range'):
                prompt += f"Period: {data['metadata']['date_range']['start']} to {data['metadata']['date_range']['end']}\n"
        
        if "insights" in data and "revenue" in data["insights"]:
            rev = data["insights"]["revenue"]
            prompt += f"\nRevenue: ${rev['total_revenue']:,.2f} total, ${rev['average_transaction']:,.2f} avg\n"
        
        if "trends" in data and "growth_rate_percent" in data["trends"]:
            prompt += f"Growth rate: {data['trends']['growth_rate_percent']:.1f}%\n"
        
        prompt += "\nProvide: 1) Brief summary of business health, 2) Three actionable recommendations."
        
        return prompt
    
    def _extract_recommendations(self, text: str) -> list:
        """Extract recommendations from AI response"""
        lines = text.split('\n')
        recommendations = []
        
        for line in lines:
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                clean_line = line.lstrip('0123456789.-•) ').strip()
                if len(clean_line) > 20:
                    recommendations.append(clean_line)
        
        return recommendations[:5]