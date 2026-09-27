import ParkingLot from "./components/ParkingLot";
import "./App.css";

function App() {
  return (
    <main>
      <h1>Parking Detection System</h1>

      <div className="legend">
        <span>
          <span className="legend-box empty"></span>
          Available
        </span>

        <span>
          <span className="legend-box occupied"></span>
          Occupied
        </span>
      </div>

      <ParkingLot />
    </main>
  );
}

export default App;