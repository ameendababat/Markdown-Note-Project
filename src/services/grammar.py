import requests
from typing import List, Dict, Any
from src.config.settings import LANGUAGETOOL_URL


class GrammarService:
    def __init__(self):
        self.api_url = LANGUAGETOOL_URL


    def check_grammar(self, text: str, language: str = "en-US") -> List[Dict[str, Any]]:
        """Check grammar using LanguageTool API"""
        try:
            response = requests.post(
                self.api_url,
                data={
                    "text": text,
                    "language": language
                },
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("matches", [])
            else:
                return []
        except requests.RequestException:
            return []


    def format_grammar_issues(self, issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format grammar issues for storage and display"""
        
        formatted_issues = []
        
        for issue in issues:
            formatted_issue = {
                "message": issue.get("message", ""),
                "short_message": issue.get("shortMessage", ""),
                "replacements": [r.get("value", "") for r in issue.get("replacements", [])],# suggestions 
                "offset": issue.get("offset", 0),
                "length": issue.get("length", 0),
                "rule_id": issue.get("rule", {}).get("id", ""),
                "rule_description": issue.get("rule", {}).get("description", "")
            }
            formatted_issues.append(formatted_issue)
            
        return formatted_issues


    def apply_fixes(self, text: str, issues: List[Dict[str, Any]]) -> str:
        """Apply suggested fixes to text"""
        
        sorted_issues = sorted(issues, key=lambda x: x['offset'], reverse=True)
        
        for issue in sorted_issues:
            if issue.get("replacements"):
                # use the first replacement suggestion
                replacement = issue["replacements"][0]
                start = issue["offset"]
                end = issue["offset"] + issue["length"]
                text = text[:start] + replacement  + text[end:]
                
        return text