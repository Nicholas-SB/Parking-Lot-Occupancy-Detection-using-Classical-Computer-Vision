import ParkingSpace from "./ParkingSpace";
import slots from "../data/slots.json";
import output from "../data/output.json"; // Remove later once connected to output produced by backend
import "./ParkingLot.css";
// import { useEffect, useState } from "react";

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
        const parkingStatus = output[slot.id as keyof typeof output];

        return (
          <ParkingSpace
            key={slot.id}
            id={slot.id}
            x={slot.x}
            y={slot.y}
            w={slot.w}
            h={slot.h}
            status={parkingStatus.status as "occupied" | "empty"}
          />
        );
      })}
    </div>
  );
}

export default ParkingLot;