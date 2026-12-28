// Which compatibility tool a shortcut runs with.
//
// Never call SpecifyCompatTool(id, ""): since the Steam client of 2026-12-21
// it leaves a shortcut that no longer starts ("compatibility tool failed"),
// or that runs a Linux script through Proton. A shortcut nobody touched runs
// natively, so a Linux app simply needs no call at all.

const PROTON_STABLE = "proton-stable"; // Steam's own alias for its default Proton

/** Proton for a Windows game: the user's default, else the first stable one, else Steam's. */
export async function defaultProton(): Promise<string> {
    const chosen = settingsStore.settings.strCompatTool;
    if (chosen) return chosen;
    try {
        // Gone from recent Steam clients.
        const list = (SteamClient.Apps as any).GetAvailableCompatTools;
        if (typeof list === "function") {
            const tools: any[] = await list.call(SteamClient.Apps, 1);
            const tool = tools.find(x => x.strToolName?.startsWith("proton") && !x.strToolName.includes("experimental"));
            if (tool) return tool.strToolName;
        }
    } catch { /* fall through */ }
    return PROTON_STABLE;
}

function currentCompatTool(id: number): Promise<string> {
    return new Promise(resolve => {
        let handle: any;
        let done = false;
        const finish = (tool: string) => {
            if (done) return;
            done = true;
            clearTimeout(timer);
            setTimeout(() => handle?.unregister(), 0);
            resolve(tool);
        };
        const timer = setTimeout(() => finish(""), 3000);
        handle = SteamClient.Apps.RegisterForAppDetails(id, (d: any) => finish(d?.strCompatToolName || ""));
    });
}

/** A Linux app needs a shortcut without any tool. Steam offers no safe way to
 *  take one off, so a shortcut that has one is replaced: returns the new id,
 *  or the same id when nothing was wrong. The caller removes the old one. */
export async function nativeShortcut(id: number, name: string): Promise<number> {
    if (!await currentCompatTool(id)) return id;
    const fresh = await SteamClient.Apps.AddShortcut(name, "/bin/bash", "", "");
    await appDetailsCache.FetchDataForApp(fresh);
    await appDetailsStore.RequestAppDetails(fresh);
    SteamClient.Apps.SetShortcutName(fresh, name);
    return fresh;
}
