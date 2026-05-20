/**
 * Graph Canvas Component
 * 
 * Renders interactive graph using Sigma.js
 * Handles zoom, pan, node selection, and performance optimization
 */
'use client';

import { useEffect, useRef } from 'react';
import Graph from 'graphology';
import Sigma from 'sigma';
import { GraphData } from '../../lib/api/client';

interface GraphCanvasProps {
  data: GraphData;
  onNodeClick: (node: any) => void;
  onNodeDoubleClick: (node: any) => void;
}

export function GraphCanvas({ data, onNodeClick, onNodeDoubleClick }: GraphCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const sigmaRef = useRef<Sigma | null>(null);
  const graphRef = useRef<Graph | null>(null);

  useEffect(() => {
    if (!containerRef.current || !data) return;

    // Create graphology instance
    const graph = new Graph();
    
    // Add nodes
    data.nodes?.forEach((nodeData: any) => {
      if (!graph.hasNode(nodeData.id)) {
        graph.addNode(nodeData.id, {
          label: nodeData.label,
          size: getNodeSize(nodeData),
          color: getNodeColor(nodeData),
          ...nodeData,
        });
      }
    });

    // Add edges
    data.edges?.forEach((edgeData: any) => {
      if (!graph.hasEdge(edgeData.source, edgeData.target)) {
        graph.addEdge(edgeData.source, edgeData.target, {
          ...edgeData,
        });
      }
    });

    graphRef.current = graph;

    // Initialize Sigma
    const sigma = new Sigma(graph, containerRef.current, {
      renderEdgeLabels: false,
      defaultNodeType: 'circle',
      defaultEdgeType: 'line',
    });

    sigmaRef.current = sigma;

    // Handle node click
    sigma.on('clickNode', ({ node }) => {
      const nodeData = graph.getNodeAttributes(node);
      onNodeClick(nodeData);
    });

    // Handle node double click
    sigma.on('doubleClickNode', ({ node }) => {
      const nodeData = graph.getNodeAttributes(node);
      onNodeDoubleClick(nodeData);
    });

    // Cleanup
    return () => {
      sigmaRef.current?.kill();
      // graphRef.current?.clear(); // Graphology doesn't have destroy, use clear or just let GC handle it
    };
  }, [data]);

  // Update graph on filter changes
  useEffect(() => {
    if (!graphRef.current || !data) return;

    const graph = graphRef.current;
    
    // Hide/show nodes based on filters
    graph.nodes().forEach((node) => {
      const nodeData = graph.getNodeAttributes(node);
      // Simple visibility toggle - can be enhanced with proper filtering
      graph.setNodeAttribute(node, 'hidden', false);
    });
  }, [data]);

  return (
    <div
      ref={containerRef}
      className="w-full h-full bg-background"
      style={{ minHeight: '400px' }}
    />
  );
}

function getNodeSize(node: any): number {
  // Size based on type or importance
  const typeSizes: Record<string, number> = {
    'project': 8,
    'skill': 6,
    'career': 7,
  };
  return typeSizes[node.type] || 5;
}

function getNodeColor(node: any): string {
  // Color based on type
  const typeColors: Record<string, string> = {
    'project': '#3b82f6', // blue
    'skill': '#10b981',   // green
    'career': '#f59e0b',  // amber
    'entity': '#8b5cf6',  // purple
  };
  return typeColors[node.type] || '#6b7280'; // gray
}
