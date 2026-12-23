"use client";

import { motion } from "framer-motion";
import { useEffect, useRef, useState, useMemo } from "react";
import CitationCard, { downloadPdf } from "./CitationCard";

export interface Message {
  id: string;
  text: string;
  isUser: boolean;
  metadata?: {
    retrieval_time?: number;
    generation_time?: number;
    category?: string;
    subcategory?: string;
  };
  sources?: { file: string; page: number; path: string; text?: string }[];
  agentThoughts?: string;
}

function extractCitations(text: string): string[] {
  const regex = /\[Source:\s*([^\]]+)\]/g;
  const matches: string[] = [];
  let m;
  while ((m = regex.exec(text)) !== null) {
    matches.push(m[1].trim());
  }
  return [...new Set(matches)];
}

interface ChatHistoryProps {
  messages: Message[];
  onCitationClick?: (file: string, page: number, text: string) => void;
}

/** Copy button with ✓ confirmation flash */
function CopyButton({ text }: { text: string }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // fallback for older browsers
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <button
      onClick={handleCopy}
      title={copied ? "Copied!" : "Copy answer"}
      className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[0.68rem] font-bold uppercase tracking-wider transition-all duration-200 cursor-pointer"
      style={{
        background: copied ? "rgba(212,175,55,0.18)" : "rgba(255,255,255,0.06)",
        border: `1px solid ${copied ? "rgba(212,175,55,0.6)" : "rgba(255,255,255,0.1)"}`,
        color: copied ? "#D4AF37" : "#888",
      }}
    >
      <span className="material-icons-round text-[14px]">
        {copied ? "check" : "content_copy"}
      </span>
      <span>{copied ? "COPIED" : "COPY"}</span>
    </button>
  );
}

/**
 * Renders legal responses with golden accent bar subheadings,
 * styled statutory blockquotes, crisp inline typography without asterisks,
 * and interactive inline citation badges with p.X and double-click download.
 */
