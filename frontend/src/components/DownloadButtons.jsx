import React from 'react';

function download(filename, content, mime = 'application/json') {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export default function DownloadButtons({ data }) {
  const exportJSON = () => {
    download('extracted.json', JSON.stringify(data, null, 2), 'application/json');
  };

  const exportCSV = () => {
    // Simple CSV flatten top-level keys
    if (!data) return;
    const rows = [];
    const header = [];
    const values = [];
    Object.keys(data).forEach((k) => {
      header.push(k);
      const v = data[k];
      values.push(typeof v === 'object' ? JSON.stringify(v) : String(v));
    });
    const csv = header.join(',') + '\n' + values.map((c) => '"' + (c || '').replace(/"/g, '""') + '"').join(',');
    download('extracted.csv', csv, 'text/csv');
  };

  const copyJSON = async () => {
    const text = JSON.stringify(data, null, 2);
    if (navigator.clipboard) {
      await navigator.clipboard.writeText(text);
      alert('JSON copied to clipboard');
    } else {
      download('extracted.json', text, 'application/json');
    }
  };

  return (
    <div className="download-buttons">
      <button className="btn primary" onClick={exportJSON}>Download JSON</button>
      <button className="btn" onClick={exportCSV}>Download CSV</button>
      <button className="btn outline" onClick={copyJSON}>Copy JSON</button>
    </div>
  );
}
