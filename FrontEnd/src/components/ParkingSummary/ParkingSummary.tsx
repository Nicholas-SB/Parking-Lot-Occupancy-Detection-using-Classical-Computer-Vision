import type { ParkingSlot } from "../../parkingTypes";
import "./ParkingSummary.css";

interface ParkingSummaryProps {
  slots: ParkingSlot[];
}

function ParkingSummary({ slots }: ParkingSummaryProps) {
  const metrics = [
    { label: "Total spaces", count: slots.length },
    {
      label: "Available",
      count: slots.filter((slot) => slot.status === "empty").length,
    },
    {
      label: "Occupied",
      count: slots.filter((slot) => slot.status === "occupied").length,
    },
  ];

  return (
    <section className="summary" aria-label="Parking summary">

      {metrics.map(({ label, count }) => (
        <article className="summary-card" key={label}>
          <span>{label}</span>
          <strong>{String(count).padStart(2, "0")}</strong>
        </article>
      ))}
      
    </section>
  );
}

export default ParkingSummary;
