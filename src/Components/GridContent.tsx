import { Focusable, Menu, MenuItem, Navigation, ServerAPI, Spinner, gamepadTabbedPageClasses, showContextMenu, showModal } from "decky-frontend-lib";
import { CARD, KitCss, MUTED, Pill, TextField } from "./Kit";
import { openDiskAdd } from "./DiskAddModal";
import { ContentResult, ContentType, ExecuteArgs, GameData, GameDataList, MenuAction, ScriptActions } from "../Types/Types";
import { Dispatch, SetStateAction, VFC, memo, useEffect, useState } from "react";
import GameGridItem from './GameGridItem';
import { GameDetailsItem } from './GameDetailsItem';
import Logger from "../Utils/logger";
import { FaSlidersH, FaCog, FaRegCheckCircle, FaDownload } from 'react-icons/fa';
import { LoginContent } from './LoginContent';
import { executeAction } from '../Utils/executeAction';
import { ConfEditor } from '../ConfEditor';
import { FaStore } from "react-icons/fa6";
import { IconBtn, storeTheme } from './Styled';
import { t } from '../i18n';

export const contentTabsContainerClass = 'content-tabs-container';
export const gridContentContainerClass = 'grid-content-container';

interface GridContentArgs {
    filter?: string;
    installed?: boolean;
    limited?: boolean;
    access?: string;
}

interface GridContentCache {
    filter: string;
    installed: boolean;
}

interface GridContentProps {
    content: GameDataList;
    serverAPI: ServerAPI;
    initActionSet: string;
    refreshContent: (actionArgs: GridContentArgs, onFinish?: () => void) => void;
    argsCache: GridContentCache;
    setArgsCache: Dispatch<SetStateAction<GridContentCache>>;
}

