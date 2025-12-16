from dataclasses import dataclass
from typing import Optional
import uuid
from models import VisualizationResponse, FlowNode, FlowEdge, NodeTypeEnum
from structureModels import BSTNode

#add number
def add_number(current_node: Optional[BSTNode], number: int) -> BSTNode:
    if current_node is None:
        return BSTNode(val=number, id=str(uuid.uuid4()))

    #new number is less than current one, insert left
    if number < current_node.val: 
        return BSTNode(
            val = current_node.val,
            id = current_node.id,
            left = add_number(current_node.left, number),
            right = current_node.right #keep right child
        )
    else:
        #insert right
        return BSTNode(
            val = current_node.val,
            id = current_node.id,
            left = current_node.left, #keep left child
            right = add_number(current_node.right, number)
        )
    
#Transformation.
#Input = Root Node
#Output = Pydantic Model
def get_visualization(root: Optional[BSTNode], can_undo:bool = False, can_redo:bool = False) -> VisualizationResponse:
    flowNodes = []
    flowEdges = []

    def traverse(node, x, y, level, parent_id=None):
        if node is None:
            return
        
        #create FlowNode
        flowNodes.append(
            FlowNode(
                id = node.id,
                data = str(node.val),
                type = NodeTypeEnum.START if level == 0 else NodeTypeEnum.PROCESS,
                position = {"x": x, "y": y}
            )
        )

        #create FlowEdge
        if parent_id:
            flowEdges.append(
                FlowEdge(
                    source = parent_id,
                    target = node.id
                )
            )

        #Geometry / Position
        offset = 200/ (level + 1)

        traverse(node.left, x-offset, y+100, level+1, node.id)
        traverse(node.right, x+offset, y+100, level+1, node.id)

    traverse(root, 0, 0, 0)

    return VisualizationResponse(
        list_of_trees=[],
        list_of_flow_nodes=flowNodes,
        list_of_flow_edges=flowEdges,
        can_undo = can_undo,
        can_redo = can_redo
    )