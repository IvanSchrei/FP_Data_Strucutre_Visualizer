import React, { useState, useEffect, useCallback } from "react";
import ReactFlow, { Background, Controls, applyNodeChanges } from "reactflow";
import "reactflow/dist/style.css";
import axios from "axios";
import { MarkerType } from "reactflow";

// Ensure this file exists in the same folder
import MemoryNode from "./MemoryNode";

// 1. REGISTER CUSTOM NODES
const nodeTypes = {
  memoryNode: MemoryNode,
};

export default function App() {
  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);

  // Shared Input State
  const [inputValue, setInputValue] = useState("");

  // UI State
  const [currentMode, setCurrentMode] = useState("bst"); // 'bst', 'stack', 'queue', 'memory'
  const [canUndo, setCanUndo] = useState(false);
  const [canRedo, setCanRedo] = useState(false);

  // Memory Linker State
  const [sourceId, setSourceId] = useState("");
  const [targetId, setTargetId] = useState("");
  const [fieldName, setFieldName] = useState("next");

  //Array Index State
  const [arrayIndex, setArrayIndex] = useState(0);

  // --- DATA PROCESSING ---
  const processBackendData = (backendResponse) => {
    const rawNodes = backendResponse.list_of_flow_nodes;
    const rawEdges = backendResponse.list_of_flow_edges;

    const viewNodes = rawNodes.map((node) => ({
      id: node.id,
      position: node.position,
      // Map 'memoryNode' type correctly, otherwise fallback to standard types
      type:
        node.type === "memoryNode"
          ? "memoryNode"
          : node.type === "start"
          ? "input"
          : "default",
      data: { label: node.data },
      // Apply default styles only if it is NOT a custom memory node (MemoryNode has its own styles)
      style:
        node.type === "memoryNode"
          ? {}
          : {
              background: "#fff",
              border: "1px solid #777",
              padding: "10px",
              borderRadius: "5px",
            },
    }));

    const viewEdges = rawEdges.map((edge) => ({
      id: edge.id,
      source: edge.source,
      target: edge.target,
      markerEnd: {
        type: MarkerType.ArrowClosed,
        width: 20,
        height: 20,
        color: "#000",
      },
      style: { stroke: "#000", strokeWidth: 2 },
      label: edge.label || "",
    }));

    setNodes(viewNodes);
    setEdges(viewEdges);
    setCanUndo(backendResponse.can_undo);
    setCanRedo(backendResponse.can_redo);
  };

  const callApi = async (endpoint, method = "post") => {
    try {
      const res = await axios({
        method,
        url: `http://127.0.0.1:8000${endpoint}`,
      });
      processBackendData(res.data);
    } catch (error) {
      console.error(`Error calling ${endpoint}:`, error);
    }
  };

  // --- ACTIONS ---

  const handleModeChange = (mode) => {
    setCurrentMode(mode);
    setInputValue(""); // Clear inputs on switch
    callApi(`/set-mode/${mode}`);
  };

  // Standard Mode Actions
  const handleInsert = () => {
    if (!inputValue) return;
    callApi(`/operate/insert/${inputValue}`);
    setInputValue("");
  };

  const handleRemove = () => {
    callApi(`/operate/remove`);
  };

  const handleAddMemory = () => {
    callApi(`/memory/add-node?val=${inputValue}`);
    setInputValue("");
  };

  const handleLink = () => {
    if (!sourceId || !fieldName) return;
    callApi(
      `/memory/link?source_id=${sourceId.trim()}&field_name=${fieldName.trim()}&target_id=${targetId.trim()}`
    );
  };

  const onNodesChange = useCallback(
    (changes) => setNodes((nds) => applyNodeChanges(changes, nds)),
    []
  );

  const onNodeDragStop = (event, node) => {
    // Only save if in memory mode (others have auto-layout)
    if (currentMode === "memory") {
      // Use Math.round to avoid sending 100.123123123
      callApi(
        `/memory/move?id=${node.id}&x=${Math.round(
          node.position.x
        )}&y=${Math.round(node.position.y)}`
      );
    }
  };

  const handleArrayInsert = () => {
    callApi(`/array/insert?val=${inputValue}&index=${arrayIndex}`);
  };

  const handleArrayDelete = () => {
    callApi(`/array/delete/${arrayIndex}`);
  };

  const handleReset = () => callApi("/reset");
  const handleUndo = () => callApi("/undo");
  const handleRedo = () => callApi("/redo");

  // --- LIFECYCLE ---
  useEffect(() => {
    async function initialize() {
      await callApi("/initial-state", "get");
    }
    initialize();
  }, []);

  // --- RENDER ---
  return (
    <div style={{ display: "flex", width: "100vw", height: "100vh" }}>
      {/* 1. SIDEBAR (Mode Selection) */}
      <div style={sidebarStyle}>
        <h3 style={{ marginBottom: "20px", color: "#333" }}>Structures</h3>

        <button
          onClick={() => handleModeChange("bst")}
          style={currentMode === "bst" ? activeBtnStyle : sidebarBtnStyle}
        >
          Binary Search Tree
        </button>

        <button
          onClick={() => handleModeChange("stack")}
          style={currentMode === "stack" ? activeBtnStyle : sidebarBtnStyle}
        >
          Stack (LIFO)
        </button>

        <button
          onClick={() => handleModeChange("queue")}
          style={currentMode === "queue" ? activeBtnStyle : sidebarBtnStyle}
        >
          Queue (FIFO)
        </button>

        <button
          onClick={() => handleModeChange("memory")}
          style={currentMode === "memory" ? activeBtnStyle : sidebarBtnStyle}
        >
          Free Memory Nodes
        </button>

        <button
          onClick={() => handleModeChange("array")}
          style={currentMode === "array" ? activeBtnStyle : sidebarBtnStyle}
        >
          Array
        </button>
      </div>

      {/* 2. MAIN CONTENT */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column" }}>
        {/* TOP BAR (Controls) */}
        <div style={topBarStyle}>
          {/* CONDITIONAL CONTROLS BASED ON MODE */}
          {currentMode === "memory" ? (
            // --- MEMORY MODE CONTROLS ---
            <div style={{ display: "flex", gap: "10px", alignItems: "center" }}>
              {/* 1. Create Node */}
              <input
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                placeholder="Value (e.g. User)"
                style={inputStyle}
              />
              <button onClick={handleAddMemory} style={actionBtnStyle}>
                New Node
              </button>

              <div
                style={{
                  width: "1px",
                  background: "#ccc",
                  height: "30px",
                  margin: "0 10px",
                }}
              ></div>

              {/* 2. Link Nodes */}
              <input
                value={sourceId}
                onChange={(e) => setSourceId(e.target.value)}
                placeholder="Source Addr"
                style={{ ...inputStyle, width: "90px" }}
              />
              <input
                value={fieldName}
                onChange={(e) => setFieldName(e.target.value)}
                placeholder="Field"
                style={{ ...inputStyle, width: "60px" }}
              />
              <input
                value={targetId}
                onChange={(e) => setTargetId(e.target.value)}
                placeholder="Target Addr"
                style={{ ...inputStyle, width: "90px" }}
              />
              <button
                onClick={handleLink}
                style={{
                  ...actionBtnStyle,
                  background: "#2196F3",
                  borderColor: "#1976D2",
                }}
              >
                Link
              </button>
            </div>
          ) : currentMode === "array" ? (
            <div style={{ display: "flex", gap: "10px" }}>
              <input
                type="number"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                placeholder="Val"
                style={{ ...inputStyle, width: "60px" }}
              />
              <input
                type="number"
                value={arrayIndex}
                onChange={(e) => setArrayIndex(e.target.value)}
                placeholder="Idx"
                style={{ ...inputStyle, width: "50px" }}
              />
              <button onClick={handleArrayInsert} style={actionBtnStyle}>
                Insert at Index
              </button>
              <button
                onClick={handleArrayDelete}
                style={{ ...actionBtnStyle, background: "#ff9800" }}
              >
                Delete at Index
              </button>
            </div>
          ) : (
            // --- STANDARD MODE CONTROLS (BST/Stack/Queue) ---
            <div style={{ display: "flex", gap: "10px" }}>
              <input
                type="text" // Changed to text to allow flexible input if needed, though backend expects int for BST
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                placeholder="Number"
                style={inputStyle}
              />

              <button onClick={handleInsert} style={actionBtnStyle}>
                {currentMode === "bst"
                  ? "Insert Node"
                  : currentMode === "stack"
                  ? "Push"
                  : "Enqueue"}
              </button>

              {currentMode !== "bst" && (
                <button
                  onClick={handleRemove}
                  style={{
                    ...actionBtnStyle,
                    background: "#ff9800",
                    borderColor: "#e68900",
                  }}
                >
                  {currentMode === "stack" ? "Pop" : "Dequeue"}
                </button>
              )}
            </div>
          )}

          {/* History Controls (Always Visible) */}
          <div style={{ display: "flex", gap: "5px", marginLeft: "auto" }}>
            <button
              onClick={handleUndo}
              disabled={!canUndo}
              style={iconBtnStyle}
            >
              ↺ Undo
            </button>
            <button
              onClick={handleRedo}
              disabled={!canRedo}
              style={iconBtnStyle}
            >
              ↻ Redo
            </button>
            <button
              onClick={handleReset}
              style={{ ...iconBtnStyle, color: "red" }}
            >
              ✖ Reset
            </button>
          </div>
        </div>

        {/* CANVAS */}
        <div style={{ flex: 1, background: "#f8f8f8" }}>
          <ReactFlow
            nodes={nodes}
            edges={edges}
            nodeTypes={nodeTypes}
            fitView
            onNodesChange={onNodesChange}
            onNodeDragStop={onNodeDragStop}
          >
            <Background color="#ccc" gap={20} />
            <Controls />
          </ReactFlow>
        </div>
      </div>
    </div>
  );
}

