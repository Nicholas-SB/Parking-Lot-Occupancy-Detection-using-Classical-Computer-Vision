export type ParkingStatus = "occupied" | "empty" | "unknown";

export interface ParkingSlot {
  id: number;
  x: number;
  y: number;
  width: number;
  height: number;
  status: ParkingStatus;
}

export interface ParkingSelectionProps {
  slots: ParkingSlot[];
  selectedId: number | null;
  onSelect: (id: number) => void;
}
