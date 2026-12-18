import { useEffect, useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

const API = "http://localhost:8000";

export default function History() {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  const token = localStorage.getItem("token");

  useEffect(() => {
    axios.get(`${API}/api/history`, {
      headers: { Authorization: `Bearer ${token}` }
    }).then(r => setItems(r.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="p-8">Loading...</div>;

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Analysis History</h1>
      {items.length === 0 && <div className="text-gray-500">No analyses yet.</div>}
      <div className="space-y-3">
        {items.map(item => (
          <div key={item.id}
            onClick={() => navigate("/report", { state: { report: item } })}
            className="border rounded p-4 cursor-pointer hover:bg-slate-50">
            <div className="flex justify-between">
              <div className="font-semibold">{item.resource_group}</div>
              <div className="text-sm text-gray-500">
                {new Date(item.created_at).toLocaleString()}
              </div>
            </div>
            <div className="text-sm text-gray-600 mt-1">
              {item.resources_scanned} resources · {item.issues_found} issues · saves {item.estimated_savings}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}