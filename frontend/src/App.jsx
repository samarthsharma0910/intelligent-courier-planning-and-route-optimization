import { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import ParcelManagement from './pages/ParcelManagement';
import PackingOptimization from './pages/PackingOptimization';
import RoutePlanner from './pages/RoutePlanner';
import PerformanceAnalysis from './pages/PerformanceAnalysis';
import { getParcels, getGraph } from './services/api';

export default function App() {
  const [parcels, setParcels] = useState([]);
  const [graph, setGraph] = useState({});
  const [planResult, setPlanResult] = useState(null);
  const [benchmarkResults, setBenchmarkResults] = useState(null);
  const [loaded, setLoaded] = useState(false);
  const [capacity, setCapacity] = useState('20');

  // An old plan no longer matches once the parcels are edited.
  const updateParcels = (next) => {
    setParcels(next);
    setPlanResult(null);
  };

  useEffect(() => {
    (async () => {
      try {
        const [p, g] = await Promise.all([getParcels(), getGraph()]);
        setParcels(p);
        setGraph(g);
      } catch (err) {
        console.error('Failed to load initial data:', err);
      } finally {
        setLoaded(true);
      }
    })();
  }, []);

  if (!loaded) {
    return (
      <div style={{ padding: 20, textAlign: 'center', fontFamily: 'sans-serif', color: '#374151' }}>
        Loading Courier Planner...
      </div>
    );
  }

  return (
    <BrowserRouter>
      <div className="flex flex-col min-h-screen">
        <Navbar />
        <div className="container">
          <Routes>
            <Route
              path="/"
              element={
                <Dashboard
                  parcels={parcels}
                  graph={graph}
                  capacity={capacity}
                  setCapacity={setCapacity}
                  planResult={planResult}
                  setPlanResult={setPlanResult}
                />
              }
            />
            <Route
              path="/parcels"
              element={
                <ParcelManagement parcels={parcels} setParcels={updateParcels} graph={graph} />
              }
            />
            <Route
              path="/packing"
              element={
                <PackingOptimization
                  parcels={parcels}
                  graph={graph}
                  planResult={planResult}
                  setPlanResult={setPlanResult}
                  capacity={capacity}
                  setCapacity={setCapacity}
                />
              }
            />
            <Route
              path="/route"
              element={
                <RoutePlanner planResult={planResult} graph={graph} />
              }
            />
            <Route
              path="/performance"
              element={
                <PerformanceAnalysis
                  planResult={planResult}
                  benchmarkResults={benchmarkResults}
                  setBenchmarkResults={setBenchmarkResults}
                />
              }
            />
          </Routes>
        </div>
        <footer className="footer">
          Intelligent Courier Planning &amp; Route Optimization System &mdash;
          DAA Capstone Project &bull; All algorithm results computed by the Python/FastAPI backend
        </footer>
      </div>
    </BrowserRouter>
  );
}

