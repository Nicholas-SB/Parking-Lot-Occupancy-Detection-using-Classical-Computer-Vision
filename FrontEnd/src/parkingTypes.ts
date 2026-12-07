export type ParkingStatus = "occupied" | "empty" | "unknown";

export type ParkingOutput = Partial<Record<`park_${number}`, {
  status: string;
  edge_density: number;
  diff_ratio: number;
}>>;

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
