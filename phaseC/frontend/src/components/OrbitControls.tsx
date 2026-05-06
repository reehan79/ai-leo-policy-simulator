"use client";

export type OrbitProjection = "xy" | "xz" | "yz";
export type OrbitViewerKind = "2d" | "pseudo3d";

interface Props {
  viewerKind: OrbitViewerKind;
  onViewerKindChange: (kind: OrbitViewerKind) => void;
  projection: OrbitProjection;
  onProjectionChange: (p: OrbitProjection) => void;
  disabled?: boolean;
}

const PROJECTIONS: { id: OrbitProjection; label: string }[] = [
  { id: "xy", label: "XY" },
  { id: "xz", label: "XZ" },
  { id: "yz", label: "YZ" },
];

function btnClass(active: boolean, disabled?: boolean) {
  return [
    "rounded-md border px-3 py-1.5 text-xs font-medium transition-colors",
    disabled
      ? "cursor-not-allowed border-space-border text-slate-600"
      : active
        ? "border-accent-cyan/60 bg-accent-cyan/15 text-accent-cyan"
        : "border-space-border text-slate-300 hover:border-slate-500 hover:bg-space-800/80",
  ].join(" ");
}

export function OrbitControls({
  viewerKind,
  onViewerKindChange,
  projection,
  onProjectionChange,
  disabled,
}: Props) {
  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-col gap-2">
        <span className="text-[11px] uppercase tracking-wider text-slate-500">
          Viewer mode
        </span>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            disabled={disabled}
            className={btnClass(viewerKind === "2d", disabled)}
            onClick={() => onViewerKindChange("2d")}
          >
            2D projection
          </button>
          <button
            type="button"
            disabled={disabled}
            className={btnClass(viewerKind === "pseudo3d", disabled)}
            onClick={() => onViewerKindChange("pseudo3d")}
          >
            Pseudo-3D
          </button>
        </div>
      </div>

      {viewerKind === "2d" ? (
        <div className="flex flex-col gap-2">
          <span className="text-[11px] uppercase tracking-wider text-slate-500">
            Orthographic plane
          </span>
          <div className="flex flex-wrap gap-2">
            {PROJECTIONS.map(({ id, label }) => (
              <button
                key={id}
                type="button"
                disabled={disabled}
                className={btnClass(projection === id, disabled)}
                onClick={() => onProjectionChange(id)}
              >
                {label}
              </button>
            ))}
          </div>
        </div>
      ) : (
        <p className="text-xs text-slate-400">
          <span className="font-medium text-slate-300">Pseudo-3D</span> uses a fixed oblique
          projection of <span className="font-mono text-slate-300">x_km, y_km, z_km</span>{" "}
          (visualization only, not a WebGL globe).
        </p>
      )}
    </div>
  );
}
