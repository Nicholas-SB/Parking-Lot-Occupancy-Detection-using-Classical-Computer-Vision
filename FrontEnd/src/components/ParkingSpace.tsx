import "./ParkingSpace.css";

interface ParkingSpaceProps {
  id: string;
  x: number;
  y: number;
  w: number;
  h: number;
  status: "occupied" | "empty";
}

function ParkingSpace({
  id,
  x,
  y,
  w,
  h,
  status,
}: ParkingSpaceProps) {
  return (
    <div
      className={`parking-space ${status}`}
      style={{
        left: x,
        top: y,
        width: w,
        height: h,
      }}
    >
      {id}
    </div>
  );
}

export default ParkingSpace;