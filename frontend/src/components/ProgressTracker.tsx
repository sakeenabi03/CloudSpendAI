export default function ProgressTracker({ messages }: { messages: string[] }) {
  return (
    <div className="mt-4 space-y-1">
      {messages.map((m, i) => {
        const done = m === "Analysis complete";
        return (
          <div key={i} className={`text-sm ${done ? "text-green-600 font-semibold" : "text-gray-600"}`}>
            {done ? "✓" : "⏳"} {m}
          </div>
        );
      })}
    </div>
  );
}