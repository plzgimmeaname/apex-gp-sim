import React from "react";

/** The Apex GP Sim logo: an original mark (a chevron over a racing line) and a wordmark. Replaces LibreCorsa's logo, which
 *  its trademark policy keeps for the official site (TRADEMARK.md). Same props as before so every screen keeps working. */
export type LogoTone = "on-dark" | "on-light" | "mono";
export const LOGO_TAGLINE = "A port of LibreCorsa";

export interface LibreCorsaLogoProps {
  variant?: "full" | "compact" | "mark";
  size?: "sm" | "md" | "lg";
  className?: string;
  subtitle?: string;
  tone?: LogoTone;
}
export interface LibreCorsaMarkProps {
  className?: string;
  title?: string;
  tone?: LogoTone;
  detail?: "auto" | "full" | "small";
}
const SIZES = { sm: { mark: "h-8 w-8", word: "text-lg", gap: "gap-2.5" }, md: { mark: "h-11 w-11", word: "text-2xl", gap: "gap-3" }, lg: { mark: "h-14 w-14", word: "text-[clamp(1.5rem,min(8.4vw,7vh),2.6rem)]", gap: "gap-4" } } as const;

export const LibreCorsaMark: React.FC<LibreCorsaMarkProps> = ({ className, title = "Apex GP Sim", tone = "on-dark" }) => {
  const mono = tone === "mono", fg = mono ? "currentColor" : "#ffb020";
  return (
    <svg viewBox="5 5 118 118" className={className} fill="none" role={title ? "img" : undefined} aria-hidden={title ? undefined : true} aria-label={title || undefined}>
      {mono ? null : <rect x="5" y="5" width="118" height="118" rx="26" fill="#0b0d14" />}
      <path d="M30 92 L64 30 L98 92" stroke={fg} strokeWidth="13" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M34 104 C54 92 74 92 94 104" stroke={fg} strokeOpacity={mono ? 1 : 0.55} strokeWidth="7" strokeLinecap="round" />
    </svg>
  );
};

export const LibreCorsaLogo: React.FC<LibreCorsaLogoProps> = ({ variant = "full", size = "md", className = "", subtitle, tone = "on-dark" }) => {
  const s = SIZES[size], word = tone === "on-light" ? "text-[#0b0d14]" : tone === "mono" ? "text-current" : "text-white";
  if (variant === "mark") return <LibreCorsaMark className={className || s.mark} tone={tone} />;
  return (
    <div className={`inline-flex items-center ${s.gap} ${className}`}>
      <LibreCorsaMark className={s.mark} tone={tone} title="" />
      <div className="flex flex-col leading-none">
        <span className={`${s.word} ${word} font-extrabold tracking-[0.08em]`}>APEX GP SIM</span>
        {variant === "full" ? <span className="mt-1 text-[0.7rem] tracking-[0.18em] text-white/55">{subtitle || LOGO_TAGLINE}</span> : null}
      </div>
    </div>
  );
};
