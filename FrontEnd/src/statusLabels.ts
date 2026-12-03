import type { ParkingStatus } from "./parkingTypes";

export const statusLabels: Record<ParkingStatus, string> = {
  occupied: "Occupied",
  empty: "Available",
  unknown: "Unknown",
};
