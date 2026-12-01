// src/components/CarbonMeter.jsx

export default function CarbonMeter({ carbon, model, cached }) {
  if (!carbon) {
    return (
      <div className="flex items-center gap-2">
        <div className="w-3 h-3 rounded-full bg-green-400 animate-pulse"></div>
        <span className="text-xs text-green-400">Cached response</span>
      </div>
    );
  }

  const isDemo = carbon.demo;

  const used = isDemo
    ? carbon.energy_used_kwh ?? carbon.predicted_kwh ?? 0
    : carbon.actual_kwh ?? 0;

  const saved = isDemo
    ? carbon.energy_saved_kwh ?? 0
    : Math.max((carbon.predicted_kwh ?? 0) - used, 0);

  const total = used + saved;
  const ratio = total > 0 ? used / total : 0;

  const bubbleColor =
    cached || model?.includes("micro")
      ? "bg-green-500"
      : model?.includes("lite") || model?.includes("20b")
      ? "bg-yellow-400"
      : "bg-red-500";

  return (
    <div className="flex flex-col items-end text-right">
      <div className="flex items-center gap-2">
        <div className={`w-3 h-3 rounded-full ${bubbleColor} animate-pulse`}></div>

        <span className="text-xs text-white/70">
          Used: {used < 0.001 ? `${(used * 1000).toFixed(3)} Wh` : `${used.toFixed(3)} kWh`} | Saved: {saved < 0.001 ? `${(saved * 1000).toFixed(3)} Wh` : `${saved.toFixed(3)} kWh`}
        </span>
      </div>

      <div className="w-40 h-2 bg-white/10 rounded-full mt-1 overflow-hidden">
        <div
          className="h-full bg-green-500 transition-all"
          style={{ width: `${Math.min(ratio * 100, 100)}%` }}
        ></div>
      </div>

      {isDemo && (
        <span className="text-[10px] text-yellow-400 mt-1">
          Illustrative estimates
        </span>
      )}
    </div>
  );
}