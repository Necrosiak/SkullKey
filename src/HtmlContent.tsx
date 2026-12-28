import { DialogBody, DialogControlsSection } from "decky-frontend-lib";
import { VFC } from "react";
import { safeHtml } from "./safeHtml";


export const HtmlContent: VFC<{ content: string; }> = ({ content }) => {

    return (
        <DialogBody>
            <DialogControlsSection style={{ height: "calc(100%)" }}>
                <div>{safeHtml(content)}</div>
            </DialogControlsSection>
        </DialogBody>
    );
};
