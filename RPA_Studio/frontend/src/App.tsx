import React, { useState, useCallback, useRef } from 'react';
import {
  ReactFlow,
  ReactFlowProvider,
  Background,
  Controls,
  MiniMap,
  applyNodeChanges,
  applyEdgeChanges,
  addEdge,
  useReactFlow,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { StartNode, DesktopClickNode, FillTextNode, LaunchAppNode } from './CustomNodes';

// Register custom node types
const nodeTypes = {
  startNode: StartNode,
  desktopClickNode: DesktopClickNode,
  fillTextNode: FillTextNode,
  launchAppNode: LaunchAppNode,
};

const i18n: Record<string, any> = {
  zh: {
    title: 'Antigravity RPA Studio',
    nodesTitle: 'RPA 组件',
    desktopClick: '🖱️ 桌面点击/选择',
    fillText: '⌨️ 填入文本',
    launchApp: '🚀 启动程序',
    runFlow: '▶ 运行流程',
    switchLang: 'EN',
    startNode: '开始流程',
    clickNode: '自动操作'
  },
  en: {
    title: 'Antigravity RPA Studio',
    nodesTitle: 'RPA Nodes',
    desktopClick: '🖱️ Desktop Click/UI',
    fillText: '⌨️ Fill Text',
    launchApp: '🚀 Launch App',
    runFlow: '▶ Run Flow',
    switchLang: '中',
    startNode: 'Start Flow',
    clickNode: 'Auto Action'
  }
};

let id = 10;
const getId = () => `${id++}`;

const DnDFlow = () => {
  const [lang, setLang] = useState('zh');
  const t = i18n[lang];
  
  const reactFlowWrapper = useRef<HTMLDivElement>(null);
  const { screenToFlowPosition, getNodes, getEdges } = useReactFlow();

  const [nodes, setNodes] = useState([
    {
      id: '1',
      type: 'startNode',
      data: { label: t.startNode },
      position: { x: 250, y: 5 },
    },
  ]);
  const [edges, setEdges] = useState([]);

  const onNodesChange = useCallback((changes: any) => setNodes((nds) => applyNodeChanges(changes, nds)), []);
  const onEdgesChange = useCallback((changes: any) => setEdges((eds) => applyEdgeChanges(changes, eds)), []);
  const onConnect = useCallback((params: any) => setEdges((eds) => addEdge(params, eds)), []);

  const onDragStart = (event: React.DragEvent, nodeType: string, label: string) => {
    event.dataTransfer.setData('application/reactflow', JSON.stringify({ type: nodeType, label }));
    event.dataTransfer.effectAllowed = 'move';
  };

  const onDragOver = useCallback((event: React.DragEvent) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'move';
  }, []);

  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault();

      if (!reactFlowWrapper.current) return;

      const dataStr = event.dataTransfer.getData('application/reactflow');
      if (!dataStr) return;
      
      const nodeData = JSON.parse(dataStr);

      const position = screenToFlowPosition({
        x: event.clientX,
        y: event.clientY,
      });

      const newNode = {
        id: getId(),
        type: nodeData.type,
        position,
        data: { label: nodeData.label },
      };

      setNodes((nds) => nds.concat(newNode));
    },
    [screenToFlowPosition]
  );

  const runFlow = async () => {
    try {
      const currentNodes = getNodes();
      const currentEdges = getEdges();
      
      const res = await fetch('http://127.0.0.1:8000/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nodes: currentNodes, edges: currentEdges })
      });
      
      const result = await res.json();
      if (result.status === 'success') {
         window.alert('流程执行完成！');
      } else {
         window.alert('执行出错：' + result.message);
      }
    } catch (err: any) {
      window.alert('无法连接到 RPA 引擎，请确保后台 Python 已启动。\\n' + err.message);
    }
  };

  return (
    <div className="flex h-screen w-screen bg-[#1e1e1e] text-white">
      {/* Sidebar */}
      <aside className="w-72 bg-[#252526] border-r border-[#3c3c3c] flex flex-col pt-10 relative z-20 overflow-hidden">
        <div className="px-4 py-2 border-b border-[#3c3c3c] flex justify-between items-center">
          <h2 className="text-sm font-semibold text-gray-300">{t.nodesTitle}</h2>
          <button 
             onClick={() => setLang(lang === 'zh' ? 'en' : 'zh')}
             className="text-xs px-2 py-1 bg-[#333] hover:bg-[#4d4d4d] border border-[#555] rounded transition-colors cursor-pointer"
             style={{ WebkitAppRegion: 'no-drag' } as React.CSSProperties}
          >
            {t.switchLang}
          </button>
        </div>
        <div className="flex-1 overflow-y-auto p-4 space-y-3">
          <div 
            onDragStart={(event) => onDragStart(event, 'launchAppNode', t.launchApp)} 
            draggable 
            className="cursor-grab bg-[#333333] p-3 rounded text-sm hover:bg-[#3c3c3c] border border-transparent hover:border-blue-500 transition-colors"
            style={{ WebkitAppRegion: 'no-drag' } as React.CSSProperties}
          >
             {t.launchApp}
          </div>
          <div 
            onDragStart={(event) => onDragStart(event, 'desktopClickNode', t.desktopClick)} 
            draggable 
            className="cursor-grab bg-[#333333] p-3 rounded text-sm hover:bg-[#3c3c3c] border border-transparent hover:border-blue-500 transition-colors"
            style={{ WebkitAppRegion: 'no-drag' } as React.CSSProperties}
          >
             {t.desktopClick}
          </div>
          <div 
            onDragStart={(event) => onDragStart(event, 'fillTextNode', t.fillText)} 
            draggable 
            className="cursor-grab bg-[#333333] p-3 rounded text-sm hover:bg-[#3c3c3c] border border-transparent hover:border-blue-500 transition-colors"
            style={{ WebkitAppRegion: 'no-drag' } as React.CSSProperties}
          >
             {t.fillText}
          </div>
        </div>
        <div className="p-4 border-t border-[#3c3c3c]">
           <button 
             className="w-full py-2 bg-blue-600 hover:bg-blue-500 rounded text-white font-medium transition-colors cursor-pointer"
             onClick={runFlow}
           >
             {t.runFlow}
           </button>
        </div>
      </aside>

      {/* Main Flow Canvas */}
      <main className="flex-1 relative pt-8 h-full" ref={reactFlowWrapper}>
        {/* Custom Titlebar draggable region */}
        <div className="absolute top-0 left-0 w-full h-8 bg-[#1e1e1e] border-b border-[#3c3c3c] flex items-center px-4 z-50" style={{ WebkitAppRegion: 'drag' } as React.CSSProperties}>
          <span className="text-xs text-gray-400">{t.title}</span>
        </div>
        
        <div className="w-full h-full" style={{ WebkitAppRegion: 'no-drag' } as React.CSSProperties}>
          <ReactFlow
            nodes={nodes}
            edges={edges}
            nodeTypes={nodeTypes}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onDrop={onDrop}
            onDragOver={onDragOver}
            fitView
            colorMode="dark"
          >
            <Background color="#3c3c3c" gap={16} />
            <Controls className="fill-white" />
            <MiniMap 
                nodeColor={() => '#0041d0'}
                maskColor="rgba(0,0,0,0.5)"
            />
          </ReactFlow>
        </div>
      </main>
    </div>
  );
};

const App = () => (
    <ReactFlowProvider>
      <DnDFlow />
    </ReactFlowProvider>
);

export default App;
