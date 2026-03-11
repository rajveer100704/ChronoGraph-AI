import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';

interface Node extends d3.SimulationNodeDatum {
    id: string;
    label: string;
    type: string;
}

interface Link extends d3.SimulationLinkDatum<Node> {
    source: string;
    target: string;
    type: string;
}

interface GraphData {
    nodes: Node[];
    links: Link[];
}

export const GraphCanvas: React.FC<{ data: GraphData }> = ({ data }) => {
    const svgRef = useRef<SVGSVGElement>(null);

    useEffect(() => {
        if (!svgRef.current || !data.nodes.length) return;

        const width = svgRef.current.clientWidth;
        const height = svgRef.current.clientHeight;

        const svg = d3.select(svgRef.current);
        svg.selectAll("*").remove();

        const g = svg.append("g");

        // Zoom behavior
        svg.call(d3.zoom<SVGSVGElement, unknown>().on("zoom", (event: any) => {
            g.attr("transform", event.transform);
        }));

        const simulation = d3.forceSimulation<Node>(data.nodes)
            .force("link", d3.forceLink<Node, Link>(data.links).id(d => d.id).distance(100))
            .force("charge", d3.forceManyBody().strength(-300))
            .force("center", d3.forceCenter(width / 2, height / 2));

        const link = g.append("g")
            .attr("stroke", "#ffffff22")
            .selectAll("line")
            .data(data.links)
            .join("line")
            .attr("stroke-width", 1.5);

        const node = g.append("g")
            .selectAll("g")
            .data(data.nodes)
            .join("g")
            .call(d3.drag<any, Node>()
                .on("start", (event: any, d: any) => {
                    if (!event.active) simulation.alphaTarget(0.3).restart();
                    d.fx = d.x;
                    d.fy = d.y;
                })
                .on("drag", (event: any, d: any) => {
                    d.fx = event.x;
                    d.fy = event.y;
                })
                .on("end", (event: any, d: any) => {
                    if (!event.active) simulation.alphaTarget(0);
                    d.fx = null;
                    d.fy = null;
                })
            );

        node.append("circle")
            .attr("r", 8)
            .attr("fill", d => d.type === 'ORG' ? '#6366f1' : d.type === 'PERSON' ? '#a855f7' : '#10b981')
            .attr("stroke", "#fff")
            .attr("stroke-width", 2);

        node.append("text")
            .text(d => d.label)
            .attr("x", 12)
            .attr("y", 4)
            .attr("fill", "#fff")
            .style("font-size", "12px")
            .style("pointer-events", "none");

        simulation.on("tick", () => {
            link
                .attr("x1", d => (d.source as any).x)
                .attr("y1", d => (d.source as any).y)
                .attr("x2", d => (d.target as any).x)
                .attr("y2", d => (d.target as any).y);

            node.attr("transform", d => `translate(${d.x},${d.y})`);
        });

        return () => { simulation.stop(); };
    }, [data]);

    return (
        <div className="w-full h-full relative overflow-hidden bg-background/50 rounded-xl border border-white/5 shadow-2xl">
            <svg ref={svgRef} className="w-full h-full cursor-grab active:cursor-grabbing" />
        </div>
    );
};
