import uuid
from typing import Optional
from models import VisualizationResponse, FlowNode, FlowEdge, NodeTypeEnum
from structureModels import ArrayState, ArrayNode

#add at end
def array_add_at_end(state: Optional[ArrayState], val: int) -> ArrayState:
    current_items = state.items if state else []

    new_item = ArrayNode(id=str(uuid.uuid4()), val=val)

    return ArrayState(items=current_items + [new_item])

#insert at specific index
def array_add_at_index(state: Optional[ArrayState], val: int, pos: int) -> ArrayState:
    current_items = state.items if state else []

    if pos < 0 or pos > len(current_items):
        return state if state else ArrayState(items=[])

    new_item = ArrayNode(id=str(uuid.uuid4()), val=val)

    new_items = current_items[:pos] + [new_item] + current_items[pos:]

    return ArrayState(items=new_items)

#remove element at specific index
def array_remove_at_index(state: Optional[ArrayState], pos: int) -> ArrayState:
    current_items = state.items if state else []

    if pos < 0 or pos >= len(current_items):
        return state if state else ArrayState(items=[])
    
    new_items = current_items[:pos] + current_items[pos+1:]

    return ArrayState(items=new_items)

def array_set(state: Optional[ArrayState], val: int, pos: int)-> ArrayState:
    current_items = state.items if state else []

    if pos < 0 or pos > len(current_items):
        return state if state else ArrayState(items=[])
    
    new_node = ArrayNode(id=str(uuid.uudi4), val=val)
    new_items = current_items[:pos] + [new_node] + current_items[pos+1:]

    return ArrayState(items=new_items)

# 4. VISUALIZATION
def get_array_visualization(
    state: Optional[ArrayState], 
    can_undo: bool = False, 
    can_redo: bool = False
) -> VisualizationResponse:
    
    if not state:
        return VisualizationResponse(list_of_flow_nodes=[], list_of_flow_edges=[], list_of_trees=[])

    flow_nodes = []
    
    container_id = "array_container"

    cell_width = 60
    total_width = len(state.items) * cell_width

    flow_nodes.append(
        FlowNode(
            id=container_id,
            data="", 
            type="default", 
            position={"x": 100, "y": 200}, 
        )
    )

    for index, item in enumerate(state.items):
        flow_nodes.append(
            FlowNode(
                id=item.id,
                data=str(item.val),
                type="arrayNode", 
                position={"x": index * cell_width, "y": 0},
                parentNode=container_id,
                extent="parent",
                draggable=False
            )
        )

    return VisualizationResponse(
        list_of_trees=[],
        list_of_flow_nodes=flow_nodes,
        list_of_flow_edges=[],
        can_undo=can_undo,
        can_redo=can_redo
    )