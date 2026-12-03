import { useState } from "react";
import Header from "./components/Header/Header";
import ParkingMap from "./components/ParkingMap/ParkingMap";
import ParkingSummary from "./components/ParkingSummary/ParkingSummary";
import StatusPanel from "./components/StatusPanel/StatusPanel";
import { parkingSlots } from "./data/parkingSlots";
import "./App.css";

function App() {
  const [selectedId, setSelectedId] = useState<number | null>(null);

  return (
    <main className="dashboard">
      <Header />
      <h1 className="page-title">Parking Lot Overview</h1>
      <ParkingSummary slots={parkingSlots} />
      <div className="workspace">
        <StatusPanel
          slots={parkingSlots}
          selectedId={selectedId}
          onSelect={setSelectedId}
        />
        <ParkingMap
          slots={parkingSlots}
          selectedId={selectedId}
          onSelect={setSelectedId}
        />
      </div>
    </main>
  );
}

export default App;
