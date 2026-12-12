import { useRef, useState } from "react";
import type { ChangeEvent } from "react";
import type { ParkingOutput } from "../../parkingTypes";
import "./ImageUpload.css";

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");

interface ImageUploadProps {
  onAnalyzed: (output: ParkingOutput, image: File) => void;
}

function ImageUpload({ onAnalyzed }: ImageUploadProps) {
  const fileInput = useRef<HTMLInputElement>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState("");

  async function analyzeImage(event: ChangeEvent<HTMLInputElement>) {
    const file = event.currentTarget.files?.[0];
    event.currentTarget.value = "";
    if (!file) return;

    setError("");
    setIsAnalyzing(true);
    const formData = new FormData();
    formData.append("file", file);

    try {

      const response = await fetch(`${apiBaseUrl}/analyze`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const body = await response.json().catch(() => null);
        setError(typeof body?.detail === "string" ? body.detail : "Image analysis failed. Try again.");
        return;
      }


      const output: ParkingOutput = await response.json();
      onAnalyzed(output, file);

    } catch {
      setError("Could not get a result from the analysis server. Try again.");
    } finally {
      setIsAnalyzing(false);
    }


  }

  return (
    <div className="image-upload">

      <div className="upload-heading">
        <span className="upload-icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
            <path d="M12 16V4m-4 4 4-4 4 4M4 15v5h16v-5" />
          </svg>
        </span>
        <h3>Submit Image</h3>
      </div>

      <input ref={fileInput} type="file" accept="image/*" hidden onChange={analyzeImage} />

      <button type="button" disabled={isAnalyzing} onClick={() => fileInput.current?.click()}>
        {isAnalyzing ? "Analyzing image…" : "Submit your own image"}
      </button>

      <div className="upload-feedback" role="status">
        {isAnalyzing ? "Analyzing parking spaces…" : error}
      </div>
      
    </div>
  );
}

export default ImageUpload;
