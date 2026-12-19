// Shared visual kit — same design language as the BC250-Toolkit / Steamcord
// plugins: focusable cards with a white halo + colored glow on gamepad focus,
// one accent color per store, native Steam notifications.
import { DialogButton } from "decky-frontend-lib";
import { useState } from "react";
import { SiBattledotnet, SiEa, SiEpicgames, SiGogdotcom, SiMihoyo, SiUbisoft } from "react-icons/si";
import { TbBrandMinecraft } from "react-icons/tb";
import { FaAmazon, FaSteam, FaItchIo, FaBoxOpen, FaTv, FaMusic, FaCloud, FaThLarge, FaSkull, FaXbox, FaCompactDisc } from "react-icons/fa";
import { notifyClickable } from "../clickableNotify";

const Btn = DialogButton as any;

export const ACCENT = "#5865f2";

export interface StoreTheme {
    color: string;
    icon: any;
}

// Accent color + icon per store / media section. Keyed on either the tab title
// ("TV & Video", "Music"…) or the ActionSet name ("MediaTvActions"…) so the
// theme stays consistent between the tab bar and the game page.
export function storeTheme(name?: string): StoreTheme {
    const n = (name || "").toLowerCase();
    if (n === "steam") return { color: "#66c0f4", icon: FaSteam };
    if (n.includes("itch")) return { color: "#fa5c5c", icon: FaItchIo };
    if (n.includes("epic")) return { color: "#26bbff", icon: SiEpicgames };
    if (n.includes("gog")) return { color: "#a24bfa", icon: SiGogdotcom };
    if (n.includes("xbox")) return { color: "#107c10", icon: FaXbox };
    if (n.includes("amazon") || n.includes("prime")) return { color: "#ff9900", icon: FaAmazon };
    if (n.includes("mihoyo") || n.includes("hoyo")) return { color: "#4d8dff", icon: SiMihoyo };
    if (n.includes("battle")) return { color: "#148eff", icon: SiBattledotnet };
    if (n.includes("ubisoft")) return { color: "#c04bdb", icon: SiUbisoft };
    if (n.startsWith("ea") || n.includes("maxima")) return { color: "#ff4747", icon: SiEa };
    if (n.includes("disk") || n.includes("disc")) return { color: "#9aa4b2", icon: FaCompactDisc };
    if (n.includes("minecraft")) return { color: "#62b47a", icon: TbBrandMinecraft };
    // "Classics Reborn" tab (title) / PortsActions (SetName): revived console
    // classics — skull icon to match the SkullKey theme.
    if (n.includes("ports") || n.includes("classic")) return { color: "#c8a24b", icon: FaSkull };
    // media sections — match SetName ("mediatvactions") and tab title
    if (n.includes("mediatv") || n.startsWith("tv")) return { color: "#e5484d", icon: FaTv };
    if (n.includes("mediamusic") || n.startsWith("music")) return { color: "#30a46c", icon: FaMusic };
    if (n.includes("mediacloud") || n.startsWith("cloud")) return { color: "#00bcd4", icon: FaCloud };
    if (n.includes("mediaapps") || n.startsWith("apps")) return { color: "#eab308", icon: FaThLarge };
    return { color: ACCENT, icon: FaBoxOpen };
}

// Native Steam notification (popup + sound). The Decky toaster creates
// malformed entries without notification_type on this Steam build, which can
// crash the notifications panel — DisplayClientNotification is a transparent
// replacement (title/body).
// Streamer mode — contract SHARED with Steamcord, BoneCast and BC250 Toolkit
// (same Steam JS context): window.__necroStreamer.sources = { source: bool },
// localStorage "necro_streamer_mode" (auto | always | off, set in Steamcord).
// While live, a Steam toast is printed into the captured video: hold it.
function streamerActive(): boolean {
    let mode = "auto";
    try { mode = localStorage.getItem("necro_streamer_mode") || "auto"; } catch { }
    if (mode === "off") return false;
    if (mode === "always") return true;
    return Object.values((window as any).__necroStreamer?.sources || {}).some(Boolean);
}
const STREAMER_RETRY_MS = 15000;

