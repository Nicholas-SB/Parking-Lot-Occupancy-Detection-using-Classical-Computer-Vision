import "./ImageUpload.css";

function ImageUpload() {
  return (
    <div className="upload-placeholder">
      <div className="upload-heading">
        <span className="upload-icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
            <path d="M12 16V4m-4 4 4-4 4 4M4 15v5h16v-5" />
          </svg>
        </span>
        <h3>Submit Image</h3>
      </div>
      <button type="button">Submit your own image</button>
    </div>
  );
}

export default ImageUpload;
