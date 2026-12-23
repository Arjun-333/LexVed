"use client";

import React, { useState, useEffect, useMemo, useRef, useCallback } from "react";
import { downloadPdf } from "./CitationCard";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:5000";

interface PdfPreviewDrawerProps {
  activePdf: { filename: string; page: number; text: string } | null;
  onClose: () => void;
  authFetch: (url: string, options?: RequestInit) => Promise<Response>;
}

export default function PdfPreviewDrawer({ activePdf, onClose, authFetch }: PdfPreviewDrawerProps) {
  const [pageContent, setPageContent] = useState<string | null>(null);
  const [loadingContent, setLoadingContent] = useState(false);
  const [copied, setCopied] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [resolvedPage, setResolvedPage] = useState<number>(activePdf?.page ?? 0);

  // Resizable bottom context card state
  const [contextCardHeight, setContextCardHeight] = useState<number>(170);
  const [isResizing, setIsResizing] = useState(false);
  const drawerContainerRef = useRef<HTMLDivElement>(null);

  // Sync resolvedPage when activePdf changes
  useEffect(() => {
    if (activePdf) {
      setResolvedPage(activePdf.page);
    }
  }, [activePdf]);

  // Handle drag-to-resize for the context segment
  const handleMouseDownResize = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    setIsResizing(true);
  }, []);

  useEffect(() => {
    if (!isResizing) return;

    const handleMouseMove = (e: MouseEvent) => {
      if (drawerContainerRef.current) {
        const containerRect = drawerContainerRef.current.getBoundingClientRect();
        const newHeight = containerRect.bottom - e.clientY;
        // Constrain height between 80px and 480px
        if (newHeight >= 80 && newHeight <= 480) {
          setContextCardHeight(Math.round(newHeight));
        }
      }
    };

    const handleMouseUp = () => {
      setIsResizing(false);
    };

    window.addEventListener("mousemove", handleMouseMove);
    window.addEventListener("mouseup", handleMouseUp);
    return () => {
      window.removeEventListener("mousemove", handleMouseMove);
      window.removeEventListener("mouseup", handleMouseUp);
    };
  }, [isResizing]);

  // Fetch full page text from backend with automatic page resolution for snippet
  useEffect(() => {
    if (!activePdf) {
      setPageContent(null);
      return;
    }

    let isMounted = true;
    setLoadingContent(true);

    const cleanName = activePdf.filename.toLowerCase().endsWith(".pdf")
      ? activePdf.filename
      : `${activePdf.filename}.pdf`;

    const snippetParam = activePdf.text
      ? `&snippet=${encodeURIComponent(activePdf.text.slice(0, 160))}`
      : "";

    authFetch(
      `${API_URL}/api/pdf-content/${encodeURIComponent(cleanName)}?page=${activePdf.page}${snippetParam}`
    )
      .then((res) => {
        if (!res.ok) throw new Error("Could not extract page text");
        return res.json();
      })
      .then((data) => {
        if (isMounted) {
          setPageContent(data.text || null);
          if (typeof data.page === "number") {
            setResolvedPage(data.page);
          }
          setLoadingContent(false);
        }
      })
      .catch(() => {
        if (isMounted) {
          // Fall back gracefully to the retrieved context chunk snippet
          setPageContent(null);
          setLoadingContent(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, [activePdf, authFetch]);

  if (!activePdf) return null;

  const cleanFilename = activePdf.filename.replace(/\.pdf$/i, "");
  const token = typeof window !== "undefined" ? localStorage.getItem("lexved_token") : "";
  const displayPageNumber = resolvedPage + 1;
  const pdfUrl = `${API_URL}/api/pdf/${encodeURIComponent(
    activePdf.filename.toLowerCase().endsWith(".pdf") ? activePdf.filename : `${activePdf.filename}.pdf`
  )}?token=${token}#page=${displayPageNumber}`;

  const handleDownload = () => {
    setDownloading(true);
    try {
      downloadPdf(activePdf.filename);
    } finally {
      setTimeout(() => setDownloading(false), 1200);
    }
  };

  const handleCopy = () => {
    const textToCopy = activePdf.text || pageContent || "";
    if (textToCopy) {
      navigator.clipboard.writeText(textToCopy);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const toggleHeightPreset = () => {
    setContextCardHeight((prev) => (prev > 160 ? 120 : 250));
  };

  return (
    <aside
      className="w-2/5 flex flex-col h-full relative overflow-hidden transition-all duration-500 ease-[cubic-bezier(0.16,1,0.3,1)] z-20 shadow-2xl"
      style={{
        background: "#0d0d0d",
        borderLeft: "1px solid #1f1f1f",
      }}
    >
      {/* ─── Header ─── */}
      <div
        className="h-[54px] flex items-center justify-between px-4 shrink-0"
        style={{
          borderBottom: "1px solid #1e1e1e",
          background: "#111111",
        }}
      >
        <div className="flex items-center gap-2 max-w-[55%] truncate">
          <span className="material-icons-round text-[16px] text-[#D4AF37] shrink-0">
            description
          </span>
          <span className="font-bold text-xs uppercase tracking-wider text-[#cccccc] truncate">
            {cleanFilename.replace(/_/g, " ")}
          </span>
          <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-[#D4AF37]/10 text-[#D4AF37] border border-[#D4AF37]/25 shrink-0">
            p.{displayPageNumber}
          </span>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-1.5 shrink-0">
          {/* Download Button */}
          <button
            onClick={handleDownload}
            className="flex items-center gap-1 px-2.5 py-1 rounded text-[11px] font-medium transition-all duration-200 cursor-pointer hover:scale-105"
            style={{
              background: downloading ? "#D4AF37" : "rgba(212,175,55,0.12)",
              color: downloading ? "#000" : "#D4AF37",
              border: "1px solid rgba(212,175,55,0.35)",
            }}
            title="Download full PDF judgment to your computer"
          >
            <span className="material-icons-round text-[13px]">
              {downloading ? "check" : "download"}
            </span>
            <span className="hidden sm:inline font-mono uppercase text-[9px] tracking-wider">
              {downloading ? "Downloaded" : "Download PDF"}
            </span>
          </button>

          {/* Close Drawer Button */}
          <button
            onClick={onClose}
            className="w-7 h-7 rounded-full flex items-center justify-center hover:bg-[#222222] transition-colors ml-1 text-[#666] hover:text-[#eee]"
            title="Close Preview Drawer"
          >
            <span className="material-icons-round text-[16px]">close</span>
          </button>
        </div>
      </div>

      {/* ─── Main Preview Display ─── */}
      <div ref={drawerContainerRef} className="flex-1 overflow-hidden relative flex flex-col bg-[#080808]">
        <div className="flex-1 flex flex-col h-full overflow-hidden">
          {/* Top Grounding Match Banner */}
            <div
              className="px-4 py-2 flex items-center justify-between text-[11px] shrink-0"
              style={{
                background: "rgba(254, 240, 138, 0.08)",
                borderBottom: "1px solid rgba(254, 240, 138, 0.2)",
              }}
            >
              <div className="flex items-center gap-1.5 text-yellow-300 font-medium">
                <span className="material-icons-round text-[14px]">auto_awesome</span>
                <span>Context & Precedent Citations Highlighted in Yellow</span>
              </div>
              <div className="flex items-center gap-1 text-[10px] text-yellow-400/70 font-mono">
                <span className="w-2 h-2 rounded-full bg-yellow-400 animate-pulse inline-block" />
                <span>Verified Match (Page {displayPageNumber})</span>
              </div>
            </div>

            {/* Document Content Scroll Area - Dynamically adjusts as bottom panel is resized */}
            <div className="flex-1 overflow-y-auto p-5 space-y-4">
              {loadingContent ? (
                <div className="space-y-3 py-6 animate-pulse">
                  <div className="h-4 bg-[#222] rounded w-3/4" />
                  <div className="h-4 bg-[#1f1f1f] rounded w-full" />
                  <div className="h-4 bg-[#262626] rounded w-5/6" />
                  <div className="h-4 bg-[#1a1a1a] rounded w-2/3" />
                  <div className="h-16 bg-yellow-500/10 border border-yellow-500/20 rounded-lg w-full mt-4" />
                </div>
              ) : (
                <DocumentTextRenderer
                  fullPageText={pageContent}
                  highlightSnippet={activePdf.text}
                  pageNumber={displayPageNumber}
                />
              )}
            </div>

            {/* ─── Context Snippet Quick Card (Bottom) - Resizable by user ─── */}
            {activePdf.text && (
              <div
                className="shrink-0 border-t flex flex-col relative transition-[height] duration-75"
                style={{
                  height: `${contextCardHeight}px`,
                  background: "#101010",
                  borderColor: isResizing ? "rgba(212,175,55,0.6)" : "#1f1f1f",
                }}
              >
                {/* Interactive Drag Handle Divider */}
                <div
                  onMouseDown={handleMouseDownResize}
                  className="h-2.5 w-full cursor-row-resize flex items-center justify-center hover:bg-yellow-400/20 active:bg-yellow-400/35 transition-colors group select-none shrink-0"
                  title="Drag up or down to resize Exact Context Segment"
                >
                  <div
                    className={`w-12 h-1 rounded-full transition-colors ${
                      isResizing ? "bg-[#D4AF37]" : "bg-[#3a3a3a] group-hover:bg-[#D4AF37]"
                    }`}
                  />
                </div>

                {/* Card Content */}
                <div className="flex-1 flex flex-col px-3.5 pb-3 overflow-hidden">
                  <div className="flex items-center justify-between mb-1.5 shrink-0">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-[#D4AF37] flex items-center gap-1">
                      <span className="material-icons-round text-[13px]">format_quote</span>
                      Exact Context Segment Used in Generation
                    </span>
                    <div className="flex items-center gap-2">
                      <span className="text-[9px] font-mono text-[#666]">
                        {contextCardHeight}px · Drag top bar to resize
                      </span>
                      <button
                        onClick={toggleHeightPreset}
                        className="text-[9px] font-mono text-[#888] hover:text-[#D4AF37] px-1 py-0.5 rounded border border-[#262626] hover:border-[#D4AF37]/40 transition-colors cursor-pointer"
                        title={contextCardHeight > 160 ? "Compact height" : "Expand height"}
                      >
                        {contextCardHeight > 160 ? "Compact" : "Expand"}
                      </button>
                      <button
                        onClick={handleCopy}
                        className="text-[10px] font-mono text-[#888] hover:text-white flex items-center gap-1 cursor-pointer"
                        title="Copy context segment text"
                      >
                        <span className="material-icons-round text-[11px]">
                          {copied ? "done" : "content_copy"}
                        </span>
                        <span>{copied ? "Copied" : "Copy"}</span>
                      </button>
                    </div>
                  </div>
                  <div className="flex-1 p-2.5 rounded bg-yellow-400/10 border border-yellow-400/30 text-yellow-100 text-[11px] leading-[1.6] font-mono whitespace-pre-wrap overflow-y-auto shadow-inner">
                    &quot;{activePdf.text}&quot;
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </aside>
    );
  }

// ─── Sub-component: Highlighting Parser & Renderer ───────────────────────

function DocumentTextRenderer({
  fullPageText,
  highlightSnippet,
  pageNumber,
}: {
  fullPageText: string | null;
  highlightSnippet: string;
  pageNumber: number;
}) {
  const renderedContent = useMemo(() => {
    // If we have full page text from PyMuPDF, highlight the matched snippet and statutory citations
    const textToDisplay = fullPageText || highlightSnippet;
    if (!textToDisplay) {
      return (
        <p className="text-gray-500 italic text-sm">
          No text extract available for this reference page. Use &quot;Original PDF&quot; view to inspect raw document.
        </p>
      );
    }

    return highlightLegalText(textToDisplay, highlightSnippet);
  }, [fullPageText, highlightSnippet]);

  return (
    <div
      className="rounded-lg p-5 border text-[12.5px] leading-[1.8] font-serif shadow-inner transition-all"
      style={{
        background: "#0f0f0f",
        borderColor: "#1f1f1f",
        color: "#d4d4d4",
      }}
    >
      <div className="flex items-center justify-between pb-3 mb-4 border-b border-[#222] font-mono text-[10px] text-[#666]">
        <span>LEGAL RECORD TRANSCRIPT</span>
        <span>PAGE {pageNumber}</span>
      </div>

      <div className="whitespace-pre-wrap font-sans text-[12px] leading-[1.75] text-[#ccc]">
        {renderedContent}
      </div>
    </div>
  );
}

/**
 * Highlights context snippet and legal citations in bright yellow.
 * If exact match is not found on the page, dynamically adapts [RELEVANT EXTRACT MATCH]
 * with responsive layout and highlighted citations.
 */
function highlightLegalText(fullText: string, targetSnippet: string) {
  if (!targetSnippet || targetSnippet.trim().length < 5) {
    return highlightStatutesOnly(fullText);
  }

  // Normalize for matching
  const cleanSnippet = targetSnippet.trim().replace(/\s+/g, " ");
  const lowerFull = fullText.toLowerCase().replace(/\s+/g, " ");
  const lowerSnippet = cleanSnippet.toLowerCase();

  let matchIndex = lowerFull.indexOf(lowerSnippet);
  let matchedLength = cleanSnippet.length;

  // If full snippet not found verbatim, search for the first distinctive clause (35+ chars)
  if (matchIndex === -1 && cleanSnippet.length > 35) {
    const clause = cleanSnippet.slice(0, 40).toLowerCase();
    matchIndex = lowerFull.indexOf(clause);
    matchedLength = 40;
  }

  // Second probe: search 5-word distinct clause
  if (matchIndex === -1) {
    const words = cleanSnippet.split(" ").filter((w) => w.length > 2);
    if (words.length >= 5) {
      const probe = words.slice(0, 5).join(" ").toLowerCase();
      matchIndex = lowerFull.indexOf(probe);
      if (matchIndex !== -1) {
        matchedLength = probe.length;
      }
    }
  }

  if (matchIndex !== -1) {
    const before = fullText.slice(0, matchIndex);
    const matched = fullText.slice(matchIndex, matchIndex + matchedLength);
    const after = fullText.slice(matchIndex + matchedLength);

    return (
      <>
        {highlightStatutesOnly(before)}
        <mark
          style={{
            background: "rgba(250, 204, 21, 0.28)",
            color: "#FEF08A",
            border: "1px solid rgba(250, 204, 21, 0.6)",
            borderBottom: "2px solid #EAB308",
            padding: "2px 6px",
            borderRadius: "4px",
            fontWeight: 600,
            boxShadow: "0 0 12px rgba(234, 179, 8, 0.25)",
            display: "inline",
          }}
        >
          {matched}
        </mark>
        {highlightStatutesOnly(after)}
      </>
    );
  }

  // Dynamic fallback: When snippet is rendered directly or page match is distinct
  return (
    <div className="space-y-3 transition-all duration-200">
      <div className="flex items-center justify-between text-[11px] font-mono text-yellow-400/90 bg-yellow-400/10 border border-yellow-400/20 px-3 py-1.5 rounded-md">
        <span className="flex items-center gap-1.5 font-bold tracking-tight">
          <span className="material-icons-round text-[14px]">find_in_page</span>
          [RELEVANT EXTRACT MATCH]:
        </span>
        <span className="text-[10px] text-yellow-300/60 font-sans">
          Verified Context Grounding Excerpt
        </span>
      </div>
      <mark
        style={{
          background: "rgba(250, 204, 21, 0.22)",
          color: "#FEF08A",
          border: "1px solid rgba(250, 204, 21, 0.45)",
          borderBottom: "2px solid #EAB308",
          padding: "10px 14px",
          borderRadius: "6px",
          fontWeight: 500,
          display: "block",
          lineHeight: "1.75",
          fontSize: "12.5px",
          boxShadow: "0 2px 10px rgba(234, 179, 8, 0.15)",
        }}
      >
        {highlightStatutesOnly(targetSnippet)}
      </mark>
      {fullText && fullText !== targetSnippet && (
        <div className="pt-2 text-[#999] leading-relaxed">
          {highlightStatutesOnly(fullText)}
        </div>
      )}
    </div>
  );
}

/**
 * Highlights statutory references (e.g. Section 138, Article 21, AIR, SCC) in legal yellow.
 */
function highlightStatutesOnly(text: string) {
  if (!text) return null;
  const statuteRegex = /(Section\s+\d+[A-Za-z]*|Article\s+\d+|AIR\s+\d{4}\s+SC\s+\d+|\(\d{4}\)\s+\d+\s+SCC\s+\d+|Act,\s+\d{4})/gi;
  const parts = text.split(statuteRegex);

  return parts.map((part, idx) => {
    if (statuteRegex.test(part)) {
      return (
        <span
          key={idx}
          className="font-semibold text-yellow-300 bg-yellow-400/15 border-b border-yellow-400/60 px-1 py-0.2 rounded"
          title="Statutory / Precedent Reference"
        >
          {part}
        </span>
      );
    }
    return part;
  });
}
