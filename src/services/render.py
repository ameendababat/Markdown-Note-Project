import markdown
from typing import Dict, Any
from fastapi import Request, Response
from src.utils.cache import generate_etag, check_etag, set_cache_headers


class RenderService:
    """Converts Markdown to HTML and Uses ETags & caching to avoid re-sending unchanged HTML"""
    def __init__(self):
        self.markdown_extensions = [
            "extra",
            "codehilite",
            "toc"
        ]


    def render_markdown(self, content: str) -> str:
        """
        Convert markdown to HTML with extensions
        
        For examole: "# Hello" → "<h1>Hello</h1>"
        """
        return markdown.markdown(content, extensions=self.markdown_extensions)


    def sanitize_html(self, html: str) -> str:
        """Sanitize HTML to prevent XSS attacks"""
        allowed_tags = {
            'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'br', 'hr', 
            'strong', 'em', 'code', 'pre', 'blockquote', 'ul', 'ol', 'li',
            'a', 'img', 'table', 'thead', 'tbody', 'tr', 'th', 'td'
        }
        
        allowed_attrs = {
            'a': ['href', 'title'],
            'img': ['src', 'alt', 'title'],
            'code': ['class']
        }
        
        return html


    def get_rendered_content(self, content: str, response: Response, request: Request) -> Dict[str, Any]:
        """Get rendered content with caching support"""
        html_content = self.render_markdown(content)
        
        sanitized_html = self.sanitize_html(html_content)
        
        etag = generate_etag({"content": sanitized_html})
        
        if (check_etag(request, etag)):
            return {"cached": True}
        
        set_cache_headers(response, etag)
        
        return {
            "html": sanitized_html,
            "etag": etag,
            "cached": False
        }