function FormattedLegalMessage({
  text,
  sources,
  onCitationClick,
}: {
  text: string;
  sources?: { file: string; page: number; path: string; text?: string }[];
  onCitationClick?: (file: string, page: number, text: string) => void;
}) {
  const renderedElements = useMemo(() => {
    const lines = text.split("\n");
    const elements: React.ReactNode[] = [];

    const renderInlineContent = (rawText: string) => {
      // Regex for inline citations: [Source: filename.pdf, Page: X] or [Source: filename.pdf]
      const citationRegex = /\[Source:\s*([^,\]]+?)(?:,\s*Page:\s*(\d+))?\]/gi;
      const citationParts: { type: "text" | "citation"; content?: string; filename?: string; pageNum?: number }[] = [];
      let lastIdx = 0;
      let match;

      while ((match = citationRegex.exec(rawText)) !== null) {
        if (match.index > lastIdx) {
          citationParts.push({ type: "text", content: rawText.substring(lastIdx, match.index) });
        }
        const filename = match[1].trim();
        const pageNum = match[2] ? parseInt(match[2], 10) : 1;
        citationParts.push({ type: "citation", filename, pageNum });
        lastIdx = match.index + match[0].length;
      }
      if (lastIdx < rawText.length) {
        citationParts.push({ type: "text", content: rawText.substring(lastIdx) });
      }

      return citationParts.map((cp, cpIdx) => {
        if (cp.type === "citation" && cp.filename) {
          const rawFile = cp.filename;
          const cleanFile = rawFile.replace(/\.pdf$/i, "").replace(/_/g, " ");
          const matchSource = sources?.find((s) =>
            s.file.toLowerCase().includes(rawFile.toLowerCase()) ||
            rawFile.toLowerCase().includes(s.file.toLowerCase())
          );
          const snippetText = matchSource?.text || "";
          const targetPage = typeof matchSource?.page === "number" ? matchSource.page : Math.max(0, (cp.pageNum || 1) - 1);

          return (
            <span
              key={`cit-${cpIdx}`}
              onClick={() => onCitationClick && onCitationClick(rawFile, targetPage, snippetText)}
              onDoubleClick={() => downloadPdf(rawFile)}
              className="inline-flex items-center gap-1.5 px-2 py-0.5 mx-1 my-0.5 rounded bg-yellow-400/10 hover:bg-yellow-400/20 border border-yellow-400/35 text-yellow-300 text-[11px] font-mono cursor-pointer transition-all duration-200 hover:scale-[1.02] shadow-xs select-none align-baseline"
              title="Single-click: Preview Citation • Double-click: Download PDF"
            >
              <span className="w-1.5 h-3 bg-[#D4AF37] rounded-full inline-block shrink-0 shadow-[0_0_6px_rgba(212,175,55,0.6)]" />
              <span className="font-bold truncate max-w-[240px]">{cleanFile}</span>
              <span className="text-[10px] opacity-75 font-semibold">p.{cp.pageNum}</span>
            </span>
          );
        }

        // Parse bold **text** in normal text spans
        const contentStr = cp.content || "";
        const boldParts = contentStr.split(/(\*\*.*?\*\*)/g);

        return (
          <span key={`text-${cpIdx}`}>
            {boldParts.map((bp, bpIdx) => {
              if (bp.startsWith("**") && bp.endsWith("**") && bp.length > 4) {
                const boldContent = bp.slice(2, -2).trim();
                return (
                  <strong key={`b-${bpIdx}`} className="font-bold text-white tracking-tight">
                    {boldContent}
                  </strong>
                );
              }
              return bp;
            })}
          </span>
        );
      });
    };

    for (let i = 0; i < lines.length; i++) {
      const rawLine = lines[i];
      const trimmed = rawLine.trim();

      if (!trimmed) {
        elements.push(<div key={`spacer-${i}`} className="h-2" />);
        continue;
      }

      // 1. Detect Subheadings (e.g. ### Title, ## Title, **Title:**, **Title**, or Title: on standalone short line)
      const isMarkdownHeading = /^#{1,4}\s+(.+)$/.test(trimmed);
      const isAsteriskHeading = /^\*\*([^*]+)\*\*:?$/.test(trimmed);
      const isPlainHeading = /^[A-Z][A-Za-z0-9\s,–—\-()]{3,50}:$/.test(trimmed) && trimmed.length < 55;

      if (isMarkdownHeading || isAsteriskHeading || isPlainHeading) {
        let headingText = trimmed;
        if (isMarkdownHeading) {
          headingText = trimmed.replace(/^#{1,4}\s+/, "");
        } else if (isAsteriskHeading) {
          headingText = trimmed.replace(/^\*\*|\*\*:?$/g, "").replace(/\*\*$/, "");
        } else {
          headingText = trimmed.replace(/:$/, "");
        }

        elements.push(
          <div key={`heading-${i}`} className="flex items-center gap-2.5 mt-5 mb-2.5 first:mt-1 group/heading">
            <span className="w-1.5 h-4.5 bg-[#D4AF37] rounded-full inline-block shrink-0 shadow-[0_0_10px_rgba(212,175,55,0.5)]" />
            <h3 className="text-[0.98rem] font-bold text-white tracking-tight">
              {headingText}
            </h3>
          </div>
        );
        continue;
      }

      // 2. Detect Blockquotes (e.g. > "quote" or lines wrapped in "quotes")
      const isBlockquote = trimmed.startsWith(">") || /^["“][^"”]{20,}["”]$/.test(trimmed);
      if (isBlockquote) {
        const cleanQuote = trimmed.replace(/^>\s*/, "");
        elements.push(
          <blockquote
            key={`quote-${i}`}
            className="border-l-2 border-[#D4AF37] pl-4 py-2 my-3 bg-white/[0.02] rounded-r-md text-[0.89rem] italic text-zinc-300 leading-relaxed font-serif shadow-xs"
          >
            {cleanQuote}
          </blockquote>
        );
        continue;
      }

      // 3. Detect Numbered Landmark Case or Item (e.g. 1. State of Bihar v. Unknown...)
      const numberedMatch = trimmed.match(/^(\d+)\.\s+(.+)$/);
      if (numberedMatch) {
        elements.push(
          <div key={`num-${i}`} className="flex items-start gap-2.5 mt-3 mb-1.5 text-[0.9rem] text-zinc-200 leading-[1.75]">
            <span className="font-bold text-[#D4AF37] font-mono shrink-0 select-none mt-0.5">
              {numberedMatch[1]}.
            </span>
            <div className="flex-1 min-w-0">
              {renderInlineContent(numberedMatch[2])}
            </div>
          </div>
        );
        continue;
      }

      // 4. Detect Bullet Point Item (e.g. - In this case... or * ...)
      const bulletMatch = trimmed.match(/^[-*•]\s+(.+)$/);
      if (bulletMatch) {
        elements.push(
          <div key={`bullet-${i}`} className="flex items-start gap-2.5 ml-4 my-1 text-[0.89rem] text-zinc-300 leading-[1.75]">
            <span className="text-[#D4AF37] text-[10px] mt-1.5 shrink-0">•</span>
            <div className="flex-1 min-w-0">
              {renderInlineContent(bulletMatch[1])}
            </div>
          </div>
        );
        continue;
      }

      // 5. Regular Paragraph
      elements.push(
        <p
          key={`p-${i}`}
          className="text-[0.9rem] leading-[1.8] text-zinc-200 my-1.5 break-words [overflow-wrap:anywhere]"
        >
          {renderInlineContent(trimmed)}
        </p>
      );
    }

    return elements;
  }, [text, sources, onCitationClick]);

  return <div className="space-y-1 pr-14">{renderedElements}</div>;
}

export default function ChatHistory({ messages, onCitationClick }: ChatHistoryProps) {
  const scrollRef = useRef<HTMLDivElement>(null);
  const isAtBottomRef = useRef(true);
  const [showScrollBottom, setShowScrollBottom] = useState(false);

  // Detect whether the user has scrolled upwards
  const handleScroll = () => {
    if (!scrollRef.current) return;
    const { scrollTop, scrollHeight, clientHeight } = scrollRef.current;
    const distanceFromBottom = scrollHeight - scrollTop - clientHeight;
    // Consider at bottom if within 80px of bottom
    const atBottom = distanceFromBottom <= 80;
    isAtBottomRef.current = atBottom;
    setShowScrollBottom(!atBottom);
  };

  const scrollToBottom = (smooth = true) => {
    if (scrollRef.current) {
      scrollRef.current.scrollTo({
        top: scrollRef.current.scrollHeight,
        behavior: smooth ? "smooth" : "auto",
      });
      isAtBottomRef.current = true;
      setShowScrollBottom(false);
    }
  };

  // Only auto-scroll during streaming IF the user was already at the bottom
  // If the user scrolled up to read earlier words, do NOT hijack their scroll position
  useEffect(() => {
    if (isAtBottomRef.current && scrollRef.current) {
      scrollRef.current.scrollTo({
        top: scrollRef.current.scrollHeight,
        behavior: "smooth",
      });
    }
  }, [messages]);

  // When a new user message is submitted, always reset to bottom
  const lastMessage = messages[messages.length - 1];
  useEffect(() => {
    if (lastMessage?.isUser) {
      isAtBottomRef.current = true;
      scrollToBottom(true);
    }
  }, [messages.length, lastMessage?.isUser]);

  return (
    <div
      ref={scrollRef}
      onScroll={handleScroll}
      className="flex-1 overflow-y-auto relative"
      style={{ maskImage: "linear-gradient(to bottom, transparent, black 1.5%, black 97%, transparent)" }}
    >
      <div className="max-w-[700px] mx-auto py-10 space-y-8">
        {messages.map((msg) => {
          const citations = !msg.isUser ? extractCitations(msg.text) : [];

          return (
            <motion.div
              key={msg.id}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
            >
              {msg.isUser ? (
                /* ── User bubble ──────────────────────────────────── */
                <div className="flex justify-end">
                  <div
                    className="max-w-[75%] px-5 py-3.5 rounded-2xl rounded-br-md text-[0.9rem] leading-[1.6] transition-all duration-300 break-words [overflow-wrap:anywhere]"
                    style={{
                      background: "var(--user-bubble)",
                      border: "1px solid var(--user-bubble-border)",
                      color: "var(--text)",
                      boxShadow: "var(--shadow-prestige)",
                    }}
                  >
                    {msg.text}
                  </div>
                </div>
              ) : (
                /* ── Assistant answer ────────────────────────────── */
                <div className="flex gap-4 group">
                  {/* Avatar */}
                  <div className="w-10 h-10 rounded-xl bg-[var(--accent-bg)] flex items-center justify-center text-[var(--accent)] shrink-0 shadow-sm mt-1">
                    <span className="material-icons-round text-[18px]">psychology</span>
                  </div>

                  <div className="flex-1 min-w-0 space-y-3">
                    {/* Agent thoughts */}
                    {msg.agentThoughts && msg.agentThoughts.length > 0 && (
                      <div className="flex items-start gap-2 text-[0.8rem] text-[var(--text-muted)] p-4 bg-[var(--accent-bg)] border border-[var(--accent-dim)] rounded-xl font-mono leading-relaxed whitespace-pre-wrap max-h-[350px] overflow-y-auto scrollbar-thin scrollbar-thumb-[var(--accent-dim)]">
                        <span className="material-icons-round text-[16px] text-[var(--accent)] mt-0.5 shrink-0">psychology</span>
                        <div className="flex-1">
                          <span className="block text-[0.6rem] font-bold uppercase tracking-widest opacity-40 mb-2 border-b border-[var(--accent-dim)] pb-1">Agentic Reasoning Chain</span>
                          {msg.agentThoughts}
                        </div>
                      </div>
                    )}

                    {/* ── Dark charcoal answer container ────────────────────── */}
                    <div
                      className="relative rounded-2xl p-5 overflow-hidden break-words [overflow-wrap:anywhere]"
                      style={{
                        background: "#161618",
                        border: "1px solid rgba(255, 255, 255, 0.08)",
                        backdropFilter: "blur(12px)",
                        boxShadow: "0 4px 24px rgba(0, 0, 0, 0.45)",
                      }}
                    >
                      {/* Copy button — top-right corner */}
                      <div className="absolute top-3.5 right-3.5 z-10 opacity-0 group-hover:opacity-100 transition-opacity duration-200">
                        <CopyButton text={msg.text} />
                      </div>

                      {/* Formatted Legal Message with Golden Accent Subheadings */}
                      <FormattedLegalMessage
                        text={msg.text}
                        sources={msg.sources}
                        onCitationClick={onCitationClick}
                      />
                    </div>

                    {/* Metadata footer */}
                    {msg.metadata && (
                      <div className="flex items-center gap-4 opacity-40 hover:opacity-100 transition-opacity duration-300 px-1">
                        <div className="flex items-center gap-1.5">
                          <div className="w-7 h-7 rounded-lg bg-[var(--accent-bg)] flex items-center justify-center text-[var(--accent)] shrink-0">
                            <span className="material-icons-round text-[13px]">psychology</span>
                          </div>
                          <span className="text-[0.65rem] font-bold uppercase tracking-widest" style={{ color: "var(--accent)" }}>
                            LexVed Intelligence Engine
                          </span>
                        </div>
                        <div className="flex items-center gap-1.5">
                          <span className="material-icons-round text-[12px]">bolt</span>
                          <span className="text-[0.65rem] font-bold uppercase tracking-wider">
                            {msg.metadata.generation_time != null
                              ? `Generation: ${msg.metadata.generation_time.toFixed(2)}s`
                              : "Generating..."}
                          </span>
                        </div>
                        {msg.metadata.category && (
                          <div className="flex items-center gap-1.5 ml-auto">
                            <span className="text-[0.65rem] px-2 py-0.5 rounded-full border border-[var(--border)] uppercase tracking-tighter">
                              {msg.metadata.category} • {msg.metadata.subcategory}
                            </span>
                          </div>
                        )}
                      </div>
                    )}

                    {/* Citations at bottom */}
                    {(citations.length > 0 || (msg.sources && msg.sources.length > 0)) && (
                      <CitationCard citations={citations} sources={msg.sources} onCitationClick={onCitationClick} />
                    )}
                  </div>
                </div>
              )}
            </motion.div>
          );
        })}
      </div>

      {/* Floating Scroll-to-Bottom Pill Button (only visible when user scrolls up) */}
      {showScrollBottom && (
        <div className="sticky bottom-4 w-full flex justify-center pointer-events-none z-20 pb-1">
          <button
            onClick={() => scrollToBottom(true)}
            className="pointer-events-auto flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-[#18181c]/95 hover:bg-[#222226] border border-[#D4AF37]/50 text-[#D4AF37] text-xs font-semibold shadow-2xl backdrop-blur-md transition-all duration-200 hover:scale-105 cursor-pointer"
            title="Scroll down to latest generated content"
          >
            <span className="material-icons-round text-[15px] animate-bounce">arrow_downward</span>
            <span className="font-mono text-[10px] uppercase tracking-wider">Jump to Latest</span>
          </button>
        </div>
      )}
    </div>
  );
}
