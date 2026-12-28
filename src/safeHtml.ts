// Store descriptions and tool messages come from outside (#17). They are read as
// an inert document, then rebuilt as React elements from this short list: no
// attribute, script or link of theirs ever reaches Steam's interface.
const KEEP = new Set(["b", "strong", "i", "em", "u", "s", "small", "sub", "sup", "br", "hr", "p", "div", "span",
    "ul", "ol", "li", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "code",
    "table", "thead", "tbody", "tr", "td", "th"]);
const DROP = new Set(["script", "style", "template", "noscript", "iframe", "object", "embed", "svg", "math", "title",
    "textarea", "select", "xmp", "noembed", "noframes", "plaintext"]);
const MAX_DEPTH = 40;

type Create = (type: any, props: any, ...children: any[]) => any;

export function toElements(nodes: ArrayLike<any>, create: Create, depth = 0): any[] {
    const out: any[] = [];
    for (let i = 0; i < nodes.length; i++) {
        const node = nodes[i];
        if (node.nodeType === 3) {
            out.push(node.nodeValue);
            continue;
        }
        if (node.nodeType !== 1) continue;
        const tag = String(node.localName).toLowerCase();
        if (DROP.has(tag)) continue;
        const children = depth < MAX_DEPTH ? toElements(node.childNodes, create, depth + 1) : [node.textContent];
        if (tag === "br" || tag === "hr") out.push(create(tag, { key: i }));
        else if (KEEP.has(tag)) out.push(create(tag, { key: i }, ...children));
        else out.push(...children);
    }
    return out;
}

export function safeHtml(html: unknown): any[] {
    const doc = new DOMParser().parseFromString(String(html ?? ""), "text/html");
    return toElements(doc.body.childNodes, (window as any).SP_REACT.createElement);
}
