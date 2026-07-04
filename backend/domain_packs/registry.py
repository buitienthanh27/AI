import os
import importlib
import logging
import inspect
from typing import Dict, Any, Type, Optional
from rag.interfaces.domain_agent import BaseDomainAgent
from rag.interfaces.retriever import BaseRetriever
from rag.interfaces.llm import BaseLLMProvider

logger = logging.getLogger(__name__)

class DomainRegistry:
    """
    Tự động tìm kiếm và nạp các Domain Agent từ thư mục domain_packs/.
    """
    
    def __init__(self, retriever: BaseRetriever, llm_provider: BaseLLMProvider):
        self.retriever = retriever
        self.llm_provider = llm_provider
        self._agents: Dict[str, BaseDomainAgent] = {}
        self._load_agents()

    def _load_agents(self):
        """Quét thư mục domain_packs và nạp các agent hợp lệ."""
        base_dir = os.path.dirname(__file__)
        
        for item in os.listdir(base_dir):
            item_path = os.path.join(base_dir, item)
            
            # Chỉ xét các thư mục không bắt đầu bằng _
            if os.path.isdir(item_path) and not item.startswith("_"):
                agent_file = os.path.join(item_path, "agent.py")
                if os.path.exists(agent_file):
                    self._register_agent_from_module(item)

    def _register_agent_from_module(self, domain_name: str):
        """Load module và tìm class kế thừa BaseDomainAgent."""
        module_name = f"domain_packs.{domain_name}.agent"
        try:
            module = importlib.import_module(module_name)
            
            # Tìm class kế thừa BaseDomainAgent
            for name, obj in inspect.getmembers(module, inspect.isclass):
                if issubclass(obj, BaseDomainAgent) and obj is not BaseDomainAgent:
                    logger.info(f"Đã nạp Domain Agent: {name} cho domain '{domain_name}'")
                    # Khởi tạo agent với dependencies
                    agent_instance = obj(retriever=self.retriever, llm_provider=self.llm_provider)
                    
                    if agent_instance.name != domain_name:
                        logger.warning(f"Tên agent '{agent_instance.name}' không khớp với tên thư mục '{domain_name}'")
                        
                    self._agents[agent_instance.name] = agent_instance
                    return
            
            logger.warning(f"Không tìm thấy class kế thừa BaseDomainAgent trong {module_name}")
            
        except Exception as e:
            logger.error(f"Lỗi khi nạp domain pack '{domain_name}': {e}")

    def get_agent(self, domain_name: str) -> Optional[BaseDomainAgent]:
        """Lấy agent theo tên domain."""
        return self._agents.get(domain_name)
        
    def list_domains(self) -> list[str]:
        """Trả về danh sách các domain đang hoạt động."""
        return list(self._agents.keys())
