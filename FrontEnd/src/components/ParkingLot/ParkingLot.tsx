import type { ParkingSelectionProps } from "../../parkingTypes";
import ParkingSpace from "../ParkingSpace/ParkingSpace";
import "./ParkingLot.css";

// Match the coordinate system in Slots.json.
const LOT_WIDTH = 900;
const LOT_HEIGHT = 700;

function ParkingLot({ slots, selectedId, onSelect }: ParkingSelectionProps) {
  return (
    <div className="parking-lot" role="group" aria-label="Parking lot map">
      {slots.map((slot) => (
        <ParkingSpace
          key={slot.id}
          id={String(slot.id)}
          x={(slot.x / LOT_WIDTH) * 100}
          y={(slot.y / LOT_HEIGHT) * 100}
          width={(slot.width / LOT_WIDTH) * 100}
          height={(slot.height / LOT_HEIGHT) * 100}
          status={slot.status}
          selected={selectedId === slot.id}
          onSelect={() => onSelect(slot.id)}
        />
      ))}
    </div>
  );
}

export default ParkingLot;
