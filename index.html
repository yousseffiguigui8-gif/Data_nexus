<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nexus Studio 2035</title>
    <script src="https://unpkg.com/react@18/umd/react.development.js"></script>
    <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Inter:wght@400;600&display=swap');
        body { font-family: 'Inter', sans-serif; background-color: #0f172a; color: #e2e8f0; }
        .font-mono { font-family: 'JetBrains Mono', monospace; }
        .typing-cursor::after { content: '▋'; animation: blink 1s step-start infinite; }
        @keyframes blink { 50% { opacity: 0; } }
        ::-webkit-scrollbar { width: 8px; }
        ::-webkit-scrollbar-track { background: #1e293b; }
        ::-webkit-scrollbar-thumb { background: #475569; border-radius: 4px; }
    </style>
</head>
<body>
    <div id="root"></div>

    <script type="text/babel">
        const { useState, useEffect } = React;

        // --- SAFE ICON LOADER ---
        const createLucideIcon = (iconName) => {
            return ({ color = "currentColor", size = 24, strokeWidth = 2, className = '', ...props }) => {
                const iconDef = (typeof lucide !== 'undefined' && lucide.icons && lucide.icons[iconName]) || null;
                if (!iconDef) return <span style={{color: 'red'}}>?</span>;

                const tag = iconDef[0];
                const attrs = iconDef[1];
                const children = iconDef[2];

                return React.createElement(
                    tag,
                    { ...attrs, width: size, height: size, stroke: color, strokeWidth: strokeWidth, className: `lucide ${className}`, ...props },
                    (children || []).map((child, i) => React.createElement(child[0], { key: i, ...child[1] }))
                );
            };
        };

        const iconList = ['Terminal', 'Code', 'Cpu', 'Play', 'AlertTriangle', 'CheckCircle', 'Zap', 'Layers', 'RefreshCcw', 'Flame', 'Hammer'];
        const Icons = iconList.reduce((acc, name) => ({ ...acc, [name]: createLucideIcon(name) }), {});

        // --- SCENARIO DATA ---
        const scenarios = [{
            id: 1,
            title: "Optimisation Moteur Physique",
            context: "CRITICAL: 'Star Wars: Outer Rim' fps drops below 30. AI suggests optimization.",
            file: "physics_core.rs",
            codeSnippet: `fn update_physics() {\n  // Legacy O(n^2) collision check\n  for entity in entities.iter() {\n    check_collision(entity);\n  }\n  // TODO: Refactor with Octree\n}`,
            plan: [
                { id: 'p1', text: "Rewrite Core in Rust (+Perf)", impact: { ai: 25, human: 5 }, risk: "Low", default: true },
                { id: 'p2', text: "Remove Cloth Physics (-Quality)", impact: { ai: 15, human: -30 }, risk: "High", warning: "Immersion Loss" },
                { id: 'p3', text: "Manual Audit by Senior Dev (+Quality)", impact: { ai: -10, human: 20 }, risk: "None", warning: "Slow" }
            ]
        }];

        const strategies = [
            { id: 'A', name: "Strategy A: Silence", desc: "No Man's Sky Method.", icon: Icons.Hammer, correctFor: 'perf' },
            { id: 'B', name: "Strategy B: Reboot", desc: "FFXIV Method. Burn it down.", icon: Icons.Flame, correctFor: 'disaster' },
            { id: 'C', name: "Strategy C: Reorg", desc: "Cyberpunk Method. Restructure.", icon: Icons.RefreshCcw, correctFor: 'quality' }
        ];

        const App = () => {
            const [gameState, setGameState] = useState("planning");
            const [stats, setStats] = useState({ performance: 45, quality: 50 });
            const [logs, setLogs] = useState(["> Nexus Agent v4.5 Online...", "> Connecting to Studio Repos...", "> ALERT: Performance Degradation Detected."]);
            const [selectedSteps, setSelectedSteps] = useState({ p1: true });
            const [postMortemChoice, setPostMortemChoice] = useState(null);

            const getFailureType = () => {
                if (stats.performance < 40 && stats.quality < 40) return 'disaster';
                if (stats.performance < 40) return 'perf';
                if (stats.quality < 40) return 'quality';
                return 'success';
            };

            const executePlan = () => {
                setGameState("executing");
                setLogs(prev => [...prev, "> Compiling modules...", "> Deploying changes..."]);
                setTimeout(() => {
                    let pDelta = 0, qDelta = 0;
                    if(selectedSteps['p1']) { pDelta += 20; qDelta += 5; }
                    if(selectedSteps['p2']) { pDelta += 15; qDelta -= 30; }
                    if(selectedSteps['p3']) { pDelta -= 5; qDelta += 20; }
                    setStats(prev => ({ 
                        performance: Math.min(100, Math.max(0, prev.performance + pDelta)), 
                        quality: Math.min(100, Math.max(0, prev.quality + qDelta)) 
                    }));
                    setGameState("postmortem");
                }, 2000);
            };

            if (gameState === "report") {
                return (
                    <div className="min-h-screen bg-slate-950 flex flex-col items-center justify-center p-6 text-center text-slate-200">
                        <div className="max-w-md w-full bg-slate-900 border border-slate-700 p-8 rounded-xl shadow-2xl">
                            <div className="mx-auto text-green-400 mb-4"><Icons.CheckCircle size={48}/></div>
                            <h1 className="text-2xl font-bold mb-2">REPORT SENT TO DISCORD</h1>
                            <div className="bg-black p-4 rounded text-left font-mono text-xs text-green-400 mb-6">
                                {`{ "status": "${getFailureType().toUpperCase()}", "strategy": "${postMortemChoice.name}" }`}
                            </div>
                        </div>
                    </div>
                );
            }

            if (gameState === "postmortem") {
                return (
                    <div className="min-h-screen bg-slate-950 flex flex-col items-center justify-center p-6 font-mono text-slate-200">
                        <div className="max-w-2xl w-full bg-slate-900 border border-slate-700 rounded-xl p-8 shadow-2xl">
                            <h1 className="text-3xl font-bold text-white mb-6">POST-MORTEM REQUIRED</h1>
                            <div className="grid gap-4">
                                {strategies.map(s => (
                                    <button key={s.id} onClick={() => {setPostMortemChoice(s); setGameState("report")}} className="flex items-center gap-4 p-4 bg-slate-800 hover:bg-slate-700 border border-slate-600 rounded text-left">
                                        <div className="p-2 bg-slate-900 rounded text-cyan-400"><s.icon size={24}/></div>
                                        <div><div className="font-bold">{s.name}</div><div className="text-sm text-slate-400">{s.desc}</div></div>
                                    </button>
                                ))}
                            </div>
                        </div>
                    </div>
                );
            }

            return (
               <div className="h-screen flex flex-col bg-slate-950 text-slate-200 overflow-hidden">
                    <div className="h-14 border-b border-slate-800 flex items-center justify-between px-6 bg-slate-900">
                        <div className="flex items-center gap-2"><Icons.Layers className="text-cyan-400" /><span className="font-bold tracking-wider">NEXUS STUDIO</span></div>
                        <div className="flex gap-4 text-xs font-mono text-slate-400"><span>PERF: {stats.performance}%</span><span>SOUL: {stats.quality}%</span></div>
                    </div>
                    <div className="flex-1 flex overflow-hidden">
                        <div className="w-1/3 border-r border-slate-800 bg-slate-900/50 p-4 flex flex-col">
                            <h1 className="text-xl font-bold text-white mb-2">{scenarios[0].title}</h1>
                            <div className="space-y-2 flex-1">
                                {scenarios[0].plan.map(step => (
                                    <div key={step.id} onClick={() => gameState === 'planning' && setSelectedSteps(p => ({...p, [step.id]: !p[step.id]}))} className={`p-3 border rounded cursor-pointer ${selectedSteps[step.id] ? 'border-cyan-500 bg-cyan-900/20' : 'border-slate-700 bg-slate-900'}`}>
                                        <div className="flex justify-between"><span className="font-bold text-sm">{step.text}</span>{selectedSteps[step.id] && <Icons.CheckCircle size={16} className="text-cyan-400"/>}</div>
                                    </div>
                                ))}
                            </div>
                            {gameState === 'planning' && <button onClick={executePlan} className="w-full bg-cyan-600 hover:bg-cyan-500 text-white font-bold py-3 rounded mt-4 flex items-center justify-center gap-2"><Icons.Play size={18} /> EXECUTE</button>}
                        </div>
                        <div className="w-2/3 bg-[#0d1117] flex flex-col">
                            <div className="px-4 py-2 bg-[#0d1117] text-cyan-400 text-xs font-mono border-t-2 border-t-cyan-500 flex items-center gap-2"><Icons.Code size={12}/> {scenarios[0].file}</div>
                            <div className="flex-1 p-4 font-mono text-sm overflow-auto text-slate-300"><pre>{scenarios[0].codeSnippet}</pre></div>
                            <div className="h-48 border-t border-slate-800 bg-[#0f172a] p-3 font-mono text-xs overflow-y-auto">
                                <div className="text-slate-500 mb-2 border-b border-slate-800 pb-1 flex items-center gap-2"><Icons.Terminal size={12}/> NEXUS TERMINAL</div>
                                {logs.map((l, i) => <div key={i} className="text-cyan-400/80 mb-1">{l}</div>)}
                            </div>
                        </div>
                    </div>
               </div>
            );
        };
        const root = ReactDOM.createRoot(document.getElementById('root'));
        root.render(<App />);
    </script>
</body>
</html>