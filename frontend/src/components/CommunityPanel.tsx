import React from 'react';
import { BookOpen, FileText, Zap } from 'lucide-react';
import { motion } from 'framer-motion';

interface Community {
    id: number;
    summary: string;
}

interface CommunityPanelProps {
    communities: Community[];
    onGenerateReport: (id: number) => void;
    onHighlightCommunity: (id: number) => void;
    isGenerating: boolean;
}

export const CommunityPanel: React.FC<CommunityPanelProps> = ({ 
    communities, 
    onGenerateReport, 
    onHighlightCommunity,
    isGenerating 
}) => {
    return (
        <div className="flex flex-col h-full gap-4">
            <h3 className="font-bold flex items-center gap-2 text-primary">
                <BookOpen className="w-4 h-4" /> Thematic Clusters
            </h3>
            
            <div className="flex-1 overflow-y-auto space-y-3 pr-2 scrollbar-hide">
                {communities.length === 0 && (
                    <div className="text-center py-10 opacity-30 text-sm italic">
                        No communities detected yet. Run ingestion to discover themes.
                    </div>
                )}
                {communities.map((comm) => (
                    <motion.div
                        key={comm.id}
                        initial={{ opacity: 0, x: 20 }}
                        animate={{ opacity: 1, x: 0 }}
                        className="glass p-4 rounded-xl border border-white/5 hover:border-primary/30 transition-all cursor-pointer group relative overflow-hidden"
                        onClick={() => onHighlightCommunity(comm.id)}
                    >
                        <div className="absolute top-0 left-0 w-1 h-full bg-primary/40 group-hover:bg-primary transition-colors"></div>
                        <div className="flex justify-between items-start mb-2">
                            <span className="text-[10px] font-bold tracking-widest text-primary uppercase">Cluster #{comm.id}</span>
                        </div>
                        <p className="text-xs text-gray-300 leading-relaxed line-clamp-3 mb-4">
                            {comm.summary}
                        </p>
                        <button
                            disabled={isGenerating}
                            onClick={(e) => {
                                e.stopPropagation();
                                onGenerateReport(comm.id);
                            }}
                            className="w-full flex items-center justify-center gap-2 py-2 bg-primary/10 hover:bg-primary text-primary hover:text-white rounded-lg text-[10px] font-bold uppercase tracking-wider transition-all disabled:opacity-50"
                        >
                            <FileText className="w-3 h-3" />
                            {isGenerating ? "Synthesizing..." : "Generate Research Report"}
                        </button>
                    </motion.div>
                ))}
            </div>
            
            <div className="p-3 bg-accent/5 border border-accent/10 rounded-xl">
                <div className="flex items-center gap-2 mb-1">
                    <Zap className="w-3 h-3 text-accent" />
                    <span className="text-[10px] font-bold text-accent uppercase">Expert Insight</span>
                </div>
                <p className="text-[10px] text-gray-400">
                    Communities are automatically partitioned using the Louvain algorithm to discover high-density knowledge regions.
                </p>
            </div>
        </div>
    );
};
