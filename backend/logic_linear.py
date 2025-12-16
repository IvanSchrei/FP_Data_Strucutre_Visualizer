from dataclasses import dataclass
from typing import Optional
import uuid
from models import VisualizationResponse, FlowNode, FlowEdge, NodeTypeEnum
from structureModels import LinearState, LinearItem

#push onto stack, return [new] + [stack]
def stack_push(state: Optional[LinearState], val:int) -> LinearState:
    current_items = state.items if state else []

    new_item = LinearItem(val=val, id=str(uuid.uuid4()))

    return LinearState(items = [new_item] + current_items)

#pop from stack
def stack_pop(state: Optional[LinearState], val:int) -> LinearState:
    if not state or not state.items:
        return LinearState(items=[])
    return LinearState(items=state.items[1:])

#Queue, FIFO
def queue_enqueue(state: Optional[LinearState], val:int) -> LinearState:
    current_items = state.items if state else []
    new_item = LinearItem(val=val, id=str(uuid.uuid4()))
    return LinearState(items=current_items+[new_item])

#DeQueue
def queue_dequeue(state: Optional[LinearState]) -> LinearState:
    if not state or not state.items:
        return LinearState(items=[])
    return LinearState(items=state.items[1:])

#Viusalization
def get_stack_visualization(
    state: Optional[LinearState], 
    can_undo: bool = False, 
    can_redo: bool = False
) -> VisualizationResponse:
    if not state:
        return VisualizationResponse(list_of_flow_nodes=[], list_of_flow_edges=[], list_of_trees=[])
    
    flow_nodes = []
    flow_edges = []

    for index, item in enumerate(state.items):
        #vertical, 
        flow_nodes.append(FlowNode(
            id=item.id,
            data=str(item.val),
            type=NodeTypeEnum.START if index == 0 else NodeTypeEnum.PROCESS,
            position={ "x": 250, "y": index * 80 }
        ))
    
        if index > 0:
            prev_item = state.items[index - 1]
            flow_edges.append(FlowEdge(
                source=prev_item.id,
                target=item.id,
                label=None
            ))

    return VisualizationResponse(
    list_of_trees=[],
    list_of_flow_nodes=flow_nodes,
    list_of_flow_edges=flow_edges,
    can_undo=can_undo,
    can_redo=can_redo
)

def get_queue_visualization(
    state: Optional[LinearState], 
    can_undo: bool = False, 
    can_redo: bool = False
) -> VisualizationResponse:
    if not state:
        return VisualizationResponse(list_of_flow_nodes=[], list_of_flow_edges=[], list_of_trees=[])
    
    flow_nodes = []
    flow_edges = []

    #horizontal, from x = 0 right
    for index, item in enumerate(state.items):
        flow_nodes.append(
            FlowNode(
                id = item.id,
                data = str(item.val),
                type = NodeTypeEnum.START if index == 0 else NodeTypeEnum.PROCESS,
                position={"x": index * 150, "y": 250}
            )
        )

        if index > 0:
            prev_item = state.items[index -1]
            flow_edges.append(FlowEdge(
                source = prev_item.id,
                target = item.id
            ))

    return VisualizationResponse(
        list_of_trees=[],
        list_of_flow_nodes=flow_nodes,
        list_of_flow_edges=flow_edges,
        can_undo=can_undo,
        can_redo=can_redo
    )