export const GridContent: VFC<GridContentProps> = ({ content, serverAPI, initActionSet, refreshContent, argsCache, setArgsCache }) => {
    const logger = new Logger('ContentGrid');
    const [isLimited, setIsLimited] = useState(false);
    const [isLimitedLoading, setIsLimitedLoading] = useState(false);
    const [installedFilterLoading, setInstalledLoading] = useState(false);
    const [scriptActions, setScriptActions] = useState<MenuAction[] | null>();
    const [filter, setFilter] = useState(argsCache.filter);
    // L'icône des réglages seulement si le magasin a une page de réglages :
    // Ubisoft, Battle.net, Minecraft… n'en ont pas, et l'appeler ouvrait une
    // fenêtre « Action not found » (SkullKey #4).
    const [hasTabConfig, setHasTabConfig] = useState(false);
    const [accessFilter, setAccessFilter] = useState<string>("");
    // The store is re-reading its library in the background (new purchases,
    // claimed free games): reload the grid once it had time to finish.
    useEffect(() => {
        if (content.Refreshing !== "true") return;
        const timer = setTimeout(() => refreshContent({ ...argsCache, limited: isLimited }), 20000);
        return () => clearTimeout(timer);
    }, [content]);
    // A sign-in that finished on its own page (Xbox) changes the library.
    useEffect(() => {
        const onDone = () => refreshContent({ ...argsCache, limited: isLimited });
        window.addEventListener("skullkey-login-done", onDone);
        return () => window.removeEventListener("skullkey-login-done", onDone);
    }, [argsCache, isLimited]);
    useEffect(() => {
        serverAPI.callPluginMethod<{ actionSet: string; actionName: string }, boolean>(
            "has_action", { actionSet: initActionSet, actionName: "GetTabConfigActions" })
            .then((r) => setHasTabConfig(!!(r.success && r.result))).catch(() => setHasTabConfig(false));
    }, [initActionSet]);

    useEffect(() => {
        (async () => {
            try {
                const actionRes = await executeAction<ExecuteArgs, ScriptActions>(serverAPI, initActionSet, "GetScriptActions", {});
                logger.debug('Get sscript actions result', actionRes);
                if (!actionRes) {
                    return;
                }
                const scriptActions = actionRes.Content;
                setScriptActions(scriptActions.Actions);
            }
            catch (e) {
                logger.error(e);
            }
        })();
    }, []);

    const actionsMenu = (e: any) => {
        showContextMenu(
            <Menu label={t("menu_actions")} cancelText={t("menu_cancel")} onCancel={() => { }}>
                {scriptActions?.map((action) =>
                    <MenuItem
                        onSelected={async () => {
                            const args = {
                                shortname: "",
                                steamClientID: "",
                                startDir: "",
                                compatToolName: "",
                                inputData: "",
                                gameId: "",
                                appId: ""
                            };
                            const result = await executeAction<ExecuteArgs, ContentResult<ContentType>>(serverAPI, initActionSet, action.ActionId, args);
                            if (result?.Type == "RefreshContent") {
                                refreshContent({ ...argsCache, limited: isLimited });
                            }
                            logger.debug("runScript result", result);
                        }}
                    >
                        {action.Title}
                    </MenuItem>
                )}
            </Menu>,
            e.currentTarget ?? window
        );
    };

    const updateCache: <Param extends keyof GridContentArgs>(param: Param, value: GridContentArgs[Param], onFinish?: () => void) => void =
        (param, value, onFinish) => {
            const newCache = { ...argsCache, [param]: value };
            refreshContent({ ...newCache, limited: isLimited }, () => {
                setArgsCache(newCache);
                onFinish?.();
            });
        };

    return (
        <Focusable
            className={gridContentContainerClass}
            onSecondaryButton={() => {
                setInstalledLoading(true);
                updateCache('installed', !argsCache.installed, () => setInstalledLoading(false));
            }}
            onOptionsButton={() => {
                setIsLimitedLoading(true);
                refreshContent({ ...argsCache, limited: !isLimited }, () => {
                    setIsLimited(!isLimited);
                    setIsLimitedLoading(false);
                });
            }}
            onSecondaryActionDescription={
                <div style={{ display: 'flex', gap: '4px' }}>
                    <text>Toggle Installed</text>
                    {argsCache.installed && <FaRegCheckCircle style={{ alignSelf: 'center' }} size='14px' />}
                    {installedFilterLoading && <Spinner style={{ width: '20px' }} />}
                </div>
            }
            onOptionsActionDescription={
                <div style={{ display: 'flex', gap: '4px' }}>
                    <text>{isLimited ? t('show_all') : t('limit_results')}</text>
                    {isLimitedLoading && <Spinner style={{ width: '20px' }} />}
                </div>
            }
        >
            <KitCss />
            <style>{`
                .${contentTabsContainerClass} .${gamepadTabbedPageClasses.TabContentsScroll} {
                    scroll-padding-top: calc( var(--basicui-header-height) + 140px ) !important;
                    scroll-padding-bottom: 80px;
                }
                .${contentTabsContainerClass} .${gamepadTabbedPageClasses.TabContents} .${gridContentContainerClass} {
                    padding-top: 15px;
                }
            `}</style>
            <Focusable flow-children="row" navEntryPreferPosition={2} style={{ display: "flex", gap: '8px', alignItems: 'stretch' }}>
                <div style={{ flex: 1, minWidth: 0 }}>
                    <TextField
                        placeholder={t("search")}
                        value={filter}
                        onChange={(e: any) => {
                            updateCache('filter', e.target.value);
                            setFilter(e.target.value);
                        }}
                    />
                </div>
                {initActionSet === "DisksActions" && (
                    <Pill
                        onClick={() => openDiskAdd(serverAPI, () => refreshContent && refreshContent())}>
                        {t("disks_add_button")}
                    </Pill>
                )}
                <IconBtn color={storeTheme(initActionSet).color} label={t("menu_actions")} onClick={actionsMenu} disabled={!scriptActions}>
                    <FaSlidersH style={{ verticalAlign: 'middle' }} />
                </IconBtn>
                {/* Steam's Downloads page, where SkullKey's queue is shown on top */}
                <IconBtn color={storeTheme(initActionSet).color} label={t("dl_title")} onClick={() => {
                    Navigation.CloseSideMenus();
                    Navigation.Navigate("/skullkey-downloads");
                }}>
                    <FaDownload style={{ verticalAlign: 'middle' }} />
                </IconBtn>
                {hasTabConfig && <IconBtn color={storeTheme(initActionSet).color} label={t("menu_config")} onClick={() => showModal(
                    <ConfEditor
                        serverAPI={serverAPI}
                        initActionSet={initActionSet}
                        initAction="GetTabConfigActions"
                        contentId="0"
                        refreshParent={() => refreshContent({ ...argsCache, limited: isLimited })}
                    />
                )}>
                    <FaCog style={{ verticalAlign: 'middle' }} />
                </IconBtn>}
                {content.storeURL &&
                    <IconBtn color={storeTheme(initActionSet).color} label={t("open_store")} onClick={() => {
                        if (content.storeURL)
                            Navigation.NavigateToExternalWeb(content.storeURL);
                    }}>
                        <FaStore />
                    </IconBtn>}
            </Focusable>
            {content.NeedsLogin === "true" && (
                <div style={{ paddingTop: '15px' }}>
                    <LoginContent serverAPI={serverAPI} initActionSet={initActionSet} initAction="GetLoginActions" />
                </div>
            )}
            {initActionSet === "XboxActions" && (
                <Focusable flow-children="row" navEntryPreferPosition={2} className="sk-card sk-ui"
                    style={{ ...CARD, display: "flex", gap: 3, padding: 3, marginTop: 12, flexWrap: "wrap" }}>
                    {(["", "owned", "gamepass", "free", "installed", "unsupported"] as const).map(key => (
                        <Pill key={key || "all"} active={accessFilter === key} color={storeTheme(initActionSet).color}
                            style={{ flex: "1 1 auto", ...(accessFilter === key ? {} : { background: "transparent", border: "1px solid transparent", color: MUTED }) }}
                            onClick={() => {
                                setAccessFilter(key);
                                refreshContent({ ...argsCache, limited: isLimited, access: key });
                            }}>
                            {t(key ? `xbox_filter_${key}` : "xbox_filter_all")}
                        </Pill>
                    ))}
                </Focusable>
            )}
            {argsCache.installed && (
                <div style={{ margin: '8px', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '5px' }}>
                    <div style={{ backgroundColor: storeTheme(initActionSet).color + '66', flex: 'auto', height: '1px' }} />
                    <div style={{ color: storeTheme(initActionSet).color, fontSize: '12px', textTransform: 'uppercase', fontWeight: 700 }}>
                        {t("xbox_filter_installed")}
                    </div>
                    <div style={{ backgroundColor: storeTheme(initActionSet).color + '66', flex: 'auto', height: '1px' }} />
                </div>
            )}
            {content.Games?.length === 0 && (
                <div style={{ textAlign: 'center', padding: '15px' }}>
                   
                    {argsCache.filter !== "" && (
                        <div>
                            No games match the filter: {argsCache.filter}. Clear the search bar.
                        </div>
                    )}
                    {argsCache.installed && (
                        <div>
                            No installed games. Push X to toggle installed games off.
                        </div>
                    )}
                </div>   
            )}
            <GridItems
                serverAPI={serverAPI}
                games={content.Games ?? []}
                initActionSet={initActionSet}
            />
        </Focusable>
    );
};

