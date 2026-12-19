// Shared look of our plugins (BoneCast, Steamcord, BC250 Toolkit): rounded
// cards, icon tiles, full-width text. Same names and props as Steam's
// components, so a page only changes its imports. `wide` is for the full
// pages, where text can be larger than in the quick access menu.
import { DialogButton, PanelSection as SteamSection, TextField as SteamText, gamepadDialogClasses, quickAccessControlsClasses } from "decky-frontend-lib";
import { useState } from "react";
import { FaChevronRight } from "react-icons/fa";
import { ACCENT, fill, focusHalo } from "./Styled";

const Btn = DialogButton as any;
export const CARD = { background: "rgba(255,255,255,0.045)", border: "1px solid rgba(255,255,255,0.09)", borderRadius: 12 } as const;
export const FIELD = { background: "rgba(0,0,0,0.28)", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 8 } as const;
export const MUTED = "var(--sk-muted, rgba(255,255,255,0.65))";

// Steam renames its classes on updates: read them, and a missing one only
// leaves Steam's own look.
function css(): string {
    // Steam sometimes gives two names ("A- B-"): one is enough, both together made an invalid rule.
    const cls = (map: any, key: string) => (map?.[key] ? "." + String(map[key]).trim().split(/\s+/)[0] : ".sk-absent");
    const field = cls(gamepadDialogClasses, "Field"), section = cls(quickAccessControlsClasses, "PanelSection");
    return `
.sk-ui ${section}${section} { margin-top: 0; margin-bottom: 10px; padding-top: 0; padding-bottom: 0; }
.necro-expanded-body .sk-ui ${section}${section} { padding-left: 0; padding-right: 0; }
.sk-wide { --sk-fs: 15px; --sk-fs2: 12.5px; }
.sk-text ${field}${field}${field} { padding: 0; margin: 0; background: transparent; }
.sk-text ${field}${field}${field}::after { display: none; }
.sk-text input.DialogTextInputBase.DialogTextInputBase { background: ${FIELD.background}; border: ${FIELD.border};
  border-radius: 8px; font-size: 14px; padding: 10px 12px; margin: 0; box-shadow: none; width: 100%; box-sizing: border-box; }
.sk-text input.DialogTextInputBase.DialogTextInputBase:focus { border-color: ${ACCENT}; }
.sk-text .DialogInput_Wrapper { margin: 0; }
/* Steam's accessibility settings reach us through these two queries. */
@media (prefers-contrast: more) {
  .sk-ui { --sk-muted: #fff; }
  .sk-card { background: #000 !important; border-color: #fff !important; }
  .sk-ui button.DialogButton, .sk-text input.DialogTextInputBase.DialogTextInputBase { border-color: #fff !important; }
  .sk-ui [role=switch] rect { stroke: #fff; stroke-width: 1.5; }
}
@media (prefers-reduced-motion: reduce) { .sk-ui, .sk-ui * { transition: none !important; } }`;
}
export const KitCss = () => <style>{css()}</style>;
export const Kit = ({ wide, children }: { wide?: boolean; children?: any }) => (
    <div className={wide ? "sk-ui sk-wide" : "sk-ui"}><KitCss />{children}</div>
);
// Block without a card of its own (the header).
export const Plain = ({ children }: { children?: any }) => <SteamSection>{children}</SteamSection>;

// Store logos keep their colour, lightened when it is too dark to read (Xbox green).
export const Tile = ({ size = 26, color = "#8b96ff", children }: { size?: number; color?: string; children?: any }) => (
    <div aria-hidden="true" style={{ width: size, height: size, flexShrink: 0, borderRadius: size / 3.4, display: "flex", alignItems: "center",
        justifyContent: "center", fontSize: Math.round(size * 0.5), color: color === "#107c10" ? "#4ade80" : color, background: color + "33" }}>{children}</div>
);

// Titled card for the full pages; PanelSection is the same card in the quick access menu.
export const Section = ({ title, color, icon: Icon, flush, children }: { title?: any; color?: string; icon?: any; flush?: boolean; children?: any }) => (
    <div className="sk-card" style={{ ...CARD, width: "100%", boxSizing: "border-box", padding: 12, margin: flush ? 0 : "0 0 10px", color: "#fff",
        display: "flex", flexDirection: "column", gap: 8 }}>
        {title && (
            <div style={{ display: "flex", alignItems: "center", gap: 9, fontSize: "calc(var(--sk-fs, 13px) + 1px)", fontWeight: 700 }}>
                {Icon && <Tile color={color}><Icon /></Tile>}<span style={{ minWidth: 0 }}>{title}</span>
            </div>
        )}
        {children}
    </div>
);
export const PanelSection = (props: { title?: any; color?: string; icon?: any; children?: any }) => (
    <SteamSection><Section {...props} flush /></SteamSection>
);

