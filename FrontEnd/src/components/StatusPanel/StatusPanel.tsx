import { useState } from "react";
import { statusLabels } from "../../statusLabels";
import type { ParkingOutput, ParkingSelectionProps, ParkingStatus } from "../../parkingTypes";
import ImageUpload from "../ImageUpload/ImageUpload";
import "./StatusPanel.css";

type StatusFilter = "all" | ParkingStatus;
type StatusPanelProps = ParkingSelectionProps & {
  onAnalyzed: (output: ParkingOutput, image: File) => void;
};

const filters: { value: StatusFilter; label: string }[] = [
  { value: "all", label: "All spaces" },
  { value: "empty", label: "Available" },
  { value: "occupied", label: "Occupied" },
  { value: "unknown", label: "Unknown" },
];

function StatusPanel({ slots, selectedId, onSelect, onAnalyzed }: StatusPanelProps) {
  const [filter, setFilter] = useState<StatusFilter>("all");
  const visibleSlots = slots.filter(
    (slot) => filter === "all" || slot.status === filter,
  );

  return (
    <aside className="status-panel" aria-labelledby="status-title">

      <div className="status-panel-heading">
        <h2 id="status-title">Lot status</h2>
        <span className="count-badge">{slots.length} spaces</span>
      </div>

      <label className="filter-label" htmlFor="status-filter">Show spaces</label>


      <div className="select-wrapper">
        <select
          id="status-filter"
          value={filter}
          onChange={(event) => setFilter(event.target.value as StatusFilter)}
        >
          {filters.map(({ value, label }) => (
            <option key={value} value={value}>{label}</option>
          ))}
        </select>
        <span aria-hidden="true">⌄</span>
      </div>


      <div className="list-heading" aria-hidden="true">
        <span>SPACE</span>
        <span>STATUS</span>
      </div>


      <ul className="space-list" aria-label="Parking space statuses">
        {visibleSlots.map((slot) => (
          <li key={slot.id}>

            <button
              type="button"
              className={`space-row${selectedId === slot.id ? " is-selected" : ""}`}
              aria-pressed={selectedId === slot.id}
              onClick={() => onSelect(slot.id)}
            >
              <span className="space-name">
                <span className="mini-parking" aria-hidden="true">P</span>
                Space {String(slot.id).padStart(2, "0")}
              </span>
              <span className={`status-pill ${slot.status}`}>
                <span className="status-dot" aria-hidden="true" />
                {statusLabels[slot.status]}
              </span>
            </button>

          </li>
        ))}

      </ul>


      <ImageUpload onAnalyzed={onAnalyzed} />
      
    </aside>
  );
}

export default StatusPanel;
