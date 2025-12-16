from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import VisualizationResponse
from structureModels import AppState, ArrayState

from logic_bst import add_number, get_visualization as get_bst_viz
from logic_linear import (
    stack_push, stack_pop, get_stack_visualization,
    queue_enqueue, queue_dequeue, get_queue_visualization
)
from logic_bst import add_number, get_visualization, BSTNode
from logic_free import add_memory_node, update_pointer, get_memory_visualization, move_memory_node
from logic_array import array_add_at_end, array_add_at_index, array_set, array_remove_at_index, get_array_visualization

#initialize app
app = FastAPI()

#cors setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

#this is where we handle states, so our history, different modes
class StateManager:
    def __init__(self):
        self.history: list[AppState] = [None]
        self.current_index = 0
        self.mode = "bst" # Options: "bst", "stack", "queue"

    def get_current_state(self):
        return self.history[self.current_index]

    def add_new_state(self, new_state):
        if self.current_index < len(self.history) - 1:
            self.history = self.history[:self.current_index + 1]
        self.history.append(new_state)
        self.current_index += 1

    def undo(self):
        if self.current_index > 0: self.current_index -= 1

    def redo(self):
        if self.current_index < len(self.history) - 1: self.current_index += 1
    
    def set_mode(self, new_mode):
        self.mode = new_mode
        self.history = [None]
        self.current_index = 0

state = StateManager()

def generate_response():
    current_data = state.get_current_state()
    #can undo if not first in history
    can_undo = state.current_index > 0
    #can redo if not last in history
    can_redo = state.current_index < len(state.history) - 1

    #Polymorphism, check wich mode and execute based on that
    if state.mode == "bst":
        return get_bst_viz(current_data, can_undo, can_redo)
    elif state.mode == "stack":
        return get_stack_visualization(current_data, can_undo, can_redo)
    elif state.mode == "queue":
        return get_queue_visualization(current_data, can_undo, can_redo)
    elif state.mode == "memory":
        return get_memory_visualization(current_data, can_undo, can_redo)
    elif state.mode == "array":
        return get_array_visualization(current_data, can_undo, can_redo)

    return get_bst_viz(None)

# --- ENDPOINTS ---

@app.get("/initial-state", response_model=VisualizationResponse)
def get_initial_state():
    return generate_response()

@app.post("/set-mode/{mode_name}", response_model=VisualizationResponse)
def set_mode(mode_name: str):
    state.set_mode(mode_name)
    return generate_response()

@app.post("/operate/insert/{number}", response_model=VisualizationResponse)
def insert_item(number: int):
    current = state.get_current_state()
    
    if state.mode == "bst":
        new_state = add_number(current, number)
    elif state.mode == "stack":
        new_state = stack_push(current, number)
    elif state.mode == "queue":
        new_state = queue_enqueue(current, number)
    else:
        new_state = current

    state.add_new_state(new_state)
    return generate_response()

@app.post("/operate/remove", response_model=VisualizationResponse)
def remove_item():
    current = state.get_current_state()
    
    if state.mode == "stack":
        new_state = stack_pop(current, 0)
    elif state.mode == "queue":
        new_state = queue_dequeue(current)
    else:
        #BST, cant remove at the moment
        new_state = current

    state.add_new_state(new_state)
    return generate_response()

@app.post("/undo", response_model=VisualizationResponse)
def undo():
    state.undo()
    return generate_response()

@app.post("/redo", response_model=VisualizationResponse)
def redo():
    state.redo()
    return generate_response()

@app.post("/reset", response_model=VisualizationResponse)
def reset():
    state.add_new_state(None)
    return generate_response()

@app.post("/memory/add-node", response_model=VisualizationResponse)
def add_mem_node(val: str, x: float = 100, y: float = 100):
    current = state.get_current_state()
    import random
    new_state = add_memory_node(current, x=random.randint(50, 400), y=random.randint(50, 400), val=val)
    state.add_new_state(new_state)
    return generate_response()

@app.post("/memory/link", response_model=VisualizationResponse)
def link_nodes(source_id: str, field_name: str, target_id: str):
    s_id = source_id.strip()
    t_id = target_id.strip()
    f_name = field_name.strip()
    
    current = state.get_current_state()
    new_state = update_pointer(current, s_id, f_name, t_id)
    state.add_new_state(new_state)
    return generate_response()

@app.post("/memory/move", response_model=VisualizationResponse)
def move_node_endpoint(id: str, x: float, y: float):
    if state.mode != "memory":
        return generate_response()
        
    current = state.get_current_state()
    new_state = move_memory_node(current, id, x, y)
    
    #dont want to add every movement to undo history, just replace last state
    #Not functional :( , but makes usage way nicer and keeps latency lower
    state.history[-1] = new_state
    
    return generate_response()

@app.post("/array/insert", response_model=VisualizationResponse)
def array_insert_endpoint(val: int, index: int):
    current = state.get_current_state()
    # Check if we are actually appending (if index == -1 or index == len)
    # Use whatever logic you prefer. Here I use the explicit insert function.
    if(index == -1):
        new_state = array_add_at_end(current, val)
    else:
        new_state = array_add_at_index(current, val, index)
    state.add_new_state(new_state)
    return generate_response()

@app.post("/array/delete/{index}", response_model=VisualizationResponse)
def array_delete_endpoint(index: int):
    current = state.get_current_state()
    new_state = array_remove_at_index(current, index)
    state.add_new_state(new_state)
    return generate_response()