import json
from typing import Dict, Any

class BaseReport:
    """
    Base class for rendering reports.
    Takes data from workflows and knowledge base, processes into JSON,
    and provides a method to render to HTML via Jinja2 (if jinja2 is installed).
    """
    def __init__(self, raw_data: Dict[str, Any]):
        self.raw_data = raw_data
        self.processed_data = self._process_data(raw_data)

    def _process_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Override in subclasses to process data into a standard format."""
        return data

    def to_json(self) -> str:
        return json.dumps(self.processed_data, indent=2)

    def to_html(self, template_str: str) -> str:
        """
        Renders HTML from Jinja2 template.
        Requires jinja2 package.
        """
        try:
            from jinja2 import Template
        except ImportError:
            return "<html><body><h1>Error: Jinja2 is required to render HTML reports.</h1></body></html>"
        
        template = Template(template_str)
        return template.render(**self.processed_data)
