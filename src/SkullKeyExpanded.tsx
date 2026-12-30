import { ModalRoot, Navigation, ServerAPI, showModal } from "decky-frontend-lib";
import { useEffect, useState } from "react";
import { FaSkull as Skull, FaDownload as Download, FaCog as Cog } from "react-icons/fa";
import { deferredView } from "./deferredView";
import { closeWindowsAbove, trackWindow } from "./expandedAccess";
import { ExpandedFrame, ExpandedSection } from "./ExpandedFrame";
import { aboutPages } from "./About";
import { Content } from "./ContentTabs";
import { SkullKeyDownloads } from "./Components/DownloadsSection";
import { Loading } from "./Components/Loading";
import { ActionCard, storeTheme } from "./Components/Styled";
import { executeAction } from "./Utils/executeAction";
import { ActionSet, ExecuteArgs, StoreTabsContent } from "./Types/Types";
import { t, tabLabel } from "./i18n";

const Modal = ModalRoot as any;
const FaSkull = Skull as any, FaDownload = Download as any, FaCog = Cog as any;
type View = { close: () => void; select?: (section: string) => void };
let view = null as View | null;
let lastSection = "downloads";
type Catalogue = { setName: string; tabs: StoreTabsContent["Tabs"] };
// Shown at once the next time, so the right line has the focus; still read again.
let lastCatalogue = null as Catalogue | null;
let routeServerAPI: ServerAPI | null = null;
const deferredExpanded = deferredView(() => { if (routeServerAPI) openSkullKeyExpanded(routeServerAPI); });
function Expanded({ serverAPI, closeModal, mounted }: { serverAPI: ServerAPI; closeModal?: () => void;
  mounted: (select: (section: string) => void) => () => void }) {
  const [selected, select] = useState(lastSection);
  const [catalogue, setCatalogue] = useState(lastCatalogue);
  const [failed, setFailed] = useState(false);
  const [revision, reload] = useState(0);
  useEffect(() => mounted(select), []);
  useEffect(() => {
    let alive = true;
    setFailed(false);
    (async () => {
      try {
        const init = await executeAction<ExecuteArgs, ActionSet>(serverAPI, "MainMenu", "SkullKeyInit", { inputData: "" });
        const setName = init?.Content?.SetName;
        if (!setName) throw new Error("Missing store catalogue");
        const result = await executeAction<ExecuteArgs, StoreTabsContent>(serverAPI, setName, "GetContent", { inputData: "" });
        if (result?.Type !== "StoreTabs" || !Array.isArray(result.Content?.Tabs)) throw new Error("Invalid store catalogue");
        lastCatalogue = { setName, tabs: result.Content.Tabs };
        if (alive) setCatalogue(lastCatalogue);
      } catch { if (alive) setFailed(true); }
    })();
    return () => { alive = false; };
  }, [revision]);
  const settings = aboutPages(serverAPI, localStorage.getItem("sk_developermode") === "true").filter(p => p.visible !== false);
  const sections: ExpandedSection[] = [
    { id: "downloads", label: t("dl_title"), icon: <FaDownload /> },
    ...(catalogue?.tabs || []).map(tab => {
      const theme = storeTheme(tab.Title), Icon = theme.icon;
      return { id: "store:" + tab.ActionId, label: tabLabel(tab.Title), color: theme.color, icon: <Icon /> };
    }),
    ...settings.map((page, i) => ({ id: "settings:" + i, label: page.title as string, icon: <FaCog />, separated: i === 0 })),
  ];
  const valid = sections.some(s => s.id === selected);
  const current = valid || !catalogue ? selected : "downloads";
  const store = catalogue?.tabs.find(tab => "store:" + tab.ActionId === current);
  const setting = current.startsWith("settings:") ? settings[Number(current.slice(9))] : null;
  return <Modal closeModal={closeModal} onCancel={closeModal} bAllowFullSize>
    <ExpandedFrame brand="SkullKey" icon={<FaSkull />} sections={sections} selected={current}
      onSelect={id => { lastSection = id; select(id); }} onClose={() => closeModal?.()} closeLabel={t("view_close")}>
      {current === "downloads" ? <SkullKeyDownloads serverAPI={serverAPI} showEmpty embedded />
        : store && catalogue ? <Content key={store.ActionId} serverAPI={serverAPI} initActionSet={catalogue.setName} initAction={store.ActionId} />
        : setting ? setting.content : <Loading />}
      {failed && <ActionCard onClick={() => reload(v => v + 1)}>{t("free_refresh")}</ActionCard>}
    </ExpandedFrame>
  </Modal>;
}
/** Open the view, or move the open one to this section. */
export function openSkullKeyExpanded(serverAPI: ServerAPI, section?: string) {
  if (section) lastSection = section;
  Navigation.CloseSideMenus();
  if (view) {
    closeWindowsAbove(view.close);
    if (section) view.select?.(section);
    return;
  }
  let modal: { Close: () => void } | null = null;
  const own: View = { close: () => { forget(); modal?.Close(); } };
  const untrack = trackWindow(own.close);
  // Closed is closed, even if Steam removes the window later: it can open again.
  const forget = () => { untrack(); if (view === own) view = null; };
  view = own;
  try {
    modal = showModal(<Expanded serverAPI={serverAPI} mounted={select => { own.select = select; return forget; }} />);
  } catch (error) { forget(); console.error("[SkullKey] expanded view", error); }
}
export function closeSkullKeyExpanded() { deferredExpanded.cancel(); routeServerAPI = null; view?.close(); }
export function SkullKeyRoute({ serverAPI }: { serverAPI: ServerAPI }) {
  useEffect(() => {
    Navigation.NavigateBack();
    routeServerAPI = serverAPI;
    deferredExpanded.schedule();
  }, []);
  return null;
}
