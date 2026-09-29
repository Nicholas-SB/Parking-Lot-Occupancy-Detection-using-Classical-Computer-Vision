import "./ParkingSpace.css";

interface ParkingSpaceProps {
  id: string;
  x: number;
  y: number;
  width: number;
  height: number;
  status: "occupied" | "empty" | "unknown";
}

function ParkingSpace({
  id,
  x,
  y,
  width,
  height,
  status,
}: ParkingSpaceProps) {
  return (
    <div
      className={`parking-space ${status}`}
      style={{
        left: `${x}%`,
        top: `${y}%`,
        width: `${width}%`,
        height: `${height}%`,
      }}
    >
      {id}
    </div>
  );
}

export default ParkingSpace;