// Bare button with the plugin's focus ring, base of the controls below.
export function Press({ style, children, color = ACCENT, ...rest }: any) {
    const [focused, setFocused] = useState(false);
    const on = () => setFocused(true), off = () => setFocused(false);
    return (
        <Btn noFocusRing {...rest} onFocus={on} onBlur={off} onGamepadFocus={on} onGamepadBlur={off}
            style={{ display: "block", width: "100%", minWidth: 0, minHeight: 0, height: "auto", margin: 0, padding: 0,
                boxSizing: "border-box", color: "#fff", background: "transparent", borderRadius: 8, textAlign: "left",
                lineHeight: 1.3, whiteSpace: "normal", ...style, ...focusHalo(color, focused, 1) }}>
            {children}
        </Btn>
    );
}

// One line that opens something: icon tile, name, chevron.
export const NavRow = ({ icon: Icon, color, label, onClick }: { icon: any; color?: string; label: any; onClick: () => void }) => (
    <Press color={color} onClick={onClick} style={{ padding: "6px 8px", background: "rgba(255,255,255,0.05)" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <Tile size={28} color={color}><Icon /></Tile>
            <span style={{ flex: 1, minWidth: 0, fontSize: 13, fontWeight: 600 }}>{label}</span>
            <FaChevronRight size={10} aria-hidden="true" style={{ flexShrink: 0, opacity: 0.6 }} />
        </div>
    </Press>
);

// Small button inside a row; `active` fills it (filters), `danger` is for deletions.
export const Pill = ({ active, danger, color = ACCENT, children, style, ...rest }: any) => (
    <Press color={danger ? "#f44336" : color} {...rest}
        style={{ width: "auto", flexShrink: 0, padding: "8px 14px", fontSize: 12.5, fontWeight: 600, whiteSpace: "nowrap",
            display: "flex", alignItems: "center", justifyContent: "center", gap: 6,
            color: danger ? "#ff9d94" : "#fff", background: active ? fill(color) : "rgba(255,255,255,0.08)",
            border: `1px solid ${active ? fill(color) : danger ? "rgba(255,82,82,0.45)" : "rgba(255,255,255,0.1)"}`, ...style }}>
        {children}
    </Press>
);

export const ToggleField = ({ label, description, checked, disabled, onChange }: {
    label: any; description?: any; checked: boolean; disabled?: boolean; onChange: (value: boolean) => void;
}) => (
    <Press role="switch" aria-checked={!!checked} disabled={disabled} onClick={() => onChange(!checked)}
        style={{ padding: "6px 4px", opacity: disabled ? 0.5 : 1 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div style={{ flex: 1, minWidth: 0, fontSize: "var(--sk-fs, 13px)", fontWeight: 600 }}>{label}</div>
            <svg viewBox="0 0 38 22" width="38" height="22" aria-hidden="true" style={{ flexShrink: 0 }}>
                <rect width="38" height="22" rx="11" fill={checked ? ACCENT : "rgba(255,255,255,0.18)"} />
                <circle cx={checked ? 27 : 11} cy="11" r="8" fill={checked ? "#fff" : "#c3cad1"} />
            </svg>
        </div>
        {description && <div style={{ fontSize: "var(--sk-fs2, 11px)", color: MUTED, marginTop: 3, marginRight: 48, fontWeight: 400, lineHeight: 1.4 }}>{description}</div>}
    </Press>
);

export const TextField = ({ label, ...rest }: any) => (
    <div className="sk-text">
        {label && <div style={{ fontSize: "var(--sk-fs2, 12px)", color: MUTED, margin: "0 4px 5px" }}>{label}</div>}
        <SteamText {...rest} aria-label={typeof label === "string" ? label : undefined} />
    </div>
);

// Explanatory text under a title.
export const Hint = ({ children }: { children?: any }) => (
    <div style={{ fontSize: "var(--sk-fs2, 11px)", color: MUTED, lineHeight: 1.45 }}>{children}</div>
);
