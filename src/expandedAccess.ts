import { Navigation } from "decky-frontend-lib";

// Everything SkullKey shows opens in one place, the expanded view (#18).
export const EXPANDED_EVENT = "skullkey-open-expanded";
export type ExpandedRequest = { section?: string };
/** Open the expanded view, on this section when one is given. */
export const requestSkullKeyExpanded = (section?: string) =>
  window.dispatchEvent(new CustomEvent<ExpandedRequest>(EXPANDED_EVENT, { detail: { section } }));

// Steam's own pages open UNDER our windows: close them before going there.
const openWindows = new Set<() => void>();
/** Call the returned function once the window is closed. */
export function trackWindow(close: () => void): () => void {
  openWindows.add(close);
  return () => { openWindows.delete(close); };
}
/** Close what is open above the expanded view (a game page). */
export function closeWindowsAbove(main: () => void) {
  for (const close of [...openWindows].reverse()) if (close !== main) { openWindows.delete(close); close(); }
}
/** Close SkullKey's windows. True when at least one was open. */
export function leaveSkullKey(): boolean {
  const closing = [...openWindows].reverse();
  openWindows.clear();
  for (const close of closing) close();
  return closing.length > 0;
}
export function goToSteamPage(route: string) {
  Navigation.CloseSideMenus();
  leaveSkullKey();
  Navigation.Navigate(route);
}
export function goToWebPage(url: string) {
  Navigation.CloseSideMenus();
  leaveSkullKey();
  Navigation.NavigateToExternalWeb(url);
}
