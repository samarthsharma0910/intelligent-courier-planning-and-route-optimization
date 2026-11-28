// SVG drawing of the road network returned by the backend.

const WIDTH = 880;
const HEIGHT = 470;

// Hand-placed positions for the sample network so that roads do not overlap.
// These only affect the drawing; roads and distances come from the backend.
const SAMPLE_POSITIONS = {
  DEPOT: { x: 60, y: 240 },
  A: { x: 200, y: 80 },
  B: { x: 270, y: 240 },
  C: { x: 200, y: 410 },
  D: { x: 420, y: 100 },
  E: { x: 440, y: 330 },
  F: { x: 590, y: 170 },
  G: { x: 660, y: 350 },
  H: { x: 780, y: 190 },
  I: { x: 830, y: 390 },
};

// Any other network is laid out evenly on a circle.
function layout(nodes) {
  if (nodes.every((n) => SAMPLE_POSITIONS[n])) return SAMPLE_POSITIONS;
  const positions = {};
  nodes.forEach((n, i) => {
    const angle = (2 * Math.PI * i) / nodes.length;
    positions[n] = {
      x: WIDTH / 2 + 350 * Math.cos(angle),
      y: HEIGHT / 2 + 195 * Math.sin(angle),
    };
  });
  return positions;
}

const edgeKey = (u, v) => [u, v].sort().join('|');

export default function GraphView({ graph, route, expandedPath, depot }) {
  const nodes = Object.keys(graph);
  const positions = layout(nodes);

  // Roads are two-way, so keep each pair only once.
  const edges = {};
  nodes.forEach((u) => {
    graph[u].forEach(([v, distance]) => {
      edges[edgeKey(u, v)] = { from: u, to: v, distance };
    });
  });
  const used = new Set((expandedPath || []).map((s) => edgeKey(s.from, s.to)));

  // route is [depot, stop 1, stop 2, ..., depot]
  const stopNumber = {};
  (route || []).forEach((node, i) => {
    if (node !== depot && stopNumber[node] === undefined) stopNumber[node] = i;
  });

  const legend = [
    ['Depot', <circle cx="9" cy="7" r="6" fill="#fbbf24" stroke="#b45309" strokeWidth="2" />],
    ['Delivery stop (number = visit order)', <circle cx="9" cy="7" r="5" fill="#ffffff" stroke="#2563eb" strokeWidth="3" />],
    ['Road (km)', <line x1="1" y1="7" x2="17" y2="7" stroke="#cbd5e1" strokeWidth="2" />],
    ['Used by route', <line x1="1" y1="7" x2="17" y2="7" stroke="#2563eb" strokeWidth="4" />],
  ];

  return (
    <div>
      <div className="graph-container">
        <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} width="100%" style={{ display: 'block' }}>
          {Object.entries(edges).map(([key, e]) => (
            <line
              key={key}
              x1={positions[e.from].x}
              y1={positions[e.from].y}
              x2={positions[e.to].x}
              y2={positions[e.to].y}
              className={used.has(key) ? 'route-edge' : 'road-edge'}
            />
          ))}
          {Object.entries(edges).map(([key, e]) => (
            <text
              key={key}
              x={(positions[e.from].x + positions[e.to].x) / 2}
              y={(positions[e.from].y + positions[e.to].y) / 2 + 4}
              className={used.has(key) ? 'road-edge-label route' : 'road-edge-label'}
              textAnchor="middle"
            >
              {e.distance}
            </text>
          ))}
          {nodes.map((n) => {
            const { x, y } = positions[n];
            const isDepot = n === depot;
            const stop = stopNumber[n];
            return (
              <g key={n} transform={`translate(${x},${y})`}>
                <circle
                  r={isDepot ? 26 : 17}
                  fill={isDepot ? '#fbbf24' : '#ffffff'}
                  stroke={isDepot ? '#b45309' : stop ? '#2563eb' : '#9ca3af'}
                  strokeWidth={3}
                />
                <text y={4} textAnchor="middle" className="node-label">{n}</text>
                {stop && (
                  <g transform="translate(15,-15)">
                    <circle r={10} fill="#2563eb" />
                    <text y={4} textAnchor="middle" fill="#ffffff" fontSize={11} fontWeight={800}>
                      {stop}
                    </text>
                  </g>
                )}
              </g>
            );
          })}
        </svg>
      </div>
      <div style={{ marginTop: '0.75rem', display: 'flex', gap: '1.5rem', flexWrap: 'wrap', fontSize: '0.85rem' }}>
        {legend.map(([label, shape]) => (
          <div key={label} style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <svg width="18" height="14">{shape}</svg>
            {label}
          </div>
        ))}
      </div>
    </div>
  );
}
