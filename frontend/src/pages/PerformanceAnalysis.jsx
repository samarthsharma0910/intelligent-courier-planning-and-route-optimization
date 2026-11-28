import { useState } from 'react';
import { runBenchmarks } from '../services/api';
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer,
} from 'recharts';
import { Play, BarChart as BarChartIcon, LineChart as LineChartIcon } from 'lucide-react';

const COMPLEXITY = [
  { algorithm: 'Merge Sort', time: 'O(n log n)', space: 'O(n)', note: 'Recursive divide and conquer' },
  { algorithm: '0/1 Knapsack (DP)', time: 'O(n × W)', space: 'O(n × W)', note: 'n = parcels, W = capacity' },
  { algorithm: "Dijkstra's", time: 'O((V + E) log V)', space: 'O(V + E)', note: 'Min-heap priority queue' },
  { algorithm: 'Nearest Neighbour', time: 'O(k²)', space: 'O(k²)', note: 'k = delivery locations (matrix given)' },
];

export default function PerformanceAnalysis({ planResult, benchmarkResults, setBenchmarkResults }) {
  const [running, setRunning] = useState(false);

  const runBenchmark = async () => {
    setRunning(true);
    try {
      const results = await runBenchmarks();
      setBenchmarkResults(results);
    } catch (err) {
      alert(err.message || 'Benchmark failed');
    } finally {
      setRunning(false);
    }
  };
  const times = planResult ? planResult.execution_times : null;

  return (
    <div className="page">
      <h1 className="page-title">Performance Analysis</h1>
      <p className="page-subtitle">
        Genuine execution times measured by the Python backend using time.perf_counter().
        No simulated or hardcoded values.
      </p>

      <div className="card">
        <div className="card-title">Run Benchmarks</div>
        <p className="text-small" style={{ marginBottom: '0.75rem' }}>
          Runs the full planning workflow on four dataset sizes (Small, Medium, Large,
          Extra Large), repeats each test, averages the runtime, and saves results to
          performance/runtime_results.csv.
        </p>
        <button
          className="btn btn-primary"
          onClick={runBenchmark}
          disabled={running}
        >
          {running ? <><Play size={16} /> Running benchmarks&hellip;</> : <><Play size={16} /> Run Benchmarks</>}
        </button>
        <p className="text-small mt-1">
          Benchmark results are saved to <code>performance/runtime_results.csv</code> on the backend.
        </p>
      </div>

      {times && (
        <div className="card" id="plan-times">
          <div className="card-title">Last Plan - Algorithm Execution Times</div>
          <div style={{ height: 260 }}>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={[
                { name: 'Merge Sort', value: times.merge_sort * 1000 },
                { name: 'Knapsack DP', value: times.knapsack * 1000 },
                { name: 'Dijkstra', value: times.dijkstra * 1000 },
                { name: 'Nearest Neighbour', value: times.nearest_neighbour * 1000 },
              ]}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" />
                <YAxis label={{ value: 'Time (ms)', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="value" name="Time (ms)" fill="#2563eb" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="text-small mt-1">
            Dijkstra time includes building the full shortest-distance matrix; it is measured
            separately from the Nearest Neighbour step.
          </p>
        </div>
      )}

      {benchmarkResults && benchmarkResults.length > 0 && (
        <div className="card" id="benchmark">
          <div className="card-title">Runtime vs Dataset Size</div>
          <div style={{ height: 300 }}>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={benchmarkResults}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="dataset" />
                <YAxis label={{ value: 'Time (seconds)', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="merge_sort" stroke="#2563eb" strokeWidth={2} dot={false} name="Merge Sort" />
                <Line type="monotone" dataKey="knapsack" stroke="#dc2626" strokeWidth={2} dot={false} name="Knapsack DP" />
                <Line type="monotone" dataKey="dijkstra" stroke="#16a34a" strokeWidth={2} dot={false} name="Dijkstra" />
                <Line type="monotone" dataKey="nearest_neighbour" stroke="#ca8a04" strokeWidth={2} dot={false} name="Nearest Neighbour" />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div style={{ marginTop: '1rem', overflowX: 'auto' }}>
            <table className="table">
              <thead>
                <tr>
                  <th>Dataset</th>
                  <th>Parcels</th>
                  <th>Locations</th>
                  <th>Edges</th>
                  <th>Capacity (kg)</th>
                  <th>Merge Sort (s)</th>
                  <th>Knapsack (s)</th>
                  <th>Dijkstra (s)</th>
                  <th>Nearest Neighbour (s)</th>
                  <th>Total (s)</th>
                </tr>
              </thead>
              <tbody>
                {benchmarkResults.map((r) => (
                  <tr key={r.dataset}>
                    <td>{r.dataset}</td>
                    <td>{r.parcels}</td>
                    <td>{r.locations}</td>
                    <td>{r.edges}</td>
                    <td>{r.capacity}</td>
                    <td>{r.merge_sort.toFixed(6)}</td>
                    <td>{r.knapsack.toFixed(6)}</td>
                    <td>{r.dijkstra.toFixed(6)}</td>
                    <td>{r.nearest_neighbour.toFixed(6)}</td>
                    <td style={{ fontWeight: 600 }}>{r.total.toFixed(6)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {benchmarkResults && benchmarkResults.length > 0 && (
        <div className="card" id="average-times">
          <div className="card-title">Average Execution Time across Datasets</div>
          <table className="table">
            <thead><tr><th>Algorithm</th><th>Average (ms)</th></tr></thead>
            <tbody>
              {[
                ['merge_sort', 'Merge Sort'],
                ['knapsack', 'Knapsack DP'],
                ['dijkstra', 'Dijkstra'],
                ['nearest_neighbour', 'Nearest Neighbour'],
              ].map(([key, label]) => (
                <tr key={key}>
                  <td>{label}</td>
                  <td>{(benchmarkResults.reduce((sum, r) => sum + r[key], 0) * 1000 / benchmarkResults.length).toFixed(3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {!times && (!benchmarkResults || benchmarkResults.length === 0) && (
        <div className="card">
          <div className="card-title">No Performance Data Yet</div>
          <p className="text-small">
            Generate a delivery plan to see per-algorithm timing, or run benchmarks
            to compare runtime across dataset sizes.
          </p>
        </div>
      )}

      <div className="card">
        <div className="card-title">Algorithm Complexity Reference</div>
        <table className="table">
          <thead>
            <tr>
              <th>Algorithm</th>
              <th>Time Complexity</th>
              <th>Space Complexity</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            {COMPLEXITY.map((c) => (
              <tr key={c.algorithm}>
                <td style={{ fontWeight: 600 }}>{c.algorithm}</td>
                <td>{c.time}</td>
                <td>{c.space}</td>
                <td>{c.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="text-small mt-1">
          Nearest Neighbour is a TSP approximation: it runs quickly but does not
          guarantee the optimal route. Benchmark timings are averaged over
          repeated runs; the last-plan chart is a single run.
        </p>
      </div>
    </div>
  );
}


