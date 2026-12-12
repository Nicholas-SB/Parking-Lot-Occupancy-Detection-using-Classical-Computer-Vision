import { statusLabels } from "../../statusLabels";
import type { ParkingStatus } from "../../parkingTypes";
import "./ParkingSpace.css";

interface ParkingSpaceProps {
  id: string;
  x: number;
  y: number;
  width: number;
  height: number;
  status: ParkingStatus;
  selected: boolean;
  onSelect: () => void;
}

function ParkingSpace({
  id,
  x,
  y,
  width,
  height,
  status,
  selected,
  onSelect,
}: ParkingSpaceProps) {

  return (
    <button
      type="button"
      className={`parking-space ${status}${selected ? " is-selected" : ""}`}
      style={{
        left: `${x}%`,
        top: `${y}%`,
        width: `${width}%`,
        height: `${height}%`,
      }}
      aria-label={`Space ${id}: ${statusLabels[status]}`}
      aria-pressed={selected}
      onClick={onSelect}
    >

      <span>{id.padStart(2, "0")}</span>
      
    </button>
  );
}

export default ParkingSpace;
