import React, { useState, useEffect } from 'react';
import { Upload, Search, MessageSquare, Database, Share2, BrainCircuit, Clock, Calendar } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { GraphCanvas } from './components/GraphCanvas';
import { CommunityPanel } from './components/CommunityPanel';
import axios from 'axios';

const API_BASE = "http://localhost:8000";

const App: React.FC = () => {
  const [query, setQuery] = useState("");
  const [graphData, setGraphData] = useState({ nodes: [], links: [] });
  const [communities, setCommunities] = useState<any[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [isGeneratingReport, setIsGeneratingReport] = useState(false);
  const [messages, setMessages] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState('chat');
  const [selectedReport, setSelectedReport] = useState<string | null>(null);
  const [timelineValue, setTimelineValue] = useState<number>(Date.now() / 1000);
  const [isTemporalMode, setIsTemporalMode] = useState(false);
  const [trends, setTrends] = useState<any[]>([]);

  useEffect(() => {
    fetchGraph();
    fetchTrends();
  }, []);

  const fetchTrends = async () => {
    try {
      const res = await axios.get(`${API_BASE}/analytics/trends`);
      setTrends(res.data.trends);
    } catch (e) { console.error("Trends fetch failed", e); }
  };

  const fetchGraph = async () => {
    try {
      const res = await axios.get(`${API_BASE}/graph`);
      const formatted = {
        nodes: res.data.nodes.map((n: any) => ({ ...n, label: n.id })),
        links: res.data.edges.map((e: any) => ({ ...e, source: e.source, target: e.target }))
      };
      setGraphData(formatted);

      const uniqueComms = Array.from(new Set(res.data.nodes
        .filter((n: any) => n.community_id !== undefined && n.community_id !== null)
        .map((n: any) => n.community_id)
      )).map(id => ({
        id: id as number,
        summary: `Thematic cluster of entities related to the knowledge graph region #${id}.`
      }));
      setCommunities(uniqueComms);
    } catch (e) { console.error("Graph fetch failed", e); }
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files) return;
    setIsUploading(true);
    const formData = new FormData();
    formData.append('file', e.target.files[0]);
    try {
      await axios.post(`${API_BASE}/upload`, formData);
      alert("Processing started...");
    } catch (e) { alert("Upload failed"); }
    setIsUploading(false);
  };

  const handleGenerateReport = async (communityId: number) => {
    setIsGeneratingReport(true);
    try {
      const res = await axios.get(`${API_BASE}/report/${communityId}`);
      const report = res.data.report;
      setSelectedReport(report);
      setActiveTab('chat');
      setMessages(prev => [...prev, { role: 'ai', content: `### Research Report: Community #${communityId}\n\n${report}` }]);
    } catch (e) {
      alert("Failed to generate report");
    }
    setIsGeneratingReport(false);
  };

  const handleHighlightCommunity = (id: number) => {
    console.log("Highlighting community", id);
  };

  const handleTemporalQuery = async () => {
    if (!query) return;
    const userMsg = { role: 'user', content: `${query} (As of ${new Date(timelineValue * 1000).toLocaleDateString()})` };
    setMessages(prev => [...prev, userMsg]);
    setQuery("");

    try {
      const res = await axios.post(`${API_BASE}/query/temporal`, {
        query,
        timestamp: timelineValue
      });
      setMessages(prev => [...prev, { role: 'ai', content: res.data.answer }]);

      const formatted = {
        nodes: res.data.graph_entities.map((id: string) => ({ id, label: id })),
        links: res.data.graph_relationships.map((e: any) => ({ ...e, source: e.source, target: e.target }))
      };
      setGraphData(formatted);
    } catch (e) {
      setMessages(prev => [...prev, { role: 'ai', content: "Temporal reasoning error." }]);
    }
  };

  const handleQuery = async () => {
    if (isTemporalMode) return handleTemporalQuery();
    if (!query) return;
    const userMsg = { role: 'user', content: query };
    setMessages(prev => [...prev, userMsg]);
    setQuery("");

    try {
      const res = await axios.post(`${API_BASE}/query`, { query });
      setMessages(prev => [...prev, { role: 'ai', content: res.data.answer }]);
      fetchGraph();
    } catch (e) {
      setMessages(prev => [...prev, { role: 'ai', content: "System error communicating with the RAG engine." }]);
    }
  };

  return (
    <div className="flex h-screen w-full bg-background overflow-hidden relative">
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-primary/20 blur-[120px] rounded-full animate-pulse-slow"></div>
      <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-accent/20 blur-[120px] rounded-full animate-pulse-slow delay-1000"></div>

      <nav className="w-16 lg:w-64 border-r border-white/5 glass flex flex-col items-center lg:items-stretch p-4 z-20">
        <div className="flex items-center gap-3 px-2 mb-10">
          <BrainCircuit className="w-8 h-8 text-primary" />
          <span className="hidden lg:block font-bold text-xl tracking-tight">ChronoGraph <span className="text-primary italic">AI</span></span>
        </div>

        <div className="space-y-2 flex-1 w-full">
          {[
            { id: 'chat', icon: MessageSquare, label: 'Intelligent Chat' },
            { id: 'graph', icon: Share2, label: 'Entity Explorer' },
            { id: 'data', icon: Database, label: 'Knowledge Base' },
            { id: 'agents', icon: BrainCircuit, label: 'Research Agents' }
          ].map(item => (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-200 ${activeTab === item.id ? 'bg-primary/20 text-primary border border-primary/20 shadow-lg glow-btn' : 'text-gray-400 hover:text-white hover:bg-white/5'}`}
            >
              <item.icon className="w-5 h-5 shrink-0" />
              <span className="hidden lg:block font-medium">{item.label}</span>
            </button>
          ))}
        </div>

        <div className="w-full mt-auto">
          <label className="cursor-pointer w-full flex items-center justify-center gap-2 bg-foreground text-background font-bold py-3 rounded-xl hover:bg-white transition-all shadow-xl active:scale-95">
            <Upload className="w-5 h-5" />
            <span className="hidden lg:block">Ingest Documents</span>
            <input type="file" className="hidden" onChange={handleUpload} />
          </label>
        </div>
      </nav>

      <main className="flex-1 flex flex-col relative z-10 px-6 py-8 overflow-hidden">
        <header className="flex justify-between items-center mb-6">
          <div className="flex flex-col">
            <h1 className="text-2xl font-bold tracking-tight">
              {activeTab === 'chat' && "Conversational Intelligence"}
              {activeTab === 'graph' && "Semantic Topology"}
              {activeTab === 'data' && "Managed Knowledge"}
            </h1>
            {isTemporalMode && (
              <div className="flex items-center gap-2 mt-1 text-[10px] uppercase font-bold text-accent tracking-widest">
                <Clock className="w-3 h-3" /> Temporal Reasoning Active
              </div>
            )}
          </div>

          <div className="flex items-center gap-4">
            {/* Timeline Slider */}
            <div className="glass px-4 py-2 rounded-xl flex items-center gap-4 border-white/5">
              <div className="flex items-center gap-2">
                <Calendar className="w-4 h-4 text-primary" />
                <span className="text-xs font-mono font-bold">{new Date(timelineValue * 1000).toLocaleDateString()}</span>
              </div>
              <input
                type="range"
                min={Date.now() / 1000 - 31536000} // 1 year ago
                max={Date.now() / 1000}
                value={timelineValue}
                onChange={(e) => setTimelineValue(Number(e.target.value))}
                className="w-32 lg:w-48 accent-primary h-1 bg-white/10 rounded-lg appearance-none cursor-pointer"
              />
              <button
                onClick={() => setIsTemporalMode(!isTemporalMode)}
                className={`p-2 rounded-lg transition-all ${isTemporalMode ? 'bg-accent text-white shadow-lg shadow-accent/20' : 'bg-white/5 text-gray-400'}`}
                title="Toggle Temporal Reasoning"
              >
                <Clock className="w-4 h-4" />
              </button>
            </div>

            <div className={`px-3 py-1 rounded-full text-xs font-bold border ${isUploading ? 'bg-yellow-500/10 border-yellow-500 text-yellow-500 animate-pulse' : 'bg-green-500/10 border-green-500 text-green-500'}`}>
              {isUploading ? "PROCESSOR ACTIVE" : "SYSTEM READY"}
            </div>
          </div>
        </header>

        <section className="flex-1 min-h-0 flex gap-6">
          <div className="flex-1 flex flex-col gap-6 min-w-0">
            {activeTab === 'graph' ? (
              <div className="flex-1 flex gap-6 min-h-0">
                <div className="flex-[3] min-h-0">
                  <GraphCanvas data={graphData} />
                </div>
                <div className="w-80 flex-col hidden xl:flex">
                  <CommunityPanel
                    communities={communities}
                    onGenerateReport={handleGenerateReport}
                    onHighlightCommunity={handleHighlightCommunity}
                    isGenerating={isGeneratingReport}
                  />
                </div>
              </div>
            ) : (
              <>
                <div className="flex-1 overflow-y-auto space-y-4 pr-2 scrollbar-hide">
                  <AnimatePresence>
                    {selectedReport && (
                      <motion.div
                        initial={{ opacity: 0, scale: 0.9 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0, scale: 0.9 }}
                        className="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-black/80 backdrop-blur-sm"
                      >
                        <div className="glass w-full max-w-4xl max-h-[80vh] overflow-y-auto p-10 rounded-3xl relative">
                          <button onClick={() => setSelectedReport(null)} className="absolute top-6 right-6 p-2 hover:bg-white/10 rounded-full transition-colors">
                            <Search className="w-6 h-6 rotate-45" />
                          </button>
                          <div className="prose prose-invert max-w-none">
                            <p className="whitespace-pre-wrap text-gray-200 leading-relaxed font-sans mt-4">{selectedReport}</p>
                          </div>
                        </div>
                      </motion.div>
                    )}
                    {messages.length === 0 && (
                      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="h-full flex flex-col items-center justify-center text-center max-w-md mx-auto opacity-50">
                        <Share2 className="w-16 h-16 mb-4 text-primary" />
                        <h2 className="text-xl font-bold mb-2">Welcome to your Knowledge Hub</h2>
                        <p className="text-sm">Ingest documents to build a Knowledge Graph and perform hybrid reasoning in real-time.</p>
                      </motion.div>
                    )}
                    {messages.map((m, i) => (
                      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                        <div className={`max-w-[80%] rounded-2xl px-5 py-3 ${m.role === 'user' ? 'bg-primary text-white shadow-lg shadow-primary/20' : 'glass'}`}>
                          <p className="whitespace-pre-wrap leading-relaxed text-[15px]">{m.content}</p>
                        </div>
                      </motion.div>
                    ))}
                  </AnimatePresence>
                </div>

                <div className="glass p-3 rounded-2xl flex items-center gap-3 pr-4 shadow-2xl focus-within:border-primary/50 transition-colors group">
                  <div className="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center text-primary group-focus-within:bg-primary group-focus-within:text-white transition-all">
                    <Search className="w-5 h-5" />
                  </div>
                  <input
                    value={query}
                    onChange={e => setQuery(e.target.value)}
                    onKeyDown={e => e.key === 'Enter' && handleQuery()}
                    placeholder={isTemporalMode ? "Ask about knowledge at this point in time..." : "Ask your Knowledge Graph anything..."}
                    className="flex-1 bg-transparent border-none outline-none text-[15px] py-3 h-full"
                  />
                  <button onClick={handleQuery} className="bg-primary/10 hover:bg-primary text-primary hover:text-white p-2 rounded-lg transition-all active:scale-95">
                    <Search className="w-5 h-5" />
                  </button>
                </div>
              </>
            )}
          </div>

          {activeTab === 'chat' && (
            <aside className="hidden xl:flex w-80 flex-col gap-6">
              <div className="glass p-6 rounded-2xl h-1/2 flex flex-col">
                <h3 className="font-bold mb-4 flex items-center gap-2"><Share2 className="w-4 h-4 text-primary" /> Topology Preview</h3>
                <div className="flex-1 bg-black/30 rounded-xl overflow-hidden pointer-events-none opacity-60">
                  <GraphCanvas data={graphData} />
                </div>
              </div>
              <div className="glass p-6 rounded-2xl flex-1 flex flex-col min-h-0">
                <h3 className="font-bold mb-4 flex items-center gap-2">
                  <Database className="w-4 h-4 text-primary" /> Knowledge Trends
                </h3>
                <div className="flex-1 overflow-y-auto space-y-3 pr-2 scrollbar-hide">
                  {trends.length === 0 && <p className="text-xs text-gray-500 italic">No trends detected yet.</p>}
                  {trends.map((t, i) => (
                    <div key={i} className="p-3 bg-white/5 rounded-xl border border-white/5 flex flex-col gap-1 hover:border-primary/30 transition-colors">
                      <div className="flex justify-between items-center">
                        <span className="font-bold text-sm text-gray-200">{t.name}</span>
                        <span className={`text-[10px] font-mono px-2 py-0.5 rounded-full ${t.velocity > 0.8 ? 'bg-green-500/20 text-green-400' : 'bg-blue-500/20 text-blue-400'}`}>
                          {Math.round(t.velocity * 100)}% VELOCITY
                        </span>
                      </div>
                      <div className="w-full bg-white/5 h-1 rounded-full overflow-hidden">
                        <div className="bg-primary h-full" style={{ width: `${t.velocity * 100}%` }}></div>
                      </div>
                    </div>
                  ))}
                </div>
                <div className="mt-4 pt-4 border-t border-white/5 space-y-2">
                  <div className="flex justify-between text-[10px] text-gray-400 font-mono">
                    <span>ENTITIES</span>
                    <span className="text-primary">{graphData.nodes.length}</span>
                  </div>
                  <div className="flex justify-between text-[10px] text-gray-400 font-mono">
                    <span>RELATIONSHIPS</span>
                    <span className="text-primary">{graphData.links.length}</span>
                  </div>
                </div>
              </div>
            </aside>
          )}
          {activeTab === 'agents' && (
            <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-6 overflow-y-auto pr-2 scrollbar-hide">
              <div className="glass p-8 rounded-3xl flex flex-col gap-4 border-primary/20 bg-primary/5">
                <h3 className="text-xl font-bold flex items-center gap-3"><BrainCircuit className="text-primary" /> Discovery Agent</h3>
                <p className="text-sm text-gray-400">Monitoring arXiv and research repositories for new breakthroughs.</p>
                <div className="flex-1 flex flex-col items-center justify-center opacity-40">
                  <Clock className="w-12 h-12 mb-2" />
                  <span className="text-xs font-mono">NEXT SCAN: 00:00 UTC</span>
                </div>
              </div>
              <div className="glass p-8 rounded-3xl flex flex-col gap-4 border-accent/20 bg-accent/5">
                <h3 className="text-xl font-bold flex items-center gap-3"><Share2 className="text-accent" /> Trend Alerts</h3>
                <div className="space-y-4">
                  {trends.map((t, i) => (
                    <div key={i} className="flex justify-between items-center p-3 bg-white/5 rounded-xl">
                      <span className="font-bold">{t.name}</span>
                      <span className="text-[10px] bg-accent/20 text-accent px-2 py-1 rounded-full uppercase tracking-tighter">Velocity Spike</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </section>
      </main>
    </div>
  );
};

export default App;
