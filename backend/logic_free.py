import uuid
import random
from typing import Optional
from models import VisualizationResponse, FlowNode, FlowEdge, NodeTypeEnum
from structureModels import MemoryState, MemoryNode
import json

def generate_hex_id():
    return "0x"+"".join([random.choice("0123456789ABCDEF") for _ in range(4)])

def add_memory_node(state: Optional[MemoryState], x:float, y:float, val:str) -> MemoryState:
    current_nodes = state.nodes if state else {}

    new_id = generate_hex_id()

    #make sure new id doesnt already exist
    while new_id in current_nodes:
        new_id = generate_hex_id()

    new_node = MemoryNode(
        id=new_id,
        val=val,
        x=x,
        y=y,
        fields={} #no pointers at beginning
    )

    return MemoryState(nodes=current_nodes | {new_id: new_node})

#add/update pointer
def update_pointer(state: Optional[MemoryState], source_id: str, field_name: str, target_id: Optional[str]) -> MemoryState:
    if not state or source_id not in state.nodes:
        return state
    
    #node to edit, so the current one, but after the function it will be the old state
    old_node = state.nodes[source_id]

    #new field Dict
    new_fields = old_node.fields | {field_name: target_id}

    new_node = MemoryNode(
        id=old_node.id,
        val=old_node.val,
        x=old_node.x,
        y=old_node.y,
        fields=new_fields 
    )

    return MemoryState(nodes=state.nodes | {source_id: new_node})

def get_memory_visualization(state: Optional[MemoryState], can_undo: bool=False, can_redo: bool=False) -> VisualizationResponse:
    if not state:
        return VisualizationResponse(list_of_flow_nodes=[], list_of_flow_edges=[], list_of_trees=[])
    
    flow_nodes = []
    flow_edges = []

    for node_id, node, in state.nodes.items():

        #Problem: We need to modify Pydantic Model slightly or rely on Frontend to fetch info out of JSON.
        #Solution: Encode data string as JSON, have frontend get information out of it

        json_payload=json.dumps({
            "val": node.val,
            "address": node.id,
            "fields": node.fields
        })


        flow_nodes.append(
            FlowNode(
                id=node.id,
                data=json_payload, #pass JSON
                type=NodeTypeEnum.MEMORY,
                position={"x":node.x, "y":node.y}
            )
        )

    #Edges
    for field_name, target_id in node.fields.items():
        if target_id and target_id in state.nodes:
            flow_edges.append(
                FlowEdge(
                    id=f"{node.id}_{field_name}_{target_id}",
                    source=node.id,
                    target=target_id,
                    label=field_name
                )
            )

    return VisualizationResponse(
        list_of_trees=[],
        list_of_flow_nodes=flow_nodes,
        list_of_flow_edges=flow_edges,
        can_undo=can_undo,
        can_redo=can_redo
    )

#To make it so Free Memory Nodes can be moved around
def move_memory_node(state: Optional[MemoryState], node_id: str, x: float, y: float) -> MemoryState:
    if not state or node_id not in state.nodes:
        return state

    old_node = state.nodes[node_id]
    
    new_node = MemoryNode(
        id=old_node.id, val=old_node.val, fields=old_node.fields,
        x=x, y=y
    )

    return MemoryState(nodes=state.nodes | {node_id: new_node})