// --- STYLES ---
const sidebarStyle = {
  width: "200px",
  background: "#e0e0e0",
  padding: "20px",
  borderRight: "1px solid #ccc",
  display: "flex",
  flexDirection: "column",
  gap: "10px",
};

const topBarStyle = {
  padding: "15px",
  background: "#fff",
  borderBottom: "1px solid #ccc",
  display: "flex",
  alignItems: "center",
  boxShadow: "0 2px 5px rgba(0,0,0,0.05)",
  zIndex: 10,
  minHeight: "60px", // Ensure height doesn't jump when controls change
};

const inputStyle = {
  padding: "8px",
  borderRadius: "4px",
  border: "1px solid #ccc",
};

const sidebarBtnStyle = {
  padding: "10px",
  textAlign: "left",
  border: "none",
  background: "transparent",
  cursor: "pointer",
  fontSize: "16px",
  color: "#555",
  borderRadius: "5px",
};

const activeBtnStyle = {
  ...sidebarBtnStyle,
  background: "#fff",
  color: "#000",
  fontWeight: "bold",
  boxShadow: "0 2px 4px rgba(0,0,0,0.1)",
};

const actionBtnStyle = {
  padding: "8px 20px",
  cursor: "pointer",
  background: "#4CAF50",
  color: "white",
  border: "1px solid #388E3C",
  borderRadius: "4px",
  fontSize: "14px",
};

const iconBtnStyle = {
  padding: "5px 10px",
  cursor: "pointer",
  background: "white",
  border: "1px solid #ccc",
  borderRadius: "4px",
  fontSize: "12px",
};
