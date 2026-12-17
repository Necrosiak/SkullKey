import { Focusable, ModalRoot, Navigation, ServerAPI, showModal } from "decky-frontend-lib";
import { VFC, useEffect, useState } from "react";
import { FaCog, FaDownload, FaExpandAlt, FaGamepad, FaPlay, FaPuzzlePiece, FaSkull, FaStore } from "react-icons/fa";
import QRCode from "react-qr-code";
import { StoreContent, ContentType, StoreTabsContent, ExecuteArgs, ActionSet } from "./Types/Types";
import { executeAction } from "./Utils/executeAction";
import { ActionCard, storeTheme, ACCENT } from "./Components/Styled";
import { CARD, Kit, MUTED, NavRow, PanelSection, Plain, Press, Tile } from "./Components/Kit";
import { DOWNLOADS_ROUTE } from "./Components/DownloadsSection";
import { requestSkullKeyExpanded } from "./expandedAccess";
import { t, tabLabel } from "./i18n";

export const showQrModal = (url: string) => {
    showModal(
        <ModalRoot>
            <div
                style={{
                    margin: "0 auto 1.5em auto",
                    padding: "1em",
                    borderRadius: "2em",
                    background: "#F5F5F5",
                    boxShadow: "0 1em 2em rgba(0, 0, 0, 0.5)",
                }}
            >
                <QRCode value={url} size={256} fgColor="#000000" bgColor="#F5F5F5" />
            </div>
            <span style={{ textAlign: "center", wordBreak: "break-word" }}>
                {url}
            </span>
        </ModalRoot>,
        window,
    );
};

export const MainMenu: VFC<{ serverApi: ServerAPI; content: StoreContent; initActionSet: string; initAction: string; closeModal?: () => any }> = ({
    serverApi,
    content,
    initAction,
    initActionSet,
    closeModal }) => {
    const [storeTabs, setStoreTabs] = useState<{ Title: string; ActionId: string; Category?: string }[]>([]);

    // Resolve the store tabs (Epic / GOG / Amazon ...) so the panel can show
    // one colored card per store instead of a single generic button.
    useEffect(() => {
        (async () => {
            try {
                const init = await executeAction<ExecuteArgs, ActionSet>(serverApi, initActionSet, "SkullKeyInit", { inputData: "" });
                const setName = (init?.Content as ActionSet)?.SetName;
                if (!setName) return;
                const tabsRes = await executeAction<ExecuteArgs, ContentType>(serverApi, setName, "GetContent", { inputData: "" });
                if (tabsRes?.Type === "StoreTabs") {
                    setStoreTabs((tabsRes.Content as StoreTabsContent).Tabs ?? []);
                }
            } catch (e) {
                console.error("[SkullKey] store tabs fetch failed", e);
            }
        })();
    }, []);

    useEffect(() => {
        if (localStorage.getItem('sk_firstlaunch') != "false") {
            Navigation.CloseSideMenus();
            Navigation.Navigate("/about-skullkey");
            localStorage.setItem('sk_firstlaunch', 'false');
        }
    }, []);

    const openStore = (category?: string, tabIndex?: number) => {
        Navigation.CloseSideMenus();
        if (closeModal) closeModal();
        if (tabIndex !== undefined) {
            // pre-select the tab: the store page reads this key on mount. The
            // index is relative to the (category-filtered) tabs shown there.
            try {
                localStorage.setItem("sk_forced_tab", String(tabIndex));
            } catch (e) { }
        }
        const action = content.Panels?.[0]?.Actions?.[0]?.ActionId ?? "SkullKeyInit";
        const base = `/skullkey-content/${encodeURIComponent(initActionSet)}/${encodeURIComponent(action)}`;
        Navigation.Navigate(category ? `${base}/${encodeURIComponent(category)}` : base);
    };

    // Game stores (Epic/GOG/Amazon) and media/apps get their own menu so they
    // never share the store page's top bar.
    const gameTabs = storeTabs.filter((t) => (t.Category ?? "games") === "games");
    const mediaTabs = storeTabs.filter((t) => t.Category === "media");

    const go = (route: string) => {
        Navigation.CloseSideMenus();
        closeModal?.();
        Navigation.Navigate(route);
    };
    const renderRows = (group: typeof storeTabs, category: string) => (
        <Focusable flow-children="column" style={{ display: "flex", flexDirection: "column", gap: 5 }}>
            {group.map((tab, index) => {
                const { color, icon } = storeTheme(tab.Title);
                return <NavRow key={tab.Title} icon={icon} color={color} label={tabLabel(tab.Title)} onClick={() => openStore(category, index)} />;
            })}
        </Focusable>
    );

    return (
        <Kit>
            <Plain><Header serverApi={serverApi} onDownloads={() => go(DOWNLOADS_ROUTE)}
                onExpand={() => { closeModal?.(); requestSkullKeyExpanded(); }} /></Plain>
            {storeTabs.length === 0 && (
                <PanelSection title={t("stores")} icon={FaStore}>
                    <NavRow icon={FaStore} label={t("open_store")} onClick={() => openStore()} />
                </PanelSection>
            )}
            {gameTabs.length > 0 && (
                <PanelSection title={t("cat_games")} icon={FaGamepad}>{renderRows(gameTabs, "games")}</PanelSection>
            )}
            {mediaTabs.length > 0 && (
                <PanelSection title={t("cat_media")} icon={FaPlay}>{renderRows(mediaTabs, "media")}</PanelSection>
            )}
            <PanelSection title={t("plugin")} icon={FaPuzzlePiece}>
                <Focusable flow-children="column" style={{ display: "flex", flexDirection: "column", gap: 5 }}>
                    <NavRow icon={FaDownload} label={t("dl_title")} onClick={() => go(DOWNLOADS_ROUTE)} />
                    <NavRow icon={FaCog} label={t("settings_about")} onClick={() => go("/about-skullkey")} />
                </Focusable>
            </PanelSection>
        </Kit>
    );
};

