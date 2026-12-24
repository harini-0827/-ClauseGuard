import { Component, useState } from "react";
import type { ReactNode } from "react";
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
class PDFErrorBoundary extends Component<
  { children: ReactNode },
  { hasError: boolean }
> {
  state = { hasError: false };

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="error-message" role="alert">
          <h3>Unable to display PDF</h3>
          <p>This file is corrupted or is not a valid PDF.</p>
          <p>Please upload a valid PDF document.</p>
        </div>
      );
    }

    return this.props.children;
  }
}

function PDFViewer({ file, clauses = [] }: PDFViewerProps) {
  const [numPages, setNumPages] = useState<number>(0);
  const [pdfError, setPdfError] = useState<string>("");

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
      <PDFErrorBoundary>
    <section className="pdf-viewer">
      <h2>PDF Document Viewer</h2>

      {pdfError ? (
        <div className="error-message" role="alert">
          <h3>Unable to display PDF</h3>
          <p>{pdfError}</p>
          <p>Please upload a valid PDF document.</p>
        </div>
      ) : (
        <Document
          file={file}
          onLoadSuccess={({ numPages }) => {
            setNumPages(numPages);
            setPdfError("");
          }}
          onLoadError={(error) => {
  console.error("PDF loading failed:", error);
  setPdfError("This PDF is empty or invalid. Please upload a valid PDF.");
}}
          loading={<p>Loading PDF...</p>}
          error={
            <p className="error-message">
              Unable to load PDF. Please try another file.
            </p>
          }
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
      )}
    </section>
     </PDFErrorBoundary>
  );
}

export default PDFViewer;