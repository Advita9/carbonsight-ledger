// src/components/CarbonTooltip.jsx

const formatEnergy = (value = 0) => {
  const n = Number(value) || 0;
  return n < 0.001
    ? `${(n * 1000).toFixed(3)} Wh`
    : `${n.toFixed(3)} kWh`;
};

const formatCO2 = (value = 0) => {
  const n = Number(value) || 0;
  return n < 0.001
    ? `${(n * 1000).toFixed(3)} g`
    : `${n.toFixed(3)} kg`;
};

export default function CarbonTooltip({ data }) {
  const carbon = data?.carbon;

  if (!carbon) {
    return (
      <div className="bg-[#1A1C1E] text-white p-3 rounded-lg shadow-xl text-xs border border-white/10 w-64">
        <p>
          <strong>Model:</strong> {data.model || "Unknown"}
        </p>
        <p className="text-green-400 mt-1">Served from cache ✓</p>
        <p className="text-white/50">(No new inference energy used)</p>
      </div>
    );
  }

  const isDemo = data.demo || carbon.demo;

  const used = isDemo
    ? carbon.energy_used_kwh ?? carbon.predicted_kwh ?? 0
    : carbon.actual_kwh ?? 0;

  const saved = isDemo
    ? carbon.energy_saved_kwh ?? 0
    : Math.max((carbon.predicted_kwh ?? 0) - used, 0);

  const co2Used = isDemo
    ? carbon.carbon_used_kg ?? carbon.predicted_co2 ?? 0
    : carbon.actual_co2 ?? 0;

  const co2Saved = isDemo
    ? carbon.carbon_saved_kg ?? 0
    : Math.max((carbon.predicted_co2 ?? 0) - co2Used, 0);

  return (
    <div className="bg-[#1A1C1E] text-white p-3 rounded-lg shadow-xl text-xs border border-white/10 w-64">
      <p>
        <strong>Model:</strong> {data.model || "Unknown"}
      </p>

      {isDemo && (
        <p className="text-yellow-400 mb-2">
          Illustrative demo estimates — not measurements
        </p>
      )}

      <p>
        <strong>Energy Used:</strong> {formatEnergy(used)}
      </p>

      <p>
        <strong>Energy Saved:</strong> {formatEnergy(saved)}
      </p>

      <p>
        <strong>CO₂ Used:</strong> {formatCO2(co2Used)}
      </p>

      <p>
        <strong>CO₂ Saved:</strong> {formatCO2(co2Saved)}
      </p>

      {data.cached && (
        <p className="text-green-400 mt-1">Served from cache ✓</p>
      )}
    </div>
  );
}