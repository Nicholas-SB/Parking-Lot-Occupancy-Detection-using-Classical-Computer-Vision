import type { ParkingSlot, ParkingStatus } from "../parkingTypes";
import slotPositions from "./Slots.json";
import detectionResults from "./Output.json";

function getSlotStatus(slotId: number): ParkingStatus {
  const resultKey = `park_${slotId}` as keyof typeof detectionResults;
  const result = detectionResults[resultKey];

  if (result?.status === "occupied") {
    return "occupied";
  }

  if (result?.status === "empty") {
    return "empty";
  }

  return "unknown";
}

// Combine each space's position with its detected status for the UI.
export const parkingSlots: ParkingSlot[] = slotPositions.map((slot) => {
  return {
    id: slot.id,
    x: slot.x,
    y: slot.y,
    width: slot.width,
    height: slot.height,
    status: getSlotStatus(slot.id),
  };
});
