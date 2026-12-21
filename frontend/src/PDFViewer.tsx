import { useState } from "react";
import { Document, Page, pdfjs } from "react-pdf";

import "react-pdf/dist/Page/AnnotationLayer.css";
import "react-pdf/dist/Page/TextLayer.css";

pdfjs.GlobalWorkerOptions.workerSrc = new URL(
  "pdfjs-dist/build/pdf.worker.min.mjs",
  import.meta.url
).toString();

interface PDFViewerProps {
  file: File;
  clauses: {
    clause: string;
    risk_level: string;
  }[];
}

function PDFViewer({ file, clauses = [] }: PDFViewerProps) {
  const [numPages, setNumPages] = useState<number>(0);

  const highlightRisk = ({ str }: { str: string }) => {
    const normalizedText = str.trim().toLowerCase();

    if (normalizedText.length < 4) {
      return str;
    }

    const matchedClause = clauses.find((item) => {
      const normalizedClause = item.clause.trim().toLowerCase();

      return (
        normalizedClause.includes(normalizedText) ||
        normalizedText.includes(normalizedClause)
      );
    });

    if (!matchedClause) {
      return str;
    }

    const escapedText = str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");

    return `<mark class="risk-highlight ${matchedClause.risk_level}">${escapedText}</mark>`;
  };

  return (
    <section className="pdf-viewer">
      <h2>PDF Document Viewer</h2>

      <Document
        file={file}
        onLoadSuccess={({ numPages }) => setNumPages(numPages)}
        onLoadError={(error) =>
          console.error("PDF loading failed:", error)
        }
        loading={<p>Loading PDF...</p>}
      >
        {Array.from(new Array(numPages), (_, index) => (
          <div className="pdf-page" key={`page_${index + 1}`}>
            <Page
              pageNumber={index + 1}
              width={650}
              customTextRenderer={highlightRisk}
            />
          </div>
        ))}
      </Document>
    </section>
  );
}

export default PDFViewer;