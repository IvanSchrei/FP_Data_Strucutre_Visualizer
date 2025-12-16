from dataclasses import dataclass, field
from typing import List, Dict, Optional, Union
import uuid

#Binary Search Tree
@dataclass(frozen=True)
class BSTNode:
    val: int
    id: str
    left: Optional['BSTNode'] = None
    right: Optional['BSTNode'] = None

#Stack / Queue
@dataclass(frozen=True)
class LinearItem():
    val: int
    id: str

@dataclass(frozen=True)
class LinearState():
    items: List[LinearItem] = field(default_factory=list)

#Free Mode
@dataclass(frozen=True)
class MemoryNode:
    id: str
    val: str
    x: float
    y: float
    #pointers
    fields: Dict[str, Optional[str]] = field(default_factory=dict)

@dataclass(frozen=True)
class MemoryState:
    nodes: Dict[str, MemoryNode] = field(default_factory=dict)

#Array
@dataclass(frozen=True)
class ArrayNode:
    id: str
    val: int

@dataclass(frozen=True)
class ArrayState:
    items: List[ArrayNode] = field(default_factory=list)

#sum Type, makes it so our App state can be any of the above types
AppState = Union[BSTNode, LinearState, MemoryState, ArrayState, None]