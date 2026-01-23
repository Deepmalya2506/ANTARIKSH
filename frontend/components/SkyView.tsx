
import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';
import { BackendResult } from '../types';

interface Props {
  results: BackendResult[];
}

const SkyView: React.FC<Props> = ({ results }) => {
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!svgRef.current || results.length === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const width = svgRef.current.clientWidth;
    const height = svgRef.current.clientHeight;
    const margin = 60;

    // Projection-like scales for RA (0 to 360) and Dec (-90 to 90)
    const xScale = d3.scaleLinear()
      .domain([0, 360])
      .range([width - margin, margin]); // Reversed for correct astronomical viewing

    const yScale = d3.scaleLinear()
      .domain([-90, 90])
      .range([height - margin, margin]);

    // Grid lines
    const gridColor = "rgba(255,255,255,0.03)";
    
    // RA Lines
    svg.selectAll(".ra-line")
      .data(d3.range(0, 361, 30))
      .enter().append("line")
      .attr("x1", d => xScale(d))
      .attr("x2", d => xScale(d))
      .attr("y1", margin)
      .attr("y2", height - margin)
      .attr("stroke", gridColor)
      .attr("stroke-dasharray", "4,4");

    // Dec Lines
    svg.selectAll(".dec-line")
      .data(d3.range(-90, 91, 30))
      .enter().append("line")
      .attr("x1", margin)
      .attr("x2", width - margin)
      .attr("y1", d => yScale(d))
      .attr("y2", d => yScale(d))
      .attr("stroke", gridColor)
      .attr("stroke-dasharray", "4,4");

    // Plot galaxies
    const points = svg.selectAll(".galaxy-point")
      .data(results)
      .enter().append("g")
      .attr("class", "galaxy-point");

    points.append("circle")
      .attr("cx", d => xScale(d.profile.ra))
      .attr("cy", d => yScale(d.profile.dec))
      .attr("r", d => 6 + (d.similarity * 8))
      .attr("fill", "#3b82f6")
      .attr("fill-opacity", 0.4)
      .attr("stroke", "#60a5fa")
      .attr("stroke-width", 1.5)
      .attr("class", "cursor-crosshair hover:fill-blue-400 hover:fill-opacity-80 transition-all");

    points.append("text")
      .attr("x", d => xScale(d.profile.ra) + 12)
      .attr("y", d => yScale(d.profile.dec) + 4)
      .text(d => d.profile.filename)
      .attr("fill", "rgba(255,255,255,0.4)")
      .attr("font-size", "8px")
      .attr("font-weight", "700")
      .attr("font-family", "JetBrains Mono");

    // Axes
    const xAxis = d3.axisBottom(xScale).ticks(12).tickSize(0).tickPadding(15);
    const yAxis = d3.axisLeft(yScale).ticks(6).tickSize(0).tickPadding(15);

    svg.append("g")
      .attr("transform", `translate(0, ${height - margin})`)
      .call(xAxis)
      .attr("color", "rgba(255,255,255,0.2)")
      .style("font-size", "8px")
      .style("font-family", "JetBrains Mono")
      .select(".domain").remove();

    svg.append("g")
      .attr("transform", `translate(${margin}, 0)`)
      .call(yAxis)
      .attr("color", "rgba(255,255,255,0.2)")
      .style("font-size", "8px")
      .style("font-family", "JetBrains Mono")
      .select(".domain").remove();

  }, [results]);

  return (
    <div className="w-full h-full min-h-[500px] bg-slate-950/20 border border-white/5 rounded-[40px] relative overflow-hidden backdrop-blur-md">
      <div className="absolute top-6 left-8 bg-slate-900/80 border border-white/10 px-4 py-2 rounded-full text-[9px] font-black text-slate-400 flex items-center gap-3 backdrop-blur-xl z-10 uppercase tracking-widest">
        <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse shadow-[0_0_8px_#3b82f6]"></div>
        Celestial Coordinate Projection (α, δ)
      </div>
      <svg ref={svgRef} className="w-full h-full" />
    </div>
  );
};

export default SkyView;
