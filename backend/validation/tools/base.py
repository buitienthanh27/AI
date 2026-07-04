from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseTool(ABC):
    @abstractmethod
    async def execute(self, data: Dict[str, Any], config: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tool validation logic.
        Returns a dictionary containing at least:
        - success: bool
        - message: str (optional)
        - risk_flag: Dict (optional)
        """
        pass
