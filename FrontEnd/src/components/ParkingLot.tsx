import ParkingSpace from "./ParkingSpace";
import slots from "../data/slots.json";
import output from "../data/output.json"; // Remove later once connected to output produced by backend
import "./ParkingLot.css";
// import { useEffect, useState } from "react";

// Parking Lot dimensions ratio
const LOT_WIDTH = 900;
const LOT_HEIGHT = 700;

// interface ParkingStatus {
//   status: "occupied" | "empty";
//   edge_density: number;
//   diff_ratio: number;
// }

// interface ParkingOutput {
//   [key: string]: ParkingStatus;
// }

function ParkingLot() {
  // const [output, setOutput] = useState<ParkingOutput>({});

  // useEffect(() => {
  //   const fetchParkingStatus = async () => {
  //     const response = await fetch(
  //       "http://localhost:8000/parking-status"
  //     );

  //     const data = await response.json();

  //     setOutput(data);
  //   };

  //   fetchParkingStatus();
  // }, []);
  
  return (
    <div className="parking-lot">
      {slots.map((slot) => {
        const parkingStatus = output[`park_${slot.id}` as keyof typeof output];
        const status =
          parkingStatus?.status === "occupied" || parkingStatus?.status === "empty"
            ? parkingStatus.status
            : "unknown";

        return (
          <ParkingSpace
            key={slot.id}
            id={String(slot.id)}
            x={(slot.x / LOT_WIDTH) * 100}
            y={(slot.y / LOT_HEIGHT) * 100}
            width={(slot.width / LOT_WIDTH) * 100}
            height={(slot.height / LOT_HEIGHT) * 100}
            status={status}
          />
        );
      })}

      


    </div>
  );
}

export default ParkingLot;