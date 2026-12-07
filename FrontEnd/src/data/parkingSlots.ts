import type { ParkingOutput, ParkingSlot, ParkingStatus } from "../parkingTypes";
import slotPositions from "./Slots.json";
import initialOutput from "./Output.json";

function getSlotStatus(slotId: number, output: ParkingOutput): ParkingStatus {
  const status = output[`park_${slotId}`]?.status;

  if (status === "occupied" || status === "empty") {
    return status;
  }

  return "unknown";
}

// Combine each space's position with its detected status for the UI.
export function getParkingSlots(output: ParkingOutput = initialOutput): ParkingSlot[] {
  return slotPositions.map((slot) => ({
    id: slot.id,
    x: slot.x,
    y: slot.y,
    width: slot.width,
    height: slot.height,
    status: getSlotStatus(slot.id, output),
  }));
}
