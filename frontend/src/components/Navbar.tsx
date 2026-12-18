import { Link, useNavigate } from "react-router-dom";

export default function Navbar() {
  const navigate = useNavigate();

  const logout = () => {
    localStorage.removeItem("token");
    navigate("/login");
  };

  return (
    <nav className="bg-slate-900 text-white px-6 py-3 flex items-center justify-between">
      <div className="font-bold text-lg">☁️ CloudSpend AI</div>
      <div className="flex gap-4 items-center">
        <Link to="/" className="hover:text-blue-300">Dashboard</Link>
        <Link to="/history" className="hover:text-blue-300">History</Link>
        <button onClick={logout} className="bg-red-600 px-3 py-1 rounded hover:bg-red-700">
          Logout
        </button>
      </div>
    </nav>
  );
}