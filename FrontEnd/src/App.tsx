import { useEffect, useState } from "react";
import Header from "./components/Header/Header";
import ParkingMap from "./components/ParkingMap/ParkingMap";
import ParkingSummary from "./components/ParkingSummary/ParkingSummary";
import StatusPanel from "./components/StatusPanel/StatusPanel";
import { getParkingSlots } from "./data/parkingSlots";
import type { ParkingOutput } from "./parkingTypes";
import "./App.css";

function App() {
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [submission, setSubmission] = useState<{ output: ParkingOutput; imageUrl: string }>();
  const parkingSlots = getParkingSlots(submission?.output);
  const imageUrl = submission?.imageUrl;

  useEffect(() => {
    if (imageUrl) return () => URL.revokeObjectURL(imageUrl);
  }, [imageUrl]);

  function showSubmission(output: ParkingOutput, image: File) {
    setSubmission({ output, imageUrl: URL.createObjectURL(image) });
  }

  return (
    <>
      <Header />
      <main className="dashboard">
        <h1 className="page-title">Parking Lot Overview</h1>
        <ParkingSummary slots={parkingSlots} />
        <div className="workspace">
          <StatusPanel
            slots={parkingSlots}
            selectedId={selectedId}
            onSelect={setSelectedId}
            onAnalyzed={showSubmission}
          />
          <ParkingMap
            slots={parkingSlots}
            selectedId={selectedId}
            onSelect={setSelectedId}
          />
        </div>
        {imageUrl && (
          <section className="map-panel submitted-image-panel" aria-labelledby="submitted-image-title">
            <h2 id="submitted-image-title">Submitted Image</h2>
            <img src={imageUrl} alt="Uploaded parking lot" />
          </section>
        )}
      </main>
    </>
  );
}

export default App;
