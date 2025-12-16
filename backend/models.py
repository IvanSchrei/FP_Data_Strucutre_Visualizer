# Purpose: Defines the Immutable Data Structures.
from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import List, Optional, Dict
from enum import Enum

class NodeTypeEnum(str, Enum):
    START = "start"
    PROCESS = "process"
    END = "end"
    MEMORY = "memoryNode"

class TreeNode(BaseModel):
    model_config = ConfigDict(frozen=True) 
    
    id: int
    name: str
    children: List['TreeNode'] = Field(default_factory=list)

class FlowNode(BaseModel):
    model_config = ConfigDict(frozen=True)
    
    id: str
    data: str
    type: str
    position: Dict[str, float]
    
    parentNode: Optional[str] = None
    extent: Optional[str] = None
    draggable: bool = True 

class FlowEdge(BaseModel):
    model_config = ConfigDict(frozen=True)

    source: str
    target: str
    label: Optional[str] = None
    id: Optional[str] = None

    @model_validator(mode='after')
    def generate_id(self):
        if self.id is None:
            object.__setattr__(self, 'id', f"e{self.source}-{self.target}")
        return self

class VisualizationResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    list_of_trees: List[TreeNode]
    list_of_flow_nodes: List[FlowNode]
    list_of_flow_edges: List[FlowEdge]

    can_undo: bool = False
    can_redo: bool = True