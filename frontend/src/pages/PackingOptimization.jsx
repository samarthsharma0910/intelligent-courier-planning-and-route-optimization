import { useState } from 'react';
import { planDelivery } from '../services/api';
import { ArrowRight, Clock } from 'lucide-react';

const PRIORITY_LABEL = { High: 3, Medium: 2, Low: 1 };

export default function PackingOptimization({ parcels, graph, planResult, setPlanResult, capacity, setCapacity }) {
  const [running, setRunning] = useState(false);

  const runKnapsack = async (e) => {
    e.preventDefault();
    const cap = parseInt(capacity, 10);
    if (!Number.isInteger(Number(capacity)) || cap < 0) {
      alert('Enter a valid vehicle capacity');
      return;
    }
    setRunning(true);
    try {
      const result = await planDelivery({ capacity: cap, depot: 'DEPOT', parcels, roadNetwork: graph });
      setPlanResult(result);
    } catch (err) {
      alert(err.message || 'Packing calculation failed');
    } finally {
      setRunning(false);
    }
  };

  if (!planResult) {
    return (
      <div className="page">
        <h1 className="page-title">Packing Optimization</h1>
        <p className="page-subtitle">
          Select the best combination of parcels within vehicle capacity using 0/1 Knapsack DP.
        </p>
        <div className="empty-state">
          <p>Generate a plan from the Dashboard to see the packing results here.</p>
        </div>
      </div>
    );
  }

  const selectedIds = new Set(planResult.selected_parcels.map((p) => p.id));
  const sorted = planResult.sorted_parcels;
  // Use the capacity the plan was run with, not whatever is typed in the box.
  const usedCapacity = planResult.capacity;

  return (
    <div className="page">
      <h1 className="page-title">Packing Optimization (0/1 Knapsack)</h1>
      <p className="page-subtitle">
        Parcels are first prioritised by merge sort, then the knapsack DP picks the
        highest-value combination that fits the vehicle capacity.
      </p>

      <div className="card">
        <div className="card-title">Knapsack Input</div>
        <form onSubmit={runKnapsack} className="flex gap-2" style={{ flexWrap: 'wrap', alignItems: 'flex-end' }}>
          <div className="form-group" style={{ minWidth: 160 }}>
            <label className="form-label">Vehicle capacity (kg)</label>
            <input
              className="form-input"
              type="number"
              value={capacity}
              onChange={(e) => setCapacity(e.target.value)}
            />
          </div>
          <button type="submit" className="btn btn-primary" disabled={running}>
            {running ? <><Clock size={16} /> Running&hellip;</> : <><ArrowRight size={16} /> Run Packing</>}
          </button>
          <p className="text-small mt-1" style={{ gridColumn: '1 / -1' }}>
            Priority values: High = 3, Medium = 2, Low = 1. The DP table below shows
            the actual values computed by the Python backend.
          </p>
        </form>
      </div>

      <div className="flex gap-2" style={{ marginTop: '1.5rem' }}>
        <div className="card" style={{ flex: 1, minWidth: 0 }}>
          <div className="card-title">Packing Summary</div>
          <div className="stats" style={{ marginBottom: '1rem' }}>
            <div className="stat">
              <div className="stat-value">{planResult.total_packed_weight} kg</div>
              <div className="stat-label">Packed Weight</div>
            </div>
            <div className="stat">
              <div className="stat-value">{planResult.remaining_capacity} kg</div>
              <div className="stat-label">Remaining Capacity</div>
            </div>
            <div className="stat">
              <div className="stat-value">{planResult.total_priority_value}</div>
              <div className="stat-label">Total Priority Value</div>
            </div>
            <div className="stat">
              <div className="stat-value">{planResult.selected_parcels.length}</div>
              <div className="stat-label">Parcels Selected</div>
            </div>
            <div className="stat">
              <div className="stat-value">{planResult.pending_parcels.length}</div>
              <div className="stat-label">Pending (next trip)</div>
            </div>
          </div>
          <div style={{ fontSize: '0.85rem', color: '#6b7280' }}>
            <p><strong>Constraint check:</strong> packed weight {planResult.total_packed_weight}
              kg &le; capacity {usedCapacity} kg.</p>
            <p><strong>Total parcels:</strong> {sorted.length}</p>
            <p><strong>Execution time:</strong> {(planResult.execution_times.knapsack * 1000).toFixed(3)} ms</p>
          </div>
        </div>
      </div>

      <div className="card" id="sorted-list">
        <div className="card-title">Parcel List after Merge Sort</div>
        <p className="text-small mb-1">
          Order: priority, then earlier deadline, then parcel ID. Highlighted rows were
          picked by the knapsack. Merge Sort took {(planResult.execution_times.merge_sort * 1000).toFixed(3)} ms.
        </p>
        <div style={{ overflowX: 'auto' }}>
          <table className="table">
            <thead>
              <tr>
                <th>Rank</th><th>ID</th><th>Priority</th><th>Deadline</th>
                <th>Weight</th><th>Location</th><th>Packed?</th>
              </tr>
            </thead>
            <tbody>
              {sorted.map((p, i) => (
                <tr key={p.id} className={selectedIds.has(p.id) ? 'row-selected' : ''}>
                  <td>{i + 1}</td>
                  <td>{p.id}</td>
                  <td><span className={`badge badge-${p.priority.toLowerCase()}`}>{p.priority}</span></td>
                  <td>{p.deadline}</td>
                  <td>{p.weight}</td>
                  <td>{p.location}</td>
                  <td>{selectedIds.has(p.id) ? 'Yes' : 'No'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card" id="selected-list">
        <div className="card-title">Selected Parcels (packed)</div>
        <div style={{ overflowX: 'auto' }}>
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Weight</th>
                <th>Priority</th>
                <th>Value</th>
                <th>Deadline</th>
                <th>Location</th>
              </tr>
            </thead>
            <tbody>
              {planResult.selected_parcels.length === 0 ? (
                <tr><td colSpan={6} className="text-center">No parcels selected</td></tr>
              ) : (
                planResult.selected_parcels.map((p) => (
                  <tr key={p.id}>
                    <td>{p.id}</td>
                    <td>{p.weight}</td>
                    <td><span className={`badge badge-${p.priority.toLowerCase()}`}>{p.priority}</span></td>
                    <td>{PRIORITY_LABEL[p.priority]}</td>
                    <td>{p.deadline}</td>
                    <td>{p.location}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <div className="card-title">Pending Parcels (not selected)</div>
        <div style={{ overflowX: 'auto' }}>
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Weight</th>
                <th>Priority</th>
                <th>Deadline</th>
                <th>Location</th>
              </tr>
            </thead>
            <tbody>
              {planResult.pending_parcels.length === 0 ? (
                <tr><td colSpan={5} className="text-center">All parcels packed</td></tr>
              ) : (
                planResult.pending_parcels.map((p) => (
                  <tr key={p.id}>
                    <td>{p.id}</td>
                    <td>{p.weight}</td>
                    <td><span className={`badge badge-${p.priority.toLowerCase()}`}>{p.priority}</span></td>
                    <td>{p.deadline}</td>
                    <td>{p.location}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card" id="dp-table">
        <div className="card-title">DP Table (knapsack results)</div>
        <p className="text-small" style={{ marginBottom: '0.75rem' }}>
          dp[i][w] = max priority value using the first i sorted parcels with capacity w.
          Rows = 0&hellip;{sorted.length} parcels, columns = capacity 0&hellip;{usedCapacity}.
          Highlighted rows are parcels chosen during backtracking.
        </p>
        <div style={{ overflowX: 'auto', border: '1px solid #e5e7eb', borderRadius: '6px' }}>
          <table className="table" style={{ fontSize: '0.75rem', minWidth: '600px' }}>
            <thead>
              <tr>
                <th>i / w</th>
                {Array.from({ length: usedCapacity + 1 }, (_, w) => <th key={w}>{w}</th>)}
              </tr>
            </thead>
            <tbody>
              {planResult.dp_table.map((row, i) => (
                <tr key={i} className={i > 0 && selectedIds.has(sorted[i - 1].id) ? 'row-selected' : ''}>
                  <th style={{ background: '#f3f4f6', fontWeight: 600 }}>
                    {i === 0 ? '-' : sorted[i - 1].id}
                  </th>
                  {row.map((val, w) => (
                    <td key={w} style={{ textAlign: 'center', fontWeight: 500 }}>{val}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="text-small mt-1">
          Time complexity: O(n &times; W), Space: O(n &times; W). Backend execution:{' '}
          {(planResult.execution_times.knapsack * 1000).toFixed(3)} ms.
        </p>
      </div>
    </div>
  );
}