export function notify(data: { title?: string; body: string; duration?: number; clickKey?: string; onClick?: () => void }) {
    if (streamerActive()) { setTimeout(() => notify(data), STREAMER_RETRY_MS); return; }
    try {
        if (data.clickKey && data.onClick && notifyClickable("skullkey", data.clickKey,
            data.title || "SkullKey", data.body, data.onClick)) return;
        const App = (window as any).App;
        const steamid = App?.GetCurrentUser?.()?.strSteamID || App?.m_CurrentUser?.strSteamID || "";
        // steamid is mandatory: without it the entry is malformed and crashes
        // the Steam notifications panel — better not to notify at all.
        if (!steamid) return;
        (window as any).SteamClient?.ClientNotifications?.DisplayClientNotification?.(
            1,
            JSON.stringify({ title: data.title || "SkullKey", body: data.body, state: "active", steamid }),
            () => { },
        );
    } catch (e) { console.error("[SkullKey] notify failed", e); }
}

// Solid backgrounds carry white text: darken the colour until it is readable
// (4.5:1). Prime's orange or a yellow store would otherwise wash it out.
export function fill(color: string): string {
    if (!/^#[0-9a-f]{6}$/i.test(color)) return color;
    let rgb = [1, 3, 5].map(i => parseInt(color.slice(i, i + 2), 16));
    const light = () => rgb.map(v => v / 255).map(v => v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)
        .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
    while (1.05 / (light() + 0.05) < 4.5) rgb = rgb.map(v => Math.floor(v * 0.95));
    return "#" + rgb.map(v => v.toString(16).padStart(2, "0")).join("");
}

// White ring + coloured glow: the only focus look of the plugin. Steam's own
// paints a light background under our white text.
export function focusHalo(color: string, focused: boolean, scale = 1.02) {
    return {
        boxShadow: focused ? `0 0 0 2px #fff, 0 0 8px 1px ${color || ACCENT}` : "none",
        transform: focused ? `scale(${scale})` : "scale(1)",
        transition: "box-shadow .08s ease, transform .08s ease",
        position: "relative" as const,
        zIndex: focused ? 1 : 0,
    };
}

// Clickable card: colored background when active, white halo + colored glow
// on gamepad focus.
export function CardBtn({ active, focused, color, disabled, center, big, onClick, onFocus, onBlur, children }: any) {
    const c = fill(color || ACCENT);
    return (
        <Btn
            noFocusRing
            disabled={disabled}
            onClick={onClick}
            onFocus={onFocus}
            onBlur={onBlur}
            onGamepadFocus={onFocus}
            onGamepadBlur={onBlur}
            style={{
                display: "flex", alignItems: "center", justifyContent: center ? "center" : "flex-start",
                gap: 8, width: "100%", minWidth: 0,
                padding: big ? "12px 14px" : "9px 11px", margin: 0, minHeight: 0, boxSizing: "border-box",
                borderRadius: 8, color: "#fff", fontSize: big ? 14 : 12.5, fontWeight: active ? 700 : 600, height: "auto", lineHeight: 1.3,
                background: active ? c : "rgba(255,255,255,0.08)",
                border: active ? "1px solid " + c : "1px solid rgba(255,255,255,0.1)",
                opacity: disabled ? 0.5 : 1,
                ...focusHalo(color, focused),
            }}
        >
            {children}
        </Btn>
    );
}

// Self-focused CardBtn for isolated actions.
export function ActionCard({ color, active, disabled, center, big, onClick, children }: any) {
    const [focused, setFocused] = useState(false);
    return (
        <CardBtn
            color={color}
            active={active}
            disabled={disabled}
            focused={focused}
            center={center !== false}
            big={big}
            onClick={onClick}
            onFocus={() => setFocused(true)}
            onBlur={() => setFocused(false)}
        >
            {children}
        </CardBtn>
    );
}

// Small square icon button (toolbar) with the same halo treatment.
export function IconBtn({ color, disabled, label, onClick, children }: any) {
    const [focused, setFocused] = useState(false);
    return (
        <Btn
            title={label}
            aria-label={label}
            disabled={disabled}
            onClick={onClick}
            onFocus={() => setFocused(true)}
            onBlur={() => setFocused(false)}
            onGamepadFocus={() => setFocused(true)}
            onGamepadBlur={() => setFocused(false)}
            noFocusRing
            style={{
                width: 48, minWidth: 48, padding: 0, margin: 0, minHeight: 40, height: "auto", boxSizing: "border-box",
                display: "flex", alignItems: "center", justifyContent: "center",
                borderRadius: 8, color: "#fff",
                background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)",
                opacity: disabled ? 0.5 : 1,
                ...focusHalo(color, focused, 1),
            }}
        >
            {children}
        </Btn>
    );
}
