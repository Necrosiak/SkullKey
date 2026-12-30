import { Dropdown, Focusable, ServerAPI } from "decky-frontend-lib";
import { VFC, useEffect, useState } from "react";
import Logger from "./Utils/logger";
import { LogFile } from "./Types/Types";
import { ScrollableWindowRelative } from './ScrollableWindow';
import { FaDownload } from "react-icons/fa";
import { ActionCard } from "./Components/Styled";
import { Hint } from "./Components/Kit";
import { t } from "./i18n";


export const LogViewer: VFC<{ serverAPI: ServerAPI; }> = ({ serverAPI }) => {
    const [logs, setLogs] = useState<LogFile[]>([] as LogFile[]);
    const [logContent, setLogContent] = useState("");
    const [saving, setSaving] = useState(false);
    const [saved, setSaved] = useState("");
    const logger = new Logger("LogViewer");
    // One file to attach to an issue, with private details removed (#18).
    const save = async () => {
        if (saving) return;
        setSaving(true);
        setSaved("");
        try {
            const r: any = await serverAPI.callPluginMethod<object, any>("save_logs", {});
            setSaved(r?.success && r.result?.ok ? t("logs_saved", { path: r.result.path }) : t("logs_failed"));
        } catch (e) {
            logger.error(e);
            setSaved(t("logs_failed"));
        }
        setSaving(false);
    };
    const fetchLogs = async () => {
        try {
            const response = await serverAPI.callPluginMethod<object, LogFile[]>("get_logs", {});
            logger.log(response);
            if (response.result instanceof Array) {
                setLogs(response.result);
                if (response.result.length > 0) {
                    setLogContent(response.result[0].Content);
                }
            }
        } catch (e) {
            logger.error(e);
        }
    };
    useEffect(() => {

        fetchLogs();
    }, []);



    return (
        <Focusable
            style={{
                display: 'flex',
                flexDirection: 'column',
                gap: '15px',
                height: '100%',
                padding: '0 15px'
            }}
        >
            <div>
                <ActionCard color="#3498db" disabled={saving} onClick={save}>
                    <FaDownload size={12} />
                    <span>{t("logs_save")}</span>
                </ActionCard>
                <Hint><span role="status" style={{ overflowWrap: "anywhere" }}>{saved || t("logs_desc")}</span></Hint>
            </div>
            {logs.length > 0 && (
                <>
                    <Dropdown rgOptions={logs.map((log) => {
                        return { data: log.FileName, label: log.FileName };
                    })}
                        selectedOption={logs[0].FileName}
                        onChange={(e: any) => {
                            const temp = logs.find((log) => log.FileName == e.data);
                            setLogContent(temp?.Content || "");

                        }} />
                    <ScrollableWindowRelative >
                        <div style={{ padding: '5px 0', whiteSpace: 'pre-wrap' }}>
                            {logContent}
                        </div>
                    </ScrollableWindowRelative>
                </>
            )}
        </Focusable>
    );
};
