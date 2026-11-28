import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Truck, Package, BarChart, Map as MapIcon, Clock } from 'lucide-react';
import { planDelivery, healthCheck } from '../services/api';

export default function Dashboard({ planResult, setPlanResult, parcels, graph, capacity, setCapacity }) {
  const navigate = useNavigate();
  const [backendOk, setBackendOk] = useState(true);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    healthCheck().then(setBackendOk).catch(() => setBackendOk(false));
  }, []);

  const handleGeneratePlan = async (e) => {
    e.preventDefault();
    const cap = parseInt(capacity, 10);
    if (!Number.isInteger(Number(capacity)) || cap < 0) {
      alert('Please enter a valid vehicle capacity');
      return;
    }
    setLoading(true);
    try {
      const result = await planDelivery({ capacity: cap, depot: 'DEPOT', parcels, roadNetwork: graph });
      setPlanResult(result);
      navigate('/route');
    } catch (err) {
      alert(err.message || 'Failed to generate plan');
    } finally {
      setLoading(false);
    }
  };

  const selectedCount = planResult ? planResult.selected_parcels.length : 0;
  const packedWeight = planResult ? planResult.total_packed_weight : 0;
  const remaining = planResult ? planResult.remaining_capacity : 0;
  const routeDistance = planResult ? planResult.total_route_distance : 0;

  return (
    <div className="page">
      <div>
        <h1 className="page-title">Delivery Planning Dashboard</h1>
        <p className="page-subtitle">
          Intelligent courier planning and route optimization system. Sort parcels,
          pack the vehicle optimally, and generate delivery routes.
        </p>
      </div>
      <div className="stats">
        <div className="stat">
          <div className="stat-value">{parcels.length}</div>
          <div className="stat-label">Available Parcels</div>
        </div>
        <div className="stat">
          <div className="stat-value">{capacity || 0} kg</div>
          <div className="stat-label">Vehicle Capacity</div>
        </div>
        <div className="stat">
          <div className="stat-value">{selectedCount}</div>
          <div className="stat-label">Selected for Trip</div>
        </div>
        <div className="stat">
          <div className="stat-value">{packedWeight} kg</div>
          <div className="stat-label">Packed Weight</div>
        </div>
        <div className="stat">
          <div className="stat-value">{remaining} kg</div>
          <div className="stat-label">Remaining Capacity</div>
        </div>
        <div className="stat">
          <div className="stat-value">{routeDistance} km</div>
          <div className="stat-label">Route Distance</div>
        </div>
      </div>

      <div className="flex gap-2">
        <form onSubmit={handleGeneratePlan} className="card" style={{ flex: 1, minWidth: 0 }}>
          <div className="card-title">Generate a New Delivery Plan</div>
          <div className="form-group">
            <label className="form-label">Vehicle capacity (kg)</label>
            <input
              type="number"
              className="form-input"
              value={capacity}
              onChange={(e) => setCapacity(e.target.value)}
              placeholder="e.g. 20"
            />
          </div>
          <p className="text-small mt-1">
            Runs merge sort &rarr; 0/1 knapsack &rarr; Dijkstra &rarr; nearest neighbour.
          </p>
          <button type="submit" className="btn btn-primary w-full" disabled={loading || !backendOk}>
            {loading ? 'Planning...' : 'Generate Delivery Plan'}
          </button>
        </form>

        <div className="card" style={{ minWidth: 260 }}>
          <div className="card-title">Backend Status</div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '1rem' }}>
            <span
              style={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                background: backendOk ? '#22c55e' : '#ef4444',
                display: 'inline-block',
              }}
            />
            <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>
              {backendOk ? 'Backend running' : 'Backend unreachable'}
            </span>
          </div>
          <button
            className="btn btn-small w-full"
            onClick={() => navigate('/parcels')}
            disabled={!backendOk}
          >
            Manage Parcels
          </button>
        </div>
      </div>

      {planResult && (
        <div className="card">
          <div className="card-title">Latest Planning Result</div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', fontSize: '0.9rem' }}>
            <div>
              <div className="text-small">Selected Parcels</div>
              <div style={{ fontWeight: 600 }}>{planResult.selected_parcels.length}</div>
            </div>
            <div>
              <div className="text-small">Packed Weight</div>
              <div style={{ fontWeight: 600 }}>{planResult.total_packed_weight} kg</div>
            </div>
            <div>
              <div className="text-small">Priority Value</div>
              <div style={{ fontWeight: 600 }}>{planResult.total_priority_value}</div>
            </div>
            <div>
              <div className="text-small">Route Distance</div>
              <div style={{ fontWeight: 600 }}>{planResult.total_route_distance} km</div>
            </div>
            <div>
              <div className="text-small">Pending Parcels</div>
              <div style={{ fontWeight: 600 }}>{planResult.pending_parcels.length}</div>
            </div>
          </div>
          <p className="text-small mt-1">
            View the full route and packing details in the Route Planner and Packing Optimization pages.
          </p>
        </div>
      )}

      {!planResult && (
        <div className="card">
          <div className="card-title">No Plan Generated Yet</div>
          <p className="text-small">
            Enter a vehicle capacity above and generate a delivery plan using the parcels listed under Parcel Management (sample data by default).
          </p>
        </div>
      )}
    </div>
  );
}


