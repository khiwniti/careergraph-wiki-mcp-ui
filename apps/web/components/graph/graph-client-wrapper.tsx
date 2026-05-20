/**
 * Graph Client Wrapper - Client-side only graph component
 *
 * This wrapper ensures graphology and sigma are only imported on the client side
 * to avoid WebGL2RenderingContext errors during SSR/SSG
 */
'use client';

import dynamic from 'next/dynamic';

// Dynamically import GraphCanvas with no SSR
const GraphCanvasDynamic = dynamic(() => import('./graph-canvas').then(mod => mod.GraphCanvas), {
  ssr: false,
  loading: () => (
    <div className="flex items-center justify-center h-full">
      <div className="text-muted-foreground">Loading graph visualization...</div>
    </div>
  ),
});

export { GraphCanvasDynamic as GraphCanvas };
