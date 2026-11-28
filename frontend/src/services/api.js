const API_BASE = '/api';

export async function getParcels() {
  const res = await fetch(`${API_BASE}/parcels`);
  if (!res.ok) throw new Error('Failed to load parcels');
  return res.json();
}

export async function getGraph() {
  const res = await fetch(`${API_BASE}/graph`);
  if (!res.ok) throw new Error('Failed to load road network');
  return res.json();
}

export async function planDelivery({ capacity, depot, parcels, roadNetwork }) {
  const body = { capacity, depot };
  if (parcels) body.parcels = parcels;
  if (roadNetwork) body.road_network = roadNetwork;
  const res = await fetch(`${API_BASE}/plan`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Planning failed');
  }
  return res.json();
}

export async function runBenchmarks() {
  const res = await fetch(`${API_BASE}/benchmark`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Benchmark failed');
  return res.json();
}

export async function healthCheck() {
  const res = await fetch(`${API_BASE}/health`);
  return res.ok;
}
