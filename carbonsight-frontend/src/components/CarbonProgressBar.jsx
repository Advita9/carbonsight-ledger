// src/components/CarbonProgressBar.jsx

const formatEnergy = (value = 0) => {
  const n = Number(value) || 0;
  return n < 0.001
    ? `${(n * 1000).toFixed(3)} Wh`
    : `${n.toFixed(3)} kWh`;
};

export default function CarbonProgressBar({
  used = 0,
  saved = 0,
  demo = false,
}) {
  const total = used + saved;
  const percentSaved = total > 0 ? (saved / total) * 100 : 0;

  return (
    <div className="w-full space-y-2">
      <div className="flex justify-between text-xs text-white/60">
        <span>Energy Used</span>
        <span>Energy Saved</span>
      </div>

      <div className="w-full h-3 bg-white/10 rounded-full overflow-hidden">
        <div
          className="h-full bg-green-500 transition-all"
          style={{ width: `${percentSaved}%` }}
        ></div>
      </div>

      <div className="flex justify-between text-xs">
        <span className="text-red-400">{formatEnergy(used)}</span>
        <span className="text-green-400">{formatEnergy(saved)}</span>
      </div>

      {demo && (
        <p className="text-[10px] text-yellow-400">
          Illustrative demo estimates — not measured values
        </p>
      )}
    </div>
  );
}