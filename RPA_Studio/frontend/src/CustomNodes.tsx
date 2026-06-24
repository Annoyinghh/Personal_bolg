import React from 'react';
import { Handle, Position, useReactFlow } from '@xyflow/react';

const BaseNode = ({ id, label, children, isStart = false, isEnd = false }) => {
  return (
    <div className="bg-[#2d2d2d] rounded shadow-lg border border-[#3c3c3c] text-white min-w-[200px] font-sans overflow-hidden">
      {!isStart && <Handle type="target" position={Position.Top} className="w-2 h-2 bg-blue-500 border-none" />}
      <div className="bg-[#1e1e1e] px-3 py-1 text-xs font-semibold text-gray-300 border-b border-[#3c3c3c]">
        {label}
      </div>
      <div className="p-3">
        {children}
      </div>
      {!isEnd && <Handle type="source" position={Position.Bottom} className="w-2 h-2 bg-blue-500 border-none" />}
    </div>
  );
};

export const StartNode = ({ data }) => (
  <BaseNode label={data.label} isStart>
    <div className="text-xs text-green-400 font-bold">▶ START</div>
  </BaseNode>
);

export const LaunchAppNode = ({ id, data }) => {
  const { updateNodeData } = useReactFlow();

  return (
    <BaseNode id={id} label={data.label}>
      <div className="flex flex-col gap-2 text-xs">
        <label className="flex flex-col gap-1 text-gray-400">
          Process Path / EXE:
          <input 
            type="text" 
            className="w-full bg-[#1e1e1e] border border-[#3c3c3c] rounded px-1 py-1 outline-none focus:border-blue-500 text-white"
            placeholder="notepad.exe"
            value={data.appPath || ''}
            onChange={(e) => updateNodeData(id, { appPath: e.target.value })}
          />
        </label>
      </div>
    </BaseNode>
  );
};

export const DesktopClickNode = ({ id, data }) => {
  const { updateNodeData } = useReactFlow();
  const mode = data.mode || 'coords';

  return (
    <BaseNode id={id} label={data.label}>
      <div className="flex flex-col gap-3 text-xs">
        <div className="flex bg-[#1e1e1e] rounded p-0.5">
          <button 
            className={`flex-1 py-1 px-2 rounded text-[10px] transition-colors ${mode === 'coords' ? 'bg-blue-600 text-white' : 'text-gray-400 hover:text-white'}`}
            onClick={() => updateNodeData(id, { mode: 'coords' })}
          >
            Coordinates
          </button>
          <button 
            className={`flex-1 py-1 px-2 rounded text-[10px] transition-colors ${mode === 'ui' ? 'bg-blue-600 text-white' : 'text-gray-400 hover:text-white'}`}
            onClick={() => updateNodeData(id, { mode: 'ui' })}
          >
            UI Element
          </button>
        </div>

        {mode === 'coords' ? (
          <div className="flex gap-2">
            <label className="flex flex-col flex-1 gap-1">
              X:
              <input 
                type="number" 
                className="w-full bg-[#1e1e1e] border border-[#3c3c3c] rounded px-1 py-1 outline-none text-white"
                value={data.x || 0}
                onChange={(e) => updateNodeData(id, { x: parseInt(e.target.value) || 0 })}
              />
            </label>
            <label className="flex flex-col flex-1 gap-1">
              Y:
              <input 
                type="number" 
                className="w-full bg-[#1e1e1e] border border-[#3c3c3c] rounded px-1 py-1 outline-none text-white"
                value={data.y || 0}
                onChange={(e) => updateNodeData(id, { y: parseInt(e.target.value) || 0 })}
              />
            </label>
          </div>
        ) : (
          <div className="flex flex-col gap-2">
            <label className="flex flex-col gap-1 text-gray-400">
              Window Title:
              <input 
                type="text" 
                className="w-full bg-[#1e1e1e] border border-[#3c3c3c] rounded px-1 py-1 outline-none text-white"
                placeholder="Untitled - Notepad"
                value={data.windowTitle || ''}
                onChange={(e) => updateNodeData(id, { windowTitle: e.target.value })}
              />
            </label>
            <label className="flex flex-col gap-1 text-gray-400">
              Button / Text:
              <input 
                type="text" 
                className="w-full bg-[#1e1e1e] border border-[#3c3c3c] rounded px-1 py-1 outline-none text-white"
                placeholder="File"
                value={data.elementName || ''}
                onChange={(e) => updateNodeData(id, { elementName: e.target.value })}
              />
            </label>
          </div>
        )}
      </div>
    </BaseNode>
  );
};

export const FillTextNode = ({ id, data }) => {
  const { updateNodeData } = useReactFlow();

  return (
    <BaseNode id={id} label={data.label}>
      <div className="flex flex-col gap-2 text-xs">
        <label className="flex flex-col gap-1 text-gray-400">
          Type text:
          <input 
            type="text" 
            className="w-full bg-[#1e1e1e] border border-[#3c3c3c] rounded px-1 py-1 outline-none focus:border-blue-500 text-white"
            value={data.text || ''}
            onChange={(e) => updateNodeData(id, { text: e.target.value })}
            placeholder="..."
          />
        </label>
      </div>
    </BaseNode>
  );
};
