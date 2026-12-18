import { useState, useEffect } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

const API = "http://localhost:8000";

export default function Dashboard() {
  const [rgs, setRgs] = useState<string[]>([]);
  const [selected, setSelected] = useState("");
  const [progress, setProgress] = useState<string[]>([]);
  const [running, setRunning] = useState(false);
  const navigate = useNavigate();
  const token = localStorage.getItem("token");

  useEffect(() => {
    axios.get(`${API}/api/resource-groups`, {
      headers: { Authorization: `Bearer ${token}` }
    }).then(r => {
      setRgs(r.data);
      if (r.data.length) setSelected(r.data[0]);
    });
  }, []);

  const start = async () => {
    setRunning(true);
    setProgress([]);
    const { data } = await axios.post(`${API}/api/analyze`,
      { resource_group: selected },
      { headers: { Authorization: `Bearer ${token}` } }
    );
    const ws = new WebSocket(`ws://localhost:8000/ws/progress/${data.analysis_id}`);
    ws.onmessage = (e) => {
      setProgress(p => [...p, e.data]);
      if (e.data === "Analysis complete") {
        ws.close();
        setTimeout(() => navigate("/history"), 1500);
      }
    };
  };

  return (
    <div className="p-8 max-w-xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">AI Cloud Cost Detective</h1>
      <select value={selected} onChange={e => setSelected(e.target.value)}
        className="border p-2 rounded w-full mb-4">
        {rgs.map(r => <option key={r}>{r}</option>)}
      </select>
      <button onClick={start} disabled={running}
        className="bg-blue-600 text-white px-4 py-2 rounded disabled:opacity-50">
        {running ? "Analyzing..." : "Start Analysis"}
      </button>
      <div className="mt-4 space-y-1">
        {progress.map((p, i) => <div key={i} className="text-sm text-gray-600">✓ {p}</div>)}
      </div>
    </div>
  );
}