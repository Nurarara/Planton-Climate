import Link from "next/link";

import type { Hazard } from "@/lib/types";

const hazards: Array<{ value: Hazard; label: string }> = [
  { value: "drought", label: "Drought" },
  { value: "flood", label: "Flood" },
  { value: "heatwave", label: "Heatwave" },
];

interface HazardSwitcherProps {
  currentHazard: Hazard;
  basePath: string;
}

export function HazardSwitcher({
  currentHazard,
  basePath,
}: HazardSwitcherProps) {
  return (
    <div className="hazard-switcher">
      {hazards.map((hazard) => (
        <Link
          key={hazard.value}
          href={`${basePath}?hazard=${hazard.value}`}
          className={hazard.value === currentHazard ? "hazard-pill active" : "hazard-pill"}
        >
          {hazard.label}
        </Link>
      ))}
    </div>
  );
}
