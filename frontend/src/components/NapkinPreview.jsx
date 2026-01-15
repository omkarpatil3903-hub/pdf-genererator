import { useEffect, useRef, useState } from 'react';
import mermaid from 'mermaid';
import { GitBranch, BarChart3, AlertCircle } from 'lucide-react';
import { cn } from '../lib/utils';

// Initialize Mermaid with hand-drawn look
mermaid.initialize({
    startOnLoad: false,
    theme: 'base',
    look: 'handDrawn',
    securityLevel: 'loose',
    flowchart: {
        htmlLabels: true,
        curve: 'basis'
    }
});

/**
 * MermaidDiagram Component
 * Renders Mermaid diagrams with hand-drawn style
 */
function MermaidDiagram({ code }) {
    const containerRef = useRef(null);
    const [error, setError] = useState(null);
    const [svgContent, setSvgContent] = useState('');

    useEffect(() => {
        if (!code || !containerRef.current) return;

        const renderDiagram = async () => {
            try {
                setError(null);
                const id = `mermaid-${Date.now()}`;
                const { svg } = await mermaid.render(id, code);
                setSvgContent(svg);
            } catch (err) {
                console.error('Mermaid render error:', err);
                setError(err.message || 'Failed to render diagram');
            }
        };

        renderDiagram();
    }, [code]);

    if (error) {
        return (
            <div className="flex items-center gap-2 p-4 bg-red-50 text-red-600 rounded-lg">
                <AlertCircle className="w-5 h-5" />
                <span className="text-sm">Diagram error: {error}</span>
            </div>
        );
    }

    return (
        <div
            ref={containerRef}
            className="mermaid-container overflow-auto"
            dangerouslySetInnerHTML={{ __html: svgContent }}
        />
    );
}

/**
 * RoughBarChart Component
 * Simple hand-drawn style bar chart using SVG
 */
function RoughBarChart({ data }) {
    if (!data || data.length === 0) return null;

    const maxValue = Math.max(...data.map(d => d.value));
    const barWidth = 50;
    const gap = 20;
    const chartHeight = 200;
    const chartWidth = data.length * (barWidth + gap) + gap;

    return (
        <svg
            viewBox={`0 0 ${chartWidth} ${chartHeight + 60}`}
            className="w-full h-auto"
            style={{ fontFamily: "'Architects Daughter', cursive" }}
        >
            {/* Grid lines - sketchy style */}
            {[0.25, 0.5, 0.75, 1].map((ratio, i) => (
                <g key={i}>
                    <line
                        x1={gap}
                        y1={chartHeight - (chartHeight * ratio)}
                        x2={chartWidth - gap}
                        y2={chartHeight - (chartHeight * ratio)}
                        stroke="#cbd5e1"
                        strokeWidth="1"
                        strokeDasharray="5,5"
                    />
                    <text
                        x={5}
                        y={chartHeight - (chartHeight * ratio) + 4}
                        fill="#64748b"
                        fontSize="10"
                    >
                        {Math.round(maxValue * ratio)}
                    </text>
                </g>
            ))}

            {/* Bars */}
            {data.map((item, index) => {
                const barHeight = (item.value / maxValue) * chartHeight;
                const x = gap + index * (barWidth + gap);
                const y = chartHeight - barHeight;

                // Colors for bars
                const colors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4'];
                const color = colors[index % colors.length];

                return (
                    <g key={index}>
                        {/* Bar with sketchy effect */}
                        <rect
                            x={x}
                            y={y}
                            width={barWidth}
                            height={barHeight}
                            fill={color}
                            opacity="0.8"
                            rx="4"
                            style={{
                                filter: 'url(#roughness)'
                            }}
                        />
                        {/* Bar border - hand-drawn style */}
                        <rect
                            x={x}
                            y={y}
                            width={barWidth}
                            height={barHeight}
                            fill="none"
                            stroke={color}
                            strokeWidth="2"
                            rx="4"
                            strokeDasharray="3,2"
                        />
                        {/* Value label */}
                        <text
                            x={x + barWidth / 2}
                            y={y - 8}
                            textAnchor="middle"
                            fill="#334155"
                            fontSize="14"
                            fontWeight="600"
                        >
                            {item.value}
                        </text>
                        {/* Label */}
                        <text
                            x={x + barWidth / 2}
                            y={chartHeight + 20}
                            textAnchor="middle"
                            fill="#475569"
                            fontSize="11"
                        >
                            {item.label.length > 8 ? item.label.slice(0, 8) + '...' : item.label}
                        </text>
                    </g>
                );
            })}

            {/* SVG Filter for roughness effect */}
            <defs>
                <filter id="roughness">
                    <feTurbulence type="turbulence" baseFrequency="0.05" numOctaves="2" result="noise" />
                    <feDisplacementMap in="SourceGraphic" in2="noise" scale="2" />
                </filter>
            </defs>
        </svg>
    );
}

/**
 * NapkinPreview Component
 * Displays Mermaid diagram and bar chart in a Napkin-style preview
 */
export default function NapkinPreview({ analysisData }) {
    const hasDiagram = analysisData?.mermaid_code;
    const hasChartData = analysisData?.chart_data?.length > 0;
    const hasContent = hasDiagram || hasChartData || analysisData?.executive_summary;

    if (!hasContent) {
        return (
            <div className="h-full flex flex-col items-center justify-center text-slate-400 p-8">
                <div className="sketchy-border p-8 text-center">
                    <GitBranch className="w-12 h-12 mx-auto mb-4 opacity-50" />
                    <h3 className="sketch-title text-xl mb-2">Live Napkin Preview</h3>
                    <p className="text-sm">
                        Your AI-generated diagrams and charts will appear here after analysis
                    </p>
                </div>
            </div>
        );
    }

    return (
        <div className="space-y-6 animate-fade-in">
            {/* Executive Summary */}
            {analysisData?.executive_summary && (
                <div className="napkin-card">
                    <h3 className="sketch-title text-2xl mb-4">📋 Executive Summary</h3>
                    <p className="text-slate-700 leading-relaxed">
                        {analysisData.executive_summary}
                    </p>
                </div>
            )}

            {/* Strategic Observations */}
            {analysisData?.strategic_observations?.length > 0 && (
                <div className="napkin-card">
                    <h3 className="sketch-title text-2xl mb-4">💡 Strategic Observations</h3>
                    <ul className="space-y-3">
                        {analysisData.strategic_observations.map((obs, index) => (
                            <li key={index} className="flex gap-3 text-slate-700">
                                <span className="flex-shrink-0 w-6 h-6 bg-primary-100 text-primary-600 rounded-full flex items-center justify-center text-sm font-semibold">
                                    {index + 1}
                                </span>
                                <span>{obs}</span>
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {/* Mermaid Diagram */}
            {hasDiagram && (
                <div className="sketchy-border bg-white p-4">
                    <div className="flex items-center gap-2 mb-4">
                        <GitBranch className="w-5 h-5 text-primary-600" />
                        <h3 className="sketch-title text-xl">Process Flow</h3>
                    </div>
                    <MermaidDiagram code={analysisData.mermaid_code} />
                </div>
            )}

            {/* Bar Chart */}
            {hasChartData && (
                <div className="sketchy-border bg-white p-4">
                    <div className="flex items-center gap-2 mb-4">
                        <BarChart3 className="w-5 h-5 text-primary-600" />
                        <h3 className="sketch-title text-xl">Impact Analysis</h3>
                    </div>
                    <div className="chart-container">
                        <RoughBarChart data={analysisData.chart_data} />
                    </div>
                </div>
            )}
        </div>
    );
}
