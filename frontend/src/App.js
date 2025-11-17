import React, { useState } from "react";
import "./App.css";
import UploadForm from "./components/UploadForm";
import OutputViewer from "./components/OutputViewer";
import DownloadButtons from "./components/DownloadButtons";

export default function App() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  return (
    <div className="app-root center-screen">
      <div className="container">
        <UploadForm onResult={setResult} setError={setError} setLoading={setLoading} />

        <div style={{ height: 18 }} />

        <OutputViewer result={result} />

        {result && (
          <div style={{ marginTop: 12 }}>
            <DownloadButtons data={result} />
          </div>
        )}

        {error && <div className="error-banner">{error}</div>}
      </div>
    </div>
  );
}

