import { useLocation, useNavigate } from "react-router-dom";

export default function Report() {
  const { state } = useLocation();
  const navigate = useNavigate();
  const report = state?.report;

  if (!report) {
    return (
      <div className="p-8">
        No report data. <button onClick={() => navigate("/history")} className="text-blue-600 underline">Go to History</button>
      </div>
    );
  }

  const result = typeof report.analysis_result === "string"
    ? JSON.parse(report.analysis_result)
    : report.analysis_result;

  const severityColor: Record<string, string> = {
    high: "bg-red-100 text-red-700",
    medium: "bg-yellow-100 text-yellow-700",
    low: "bg-green-100 text-green-700"
  };

  return (
    <div className="p-8 max-w-4xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold">Cost Report — {report.resource_group}</h1>
      <div className="bg-slate-100 p-4 rounded">
        <div className="font-semibold">Summary</div>
        <p>{result.summary}</p>
        <div className="mt-2 text-green-700 font-bold">
          Estimated Savings: {result.estimated_savings}
        </div>
      </div>

      <div className="space-y-3">
        {result.issues?.map((issue: any, i: number) => (
          <div key={i} className="border rounded p-4">
            <div className="flex items-center gap-2">
              <span className="font-semibold">{issue.resource_name}</span>
              <span className={`text-xs px-2 py-0.5 rounded ${severityColor[issue.severity] || ""}`}>
                {issue.severity}
              </span>
              <span className="text-xs text-gray-500">{issue.issue_type}</span>
            </div>
            <p className="text-sm mt-2">{issue.explanation}</p>
            <pre className="bg-slate-900 text-green-300 text-xs p-2 rounded mt-2 overflow-x-auto">
              {issue.fix_command}
            </pre>
          </div>
        ))}
      </div>
    </div>
  );
}