// Top card: version, the download in progress when there is one, expanded view.
const GOLD = storeTheme("classics").color;
const Header: VFC<{ serverApi: ServerAPI; onDownloads: () => void; onExpand: () => void }> = ({ serverApi, onDownloads, onExpand }) => {
    const [version, setVersion] = useState("");
    const [dl, setDl] = useState<{ title: string; pct: number } | null>(null);
    useEffect(() => {
        let alive = true;
        serverApi.callPluginMethod<{}, string>("get_version", {}).then(r => { if (alive && r.success) setVersion(String(r.result)); });
        const poll = async () => {
            const r = await serverApi.callPluginMethod<{}, any[]>("downloads_list", {});
            if (!alive || !r.success || !Array.isArray(r.result)) return;
            setDl(r.result.find(d => !d.paused) || r.result[0] || null);
        };
        poll();
        const timer = setInterval(poll, 3000);
        return () => { alive = false; clearInterval(timer); };
    }, []);
    const pct = Math.round(Math.min(100, Math.max(0, dl?.pct || 0)));
    return (
        <div className="sk-card" style={{ ...CARD, width: "100%", boxSizing: "border-box", padding: 10, color: "#fff" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 9 }}>
                <Tile size={38} color={GOLD}><FaSkull /></Tile>
                <div style={{ minWidth: 0, lineHeight: 1.3 }}>
                    <div style={{ fontSize: 15, fontWeight: 700 }}>SkullKey</div>
                    <div style={{ fontSize: 11, color: MUTED }}>{version ? "v" + version : "…"}</div>
                </div>
            </div>
            {dl && (
                <Press onClick={onDownloads} style={{ padding: "8px 10px", marginBottom: 7, background: "rgba(255,255,255,0.05)" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", gap: 8, fontSize: 12, fontWeight: 600 }}>
                        <span style={{ minWidth: 0 }}>{dl.title}</span><span style={{ flexShrink: 0 }}>{pct} %</span>
                    </div>
                    <div style={{ height: 4, borderRadius: 2, marginTop: 6, background: "rgba(255,255,255,0.15)" }}>
                        <div style={{ width: `${pct}%`, height: "100%", borderRadius: 2, background: ACCENT }} />
                    </div>
                </Press>
            )}
            <ActionCard color={ACCENT} active onClick={onExpand}><FaExpandAlt size={12} /> {t("view_expanded")}</ActionCard>
        </div>
    );
};
