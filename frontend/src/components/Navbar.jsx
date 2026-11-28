import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Truck, Package, Map, BarChart, Activity } from 'lucide-react';

const links = [
  { to: '/', label: 'Dashboard', icon: Truck },
  { to: '/parcels', label: 'Parcel Management', icon: Package },
  { to: '/packing', label: 'Packing Optimization', icon: BarChart },
  { to: '/route', label: 'Route Planner', icon: Map },
  { to: '/performance', label: 'Performance Analysis', icon: Activity },
];

export default function Navbar() {
  const location = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <nav className="navbar">
      <div className="navbar-inner">
        <Link to="/" className="navbar-brand">
          <Truck size={20} strokeWidth={2} />
          CourierPlanner
        </Link>
        <div className="navbar-links">
          {links.map((link) => {
            const Icon = link.icon;
            const isActive = location.pathname === link.to ||
              (link.to !== '/' && location.pathname.startsWith(link.to));
            return (
              <Link
                key={link.to}
                to={link.to}
                className={`nav-link ${isActive ? 'active' : ''}`}
              >
                <Icon size={16} strokeWidth={2} />
                {link.label}
              </Link>
            );
          })}
        </div>
      </div>
    </nav>
  );
}

