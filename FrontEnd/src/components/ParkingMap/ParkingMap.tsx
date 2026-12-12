import { statusLabels } from "../../statusLabels";
import type { ParkingSelectionProps, ParkingStatus } from "../../parkingTypes";
import ParkingLot from "../ParkingLot/ParkingLot";
import "./ParkingMap.css";

const legendStatuses: ParkingStatus[] = ["empty", "occupied", "unknown"];

function ParkingMap({ slots, selectedId, onSelect }: ParkingSelectionProps) {
  return (

    <section className="map-panel" aria-labelledby="map-title">

      <h2 id="map-title">Parking lot</h2>

      <div className="legend" aria-label="Map legend">
        {legendStatuses.map((status) => (
          <span key={status}>
            <i className={`legend-swatch ${status}`} aria-hidden="true" />
            {statusLabels[status]}
          </span>
        ))}
      </div>

      <ParkingLot slots={slots} selectedId={selectedId} onSelect={onSelect} />
    </section>
    
  );
}

export default ParkingMap;
