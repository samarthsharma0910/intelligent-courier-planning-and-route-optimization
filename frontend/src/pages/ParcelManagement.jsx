import { useState } from 'react';
import { getParcels } from '../services/api';
import { Plus, Trash2, Edit, RefreshCw } from 'lucide-react';

const PRIORITIES = ['High', 'Medium', 'Low'];

export default function ParcelManagement({ parcels, setParcels, graph }) {
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('All');
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState({ id: '', weight: '', priority: 'Medium', deadline: '', location: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const filtered = parcels.filter((p) => {
    const matchSearch = p.id.toLowerCase().includes(search.toLowerCase())
      || p.location.toLowerCase().includes(search.toLowerCase());
    const matchFilter = filter === 'All' || p.priority === filter;
    return matchSearch && matchFilter;
  });

  const loadSample = async () => {
    setLoading(true);
    try {
      const data = await getParcels();
      setParcels(data);
    } catch (err) {
      alert('Failed to load sample dataset');
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (key) => (e) => {
    setForm({ ...form, [key]: e.target.value });
    setError('');
  };

  const handleAdd = (e) => {
    e.preventDefault();
    setError('');
    if (!form.id.trim() || !form.weight || !form.deadline || !form.location) {
      setError('All fields are required');
      return;
    }
    const w = Number(form.weight);
    if (!Number.isInteger(w) || w <= 0) {
      setError('Weight must be a positive whole number');
      return;
    }
    if (parcels.some((p) => p.id === form.id)) {
      setError('Parcel ID already exists');
      return;
    }
    const newParcel = {
      id: form.id,
      weight: w,
      priority: form.priority,
      deadline: form.deadline,
      location: form.location,
    };
    setParcels([...parcels, newParcel]);
    setForm({ id: '', weight: '', priority: 'Medium', deadline: '', location: '' });
  };

  const startEdit = (parcel) => {
    setEditingId(parcel.id);
    setForm({ ...parcel });
  };

  const saveEdit = (e) => {
    e.preventDefault();
    setError('');
    if (!form.deadline || !form.location) {
      setError('All fields are required');
      return;
    }
    const w = Number(form.weight);
    if (!Number.isInteger(w) || w <= 0) {
      setError('Weight must be a positive whole number');
      return;
    }
    setParcels(parcels.map((p) => (p.id === editingId ? { ...p, ...form, weight: w } : p)));
    setEditingId(null);
    setForm({ id: '', weight: '', priority: 'Medium', deadline: '', location: '' });
  };

  const cancelEdit = () => {
    setEditingId(null);
    setForm({ id: '', weight: '', priority: 'Medium', deadline: '', location: '' });
  };

  const handleDelete = (id) => {
    if (!window.confirm(`Delete parcel ${id}?`)) return;
    setParcels(parcels.filter((p) => p.id !== id));
  };

  return (
    <div className="page">
      <div className="flex justify-between items-center mb-2" style={{ flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 className="page-title">Parcel Management</h1>
          <p className="page-subtitle">View, add, edit and remove parcels. Changes apply to the next plan generated.</p>
        </div>
        <div className="flex gap-1">
          <button className="btn btn-primary" onClick={loadSample} disabled={loading}>
            {loading ? 'Loading...' : <><RefreshCw size={16} /> Load Sample Dataset</>}
          </button>
        </div>
      </div>

      <div className="card">
        <div className="flex gap-2" style={{ flexWrap: 'wrap', marginBottom: '1rem' }}>
          <div className="form-group" style={{ minWidth: 220 }}>
            <label className="form-label">Search by ID or location</label>
            <input
              className="form-input"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="P001, A..."
            />
          </div>
          <div className="form-group" style={{ minWidth: 160 }}>
            <label className="form-label">Filter by priority</label>
            <select className="form-select" value={filter} onChange={(e) => setFilter(e.target.value)}>
              <option value="All">All</option>
              {PRIORITIES.map((p) => <option key={p} value={p}>{p}</option>)}
            </select>
          </div>
          {error && <div className="input-error">{error}</div>}
        </div>

        <table className="table">
          <thead>
            <tr>
              <th>Parcel ID</th>
              <th>Weight (kg)</th>
              <th>Priority</th>
              <th>Deadline</th>
              <th>Location</th>
              <th className="text-center">Actions</th>
            </tr>
          </thead>
          <tbody>
            {filtered.length === 0 ? (
              <tr>
                <td colSpan={6} className="text-center" style={{ padding: '1.5rem', color: '#6b7280' }}>
                  No parcels found
                </td>
              </tr>
            ) : (
              filtered.map((p) => (
                <tr key={p.id}>
                  <td style={{ fontWeight: 600 }}>{p.id}</td>
                  <td>{p.weight}</td>
                  <td>
                    <span className={`badge badge-${p.priority.toLowerCase()}`}>{p.priority}</span>
                  </td>
                  <td>{p.deadline}</td>
                  <td>{p.location}</td>
                  <td className="text-center">
                    {editingId === p.id ? (
                      <>
                        <button className="btn btn-small btn-primary" onClick={saveEdit}>Save</button>{' '}
                        <button className="btn btn-small" onClick={cancelEdit}>Cancel</button>
                      </>
                    ) : (
                      <>
                        <button className="btn btn-small" onClick={() => startEdit(p)}>
                          <Edit size={14} strokeWidth={2} />
                        </button>{' '}
                        <button className="btn btn-small btn-danger" onClick={() => handleDelete(p.id)}>
                          <Trash2 size={14} strokeWidth={2} />
                        </button>
                      </>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <div className="card">
        <div className="card-title">
          {editingId ? 'Edit Parcel' : 'Add New Parcel'}
        </div>
        <form onSubmit={editingId ? saveEdit : handleAdd} className="flex gap-2" style={{ flexWrap: 'wrap', alignItems: 'flex-end' }}>
          <div className="form-group" style={{ minWidth: 140 }}>
            <label className="form-label">Parcel ID</label>
            <input
              className="form-input"
              value={form.id}
              onChange={handleInputChange('id')}
              placeholder="P019"
              disabled={editingId}
            />
          </div>
          <div className="form-group" style={{ minWidth: 120 }}>
            <label className="form-label">Weight (kg)</label>
            <input
              className="form-input"
              type="number"
              value={form.weight}
              onChange={handleInputChange('weight')}
              placeholder="kg"
            />
          </div>
          <div className="form-group" style={{ minWidth: 140 }}>
            <label className="form-label">Priority</label>
            <select className="form-select" value={form.priority} onChange={handleInputChange('priority')}>
              {PRIORITIES.map((p) => <option key={p} value={p}>{p}</option>)}
            </select>
          </div>
          <div className="form-group" style={{ minWidth: 160 }}>
            <label className="form-label">Deadline</label>
            <input
              className="form-input"
              type="datetime-local"
              value={form.deadline ? form.deadline.replace(' ', 'T') : ''}
              onChange={(e) => setForm({ ...form, deadline: e.target.value.replace('T', ' ') })}
            />
          </div>
          <div className="form-group" style={{ minWidth: 140 }}>
            <label className="form-label">Location</label>
            <select className="form-select" value={form.location} onChange={handleInputChange('location')}>
              <option value="">Select</option>
              {Object.keys(graph).map((node) => <option key={node} value={node}>{node}</option>)}
            </select>
          </div>
          <button type="submit" className="btn btn-primary">
            {editingId ? 'Save Changes' : <><Plus size={16} /> Add Parcel</>}
          </button>
          {editingId && (
            <button type="button" className="btn" onClick={cancelEdit}>Cancel</button>
          )}
        </form>
      </div>
    </div>
  );
}

