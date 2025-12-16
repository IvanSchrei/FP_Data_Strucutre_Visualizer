import React, { memo, useState } from 'react';
import { Handle, Position } from 'reactflow';

//React Flow doesnt Allow us to display a Node with the Needed information (Address, Value, Pointers)
//So i created my own

const headerStyle = {
  background: '#333',
  color: '#fff',
  padding: '5px 10px',
  fontSize: '12px',
  fontFamily: 'monospace',
  borderTopLeftRadius: '5px',
  borderTopRightRadius: '5px',
  display: 'flex',
  justifyContent: 'space-between',
  alignItems: 'center',
  cursor: 'pointer', // Show clickable cursor
};

const bodyStyle = {
  padding: '10px',
  background: '#fff',
  border: '1px solid #333',
  fontSize: '14px',
  textAlign: 'center',
  cursor: 'text', // Show text cursor
};

const fieldsStyle = {
  background: '#f0f0f0',
  border: '1px solid #333',
  borderTop: 'none',
  borderBottomLeftRadius: '5px',
  borderBottomRightRadius: '5px',
  padding: '5px',
  fontSize: '12px',
};

const fieldRowStyle = {
  display: 'flex',
  justifyContent: 'space-between',
  borderBottom: '1px solid #ccc',
  padding: '2px 0',
  fontFamily: 'monospace',
};

const MemoryNode = ({ data }) => {
  const [copied, setCopied] = useState(false);

  let content = { val: "?", address: "0x00", fields: {} };
  try {
    content = JSON.parse(data.label);
  } catch (e) {
    console.error(e)
    content.val = data.label;
  }

  // Copy Function
  const handleCopy = (e) => {
    // Prevent React Flow from selecting the node when clicking copy
    e.stopPropagation(); 
    navigator.clipboard.writeText(content.address);
    setCopied(true);
    setTimeout(() => setCopied(false), 1000); // Reset after 1 second
  };

  return (
    <div style={{ minWidth: '140px', boxShadow: '5px 5px 10px rgba(0,0,0,0.2)' }}>
      
      {/* 1. Address Header */}
      {/* 'nodrag' allows you to click/select without moving the node */}
      <div style={headerStyle} onClick={handleCopy} className="nodrag" title="Click to Copy Address">
        <span>{content.address}</span>
        <span style={{ fontSize: '10px', color: '#aaa', marginLeft: '5px' }}>
            {copied ? "✅" : "📋"}
        </span>
        
        {/* TARGET HANDLE: Where arrows connect TO (Top) */}
        <Handle 
            type="target" 
            position={Position.Top} 
            style={{ background: '#fff', width: '10px', height: '10px' }} 
        />
      </div>

      {/* 2. Value Body */}
      {/* 'nodrag' allows highlighting the value */}
      <div style={bodyStyle} className="nodrag">
        <strong>{content.val}</strong>
      </div>

      {/* 3. Fields / Pointers List */}
      <div style={fieldsStyle}>
        {Object.keys(content.fields).length === 0 ? (
          <div style={{color: '#999', fontStyle: 'italic'}}>No pointers</div>
        ) : (
          Object.entries(content.fields).map(([key, target]) => (
            <div key={key} style={fieldRowStyle}>
              <span style={{ fontWeight: 'bold' }}>{key}</span>
              {/* Allow selecting the target address too */}
              <span className="nodrag" style={{color: '#007bff', cursor:'text'}}>
                {target || "NULL"}
              </span>
            </div>
          ))
        )}
        
        {/* SOURCE HANDLE: Where arrows start FROM (Bottom) */}
        <Handle 
            type="source" 
            position={Position.Bottom} 
            style={{ background: '#333', width: '10px', height: '10px' }} 
        />
      </div>
    </div>
  );
}

export default memo(MemoryNode)