interface GridItemsProperties {
    games: GameData[];
    serverAPI: ServerAPI;
    initActionSet: string;
}

const GridItems: VFC<GridItemsProperties> = memo(({ serverAPI, games, initActionSet }) => {
    const logger = new Logger("GridContainer");

    const imgAreaWidth = '120px';
    const imgAreaHeight = '165px';

    return (
        <>
            <Focusable
                style={{
                    display: "grid",
                    justifyContent: "space-between",
                    gridGap: "16px 12px",
                    gridTemplateColumns: `repeat(auto-fill, ${imgAreaWidth})`,
                    marginTop: '15px'
                }}
                //@ts-ignore
                navEntryPreferPosition={0} // always enter the grid on its first game (top left)
            >
                {games.map((game: GameData) => (
                    <GameGridItem
                        gameData={game}
                        imgAreaWidth={imgAreaWidth}
                        imgAreaHeight={imgAreaHeight}
                        onClick={() => {
                            logger.debug("onClick game: ", game);
                            // logger.debug("setActiveGame", game.ShortName);
                            // setActiveGame(game.ShortName);
                            const modal = showModal(
                                <GameDetailsItem
                                    serverAPI={serverAPI}
                                    shortname={game.ShortName}
                                    initActionSet={initActionSet}
                                    closeModal={() => modal.Close()}
                                />
                            );
                        }}
                    />
                ))}
            </Focusable>
        </>
    );
});
