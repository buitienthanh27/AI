from abc import ABC, abstractmethod
from typing import List, Optional, Dict
import json
import os
from .models import WorkflowDef, WorkflowExecution

class BaseWorkflowRepository(ABC):
    """Abstract repository cho workflow persistence."""
    
    # Workflow Definitions
    @abstractmethod
    def save_definition(self, workflow_def: WorkflowDef) -> None: ...
    @abstractmethod
    def get_definition(self, workflow_id: str) -> Optional[WorkflowDef]: ...
    @abstractmethod
    def list_definitions(self) -> List[WorkflowDef]: ...
    @abstractmethod
    def delete_definition(self, workflow_id: str) -> bool: ...
    
    # Workflow Executions
    @abstractmethod
    def save_execution(self, execution: WorkflowExecution) -> None: ...
    @abstractmethod
    def get_execution(self, execution_id: str) -> Optional[WorkflowExecution]: ...
    @abstractmethod
    def list_executions(self, workflow_id: str = None) -> List[WorkflowExecution]: ...

class MemoryWorkflowRepository(BaseWorkflowRepository):
    """In-memory storage — cho dev/test."""
    
    def __init__(self):
        self._definitions: Dict[str, WorkflowDef] = {}
        self._executions: Dict[str, WorkflowExecution] = {}
        
    def save_definition(self, workflow_def: WorkflowDef) -> None:
        self._definitions[workflow_def.id] = workflow_def
        
    def get_definition(self, workflow_id: str) -> Optional[WorkflowDef]:
        return self._definitions.get(workflow_id)
        
    def list_definitions(self) -> List[WorkflowDef]:
        return list(self._definitions.values())
        
    def delete_definition(self, workflow_id: str) -> bool:
        if workflow_id in self._definitions:
            del self._definitions[workflow_id]
            return True
        return False
        
    def save_execution(self, execution: WorkflowExecution) -> None:
        self._executions[execution.execution_id] = execution
        
    def get_execution(self, execution_id: str) -> Optional[WorkflowExecution]:
        return self._executions.get(execution_id)
        
    def list_executions(self, workflow_id: str = None) -> List[WorkflowExecution]:
        if workflow_id:
            return [e for e in self._executions.values() if e.workflow_id == workflow_id]
        return list(self._executions.values())

class JSONFileWorkflowRepository(BaseWorkflowRepository):
    """JSON file persistence — cho hackathon demo."""
    
    def __init__(self, data_dir: str = "backend/workflow_data"):
        self.data_dir = data_dir
        self.def_file = os.path.join(data_dir, "definitions.json")
        self.exec_file = os.path.join(data_dir, "executions.json")
        
        # Create dir if not exists
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Init files if not exist
        if not os.path.exists(self.def_file):
            with open(self.def_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)
        if not os.path.exists(self.exec_file):
            with open(self.exec_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)
                
    def _read_defs(self) -> Dict[str, WorkflowDef]:
        with open(self.def_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return {k: WorkflowDef(**v) for k, v in data.items()}
            
    def _write_defs(self, defs: Dict[str, WorkflowDef]) -> None:
        with open(self.def_file, 'w', encoding='utf-8') as f:
            data = {k: v.model_dump(mode='json') for k, v in defs.items()}
            json.dump(data, f, ensure_ascii=False, indent=2)
            
    def _read_execs(self) -> Dict[str, WorkflowExecution]:
        with open(self.exec_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return {k: WorkflowExecution(**v) for k, v in data.items()}
            
    def _write_execs(self, execs: Dict[str, WorkflowExecution]) -> None:
        with open(self.exec_file, 'w', encoding='utf-8') as f:
            data = {k: v.model_dump(mode='json') for k, v in execs.items()}
            json.dump(data, f, ensure_ascii=False, indent=2)

    def save_definition(self, workflow_def: WorkflowDef) -> None:
        defs = self._read_defs()
        defs[workflow_def.id] = workflow_def
        self._write_defs(defs)
        
    def get_definition(self, workflow_id: str) -> Optional[WorkflowDef]:
        defs = self._read_defs()
        return defs.get(workflow_id)
        
    def list_definitions(self) -> List[WorkflowDef]:
        defs = self._read_defs()
        return list(defs.values())
        
    def delete_definition(self, workflow_id: str) -> bool:
        defs = self._read_defs()
        if workflow_id in defs:
            del defs[workflow_id]
            self._write_defs(defs)
            return True
        return False
        
    def save_execution(self, execution: WorkflowExecution) -> None:
        execs = self._read_execs()
        execs[execution.execution_id] = execution
        self._write_execs(execs)
        
    def get_execution(self, execution_id: str) -> Optional[WorkflowExecution]:
        execs = self._read_execs()
        return execs.get(execution_id)
        
    def list_executions(self, workflow_id: str = None) -> List[WorkflowExecution]:
        execs = self._read_execs()
        if workflow_id:
            return [e for e in execs.values() if e.workflow_id == workflow_id]
        return list(execs.values())
