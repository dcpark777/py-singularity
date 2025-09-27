"""Visualization capabilities for lineage graphs."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from .graph import LineageGraph, Node, Edge, NodeType, EdgeType


class LineageVisualizer:
    """Visualizer for lineage graphs."""
    
    def __init__(self):
        """Initialize the visualizer."""
        pass
    
    def to_dot(self, graph: LineageGraph, output_file: Optional[Union[str, Path]] = None) -> str:
        """Convert lineage graph to DOT format for Graphviz.
        
        Args:
            graph: Lineage graph to visualize
            output_file: Optional file to write DOT content to
            
        Returns:
            DOT format string
        """
        dot_lines = [
            f'digraph "{graph.name}" {{',
            '  rankdir=TB;',
            '  node [shape=box, style=filled];',
            '  edge [color=gray];',
            ''
        ]
        
        # Add nodes
        for node in graph.get_nodes():
            color = self._get_node_color(node.node_type)
            label = self._escape_label(node.name)
            dot_lines.append(f'  "{node.id}" [label="{label}", fillcolor="{color}"];')
        
        dot_lines.append('')
        
        # Add edges
        for edge in graph.get_edges():
            edge_style = self._get_edge_style(edge.edge_type)
            dot_lines.append(f'  "{edge.source_id}" -> "{edge.target_id}" [{edge_style}];')
        
        dot_lines.append('}')
        
        dot_content = '\n'.join(dot_lines)
        
        if output_file:
            output_path = Path(output_file)
            output_path.write_text(dot_content, encoding='utf-8')
        
        return dot_content
    
    def to_json(self, graph: LineageGraph, output_file: Optional[Union[str, Path]] = None) -> str:
        """Convert lineage graph to JSON format.
        
        Args:
            graph: Lineage graph to serialize
            output_file: Optional file to write JSON content to
            
        Returns:
            JSON format string
        """
        json_data = graph.to_dict()
        json_content = json.dumps(json_data, indent=2, default=str)
        
        if output_file:
            output_path = Path(output_file)
            output_path.write_text(json_content, encoding='utf-8')
        
        return json_content
    
    def to_mermaid(self, graph: LineageGraph, output_file: Optional[Union[str, Path]] = None) -> str:
        """Convert lineage graph to Mermaid format.
        
        Args:
            graph: Lineage graph to visualize
            output_file: Optional file to write Mermaid content to
            
        Returns:
            Mermaid format string
        """
        mermaid_lines = [
            'graph TD',
            ''
        ]
        
        # Add nodes
        for node in graph.get_nodes():
            node_type = self._get_mermaid_node_type(node.node_type)
            label = self._escape_mermaid_label(node.name)
            mermaid_lines.append(f'  {node.id}[{label}]')
        
        mermaid_lines.append('')
        
        # Add edges
        for edge in graph.get_edges():
            edge_style = self._get_mermaid_edge_style(edge.edge_type)
            mermaid_lines.append(f'  {edge.source_id} {edge_style} {edge.target_id}')
        
        mermaid_content = '\n'.join(mermaid_lines)
        
        if output_file:
            output_path = Path(output_file)
            output_path.write_text(mermaid_content, encoding='utf-8')
        
        return mermaid_content
    
    def to_html(self, graph: LineageGraph, output_file: Optional[Union[str, Path]] = None) -> str:
        """Convert lineage graph to interactive HTML format.
        
        Args:
            graph: Lineage graph to visualize
            output_file: Optional file to write HTML content to
            
        Returns:
            HTML format string
        """
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Lineage Graph: {graph.name}</title>
    <script src="https://d3js.org/d3.v7.min.js"></script>
    <style>
        .node {{
            cursor: pointer;
        }}
        .node circle {{
            fill: #fff;
            stroke: #000;
            stroke-width: 2px;
        }}
        .node text {{
            font: 12px sans-serif;
            text-anchor: middle;
        }}
        .link {{
            fill: none;
            stroke: #999;
            stroke-width: 2px;
        }}
        .tooltip {{
            position: absolute;
            padding: 10px;
            background: rgba(0, 0, 0, 0.8);
            color: white;
            border-radius: 5px;
            pointer-events: none;
            opacity: 0;
        }}
    </style>
</head>
<body>
    <div id="graph"></div>
    <div class="tooltip" id="tooltip"></div>
    
    <script>
        const data = {self.to_json(graph)};
        
        const width = 1200;
        const height = 800;
        
        const svg = d3.select("#graph")
            .append("svg")
            .attr("width", width)
            .attr("height", height);
        
        const g = svg.append("g");
        
        const tooltip = d3.select("#tooltip");
        
        const simulation = d3.forceSimulation(data.nodes)
            .force("link", d3.forceLink(data.edges).id(d => d.id).distance(100))
            .force("charge", d3.forceManyBody().strength(-300))
            .force("center", d3.forceCenter(width / 2, height / 2));
        
        const link = g.append("g")
            .selectAll("line")
            .data(data.edges)
            .enter().append("line")
            .attr("class", "link");
        
        const node = g.append("g")
            .selectAll("g")
            .data(data.nodes)
            .enter().append("g")
            .attr("class", "node")
            .call(d3.drag()
                .on("start", dragstarted)
                .on("drag", dragged)
                .on("end", dragended));
        
        node.append("circle")
            .attr("r", 20)
            .style("fill", d => getNodeColor(d.type));
        
        node.append("text")
            .attr("dy", ".35em")
            .text(d => d.name.length > 15 ? d.name.substring(0, 15) + "..." : d.name);
        
        node.on("mouseover", function(event, d) {{
            tooltip.transition()
                .duration(200)
                .style("opacity", .9);
            tooltip.html(`
                <strong>${{d.name}}</strong><br/>
                Type: ${{d.type}}<br/>
                ID: ${{d.id}}
            `)
                .style("left", (event.pageX + 10) + "px")
                .style("top", (event.pageY - 28) + "px");
        }})
        .on("mouseout", function(d) {{
            tooltip.transition()
                .duration(500)
                .style("opacity", 0);
        }});
        
        simulation.on("tick", () => {{
            link
                .attr("x1", d => d.source.x)
                .attr("y1", d => d.source.y)
                .attr("x2", d => d.target.x)
                .attr("y2", d => d.target.y);
            
            node
                .attr("transform", d => `translate(${{d.x}},${{d.y}})`);
        }});
        
        function dragstarted(event, d) {{
            if (!event.active) simulation.alphaTarget(0.3).restart();
            d.fx = d.x;
            d.fy = d.y;
        }}
        
        function dragged(event, d) {{
            d.fx = event.x;
            d.fy = event.y;
        }}
        
        function dragended(event, d) {{
            if (!event.active) simulation.alphaTarget(0);
            d.fx = null;
            d.fy = null;
        }}
        
        function getNodeColor(type) {{
            const colors = {{
                'data_source': '#e1f5fe',
                'transformation': '#f3e5f5',
                'output': '#e8f5e8',
                'join': '#fff3e0',
                'filter': '#fce4ec',
                'aggregation': '#f1f8e9',
                'projection': '#e0f2f1',
                'unknown': '#f5f5f5'
            }};
            return colors[type] || '#f5f5f5';
        }}
    </script>
</body>
</html>
        """
        
        if output_file:
            output_path = Path(output_file)
            output_path.write_text(html_content, encoding='utf-8')
        
        return html_content
    
    def _get_node_color(self, node_type: NodeType) -> str:
        """Get color for a node type in DOT format.
        
        Args:
            node_type: Type of the node
            
        Returns:
            Color string for DOT format
        """
        colors = {
            NodeType.DATA_SOURCE: 'lightblue',
            NodeType.TRANSFORMATION: 'lightgreen',
            NodeType.OUTPUT: 'lightcoral',
            NodeType.JOIN: 'lightyellow',
            NodeType.FILTER: 'lightpink',
            NodeType.AGGREGATION: 'lightgray',
            NodeType.PROJECTION: 'lightcyan',
            NodeType.UNKNOWN: 'white'
        }
        return colors.get(node_type, 'white')
    
    def _get_edge_style(self, edge_type: EdgeType) -> str:
        """Get style for an edge type in DOT format.
        
        Args:
            edge_type: Type of the edge
            
        Returns:
            Style string for DOT format
        """
        styles = {
            EdgeType.DATA_FLOW: 'color=black',
            EdgeType.DEPENDENCY: 'color=gray, style=dashed',
            EdgeType.TRANSFORMATION: 'color=blue'
        }
        return styles.get(edge_type, 'color=black')
    
    def _get_mermaid_node_type(self, node_type: NodeType) -> str:
        """Get Mermaid node type for a node type.
        
        Args:
            node_type: Type of the node
            
        Returns:
            Mermaid node type string
        """
        # Mermaid uses simple node syntax, so we just return empty string
        return ''
    
    def _get_mermaid_edge_style(self, edge_type: EdgeType) -> str:
        """Get Mermaid edge style for an edge type.
        
        Args:
            edge_type: Type of the edge
            
        Returns:
            Mermaid edge style string
        """
        styles = {
            EdgeType.DATA_FLOW: '-->',
            EdgeType.DEPENDENCY: '-.->',
            EdgeType.TRANSFORMATION: '==>'
        }
        return styles.get(edge_type, '-->')
    
    def _escape_label(self, label: str) -> str:
        """Escape label for DOT format.
        
        Args:
            label: Label to escape
            
        Returns:
            Escaped label
        """
        return label.replace('"', '\\"').replace('\n', '\\n')
    
    def _escape_mermaid_label(self, label: str) -> str:
        """Escape label for Mermaid format.
        
        Args:
            label: Label to escape
            
        Returns:
            Escaped label
        """
        return label.replace('"', '&quot;').replace('\n', '<br/>')
