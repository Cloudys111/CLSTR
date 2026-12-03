from pathlib import Path

p = Path("shared/page.js")
s = p.read_text(encoding="utf-8")

k_target = "if (this.hud.restartCluster) keys.push('@restart');"
k_add = k_target + "\n        keys.push('@console');"

r_target = "if (k === '@cleanram') { this.cleanRamRow(cv, x, y, colW, h); return; }"
r_add = r_target + "\n            if (k === '@console') { this.consoleRow(cv, x, y, colW, h); return; }"

hook_init = """
_ensureDbgLog() {
    if (this._dbgLogs) return;
    this._dbgLogs = [];
    const push = (lvl, args) => {
        try {
            const msg = args.map((a) => {
                if (a instanceof Error) return a.name + ': ' + a.message;
                if (typeof a === 'object') { try { return JSON.stringify(a); } catch (_) { return String(a); } }
                return String(a);
            }).join(' ');
            const ts = new Date().toISOString().slice(11, 23);
            this._dbgLogs.push('[' + ts + ' ' + lvl + '] ' + msg);
            if (this._dbgLogs.length > 60) this._dbgLogs.shift();
            if (this.consoleOpen) this.kick();
        } catch (_) {}
    };
    const origErr = console.error ? console.error.bind(console) : null;
    const origWarn = console.warn ? console.warn.bind(console) : null;
    if (origErr) console.error = (...a) => { push('ERR', a); origErr(...a); };
    if (origWarn) console.warn = (...a) => { push('WRN', a); origWarn(...a); };
    if (typeof window !== 'undefined' && window.addEventListener) {
        window.addEventListener('error', (ev) => {
            push('ERR', [ev.message || 'error', ev.filename ? (ev.filename + ':' + ev.lineno) : '']);
        });
        window.addEventListener('unhandledrejection', (ev) => {
            push('REJ', [ev.reason || 'unhandled rejection']);
        });
    }
}

consoleRow(cv, x, y, w, h) {
    this._ensureDbgLog();
    const base = this.rowBox(cv, x, y, w, 'Console', h);
    const bt = 'Open', bw = cv.textWidth(bt, 16, { font: 'bold', literal: true }) + 40, bh = Math.min(36, h - 8);
    cv.roundRect(x + w - bw - 14, y + (h - bh) / 2, bw, bh, bh / 2, C.blue);
    cv.text(bt, x + w - 14 - bw / 2, base - 1, 16, '#ffffff', { align: 'center', font: 'bold', literal: true });
    cv.target(x, y, w, h, () => { this.consoleOpen = true; this.kick(); }, 'console:open', 12);
}

drawConsoleOverlay(cv) {
    this._ensureDbgLog();
    if (!this.consoleOpen) return false;
    const hudLogs = this.hud.getRecentLogs ? this.hud.getRecentLogs() : (this.hud.recentLogs || (this.hud.log && this.hud.log.recent ? this.hud.log.recent() : []));
    const combined = (Array.isArray(hudLogs) && hudLogs.length ? hudLogs : this._dbgLogs) || [];
    const lines = combined.slice(-18);
    cv.roundRect(12, 12, W - 24, H - 24, 14, '#09080df2');
    cv.strokeRoundRect(12, 12, W - 24, H - 24, 14, 1, C.line);
    cv.text('Console (tap anywhere to close)', 28, 38, 18, C.gold, { font: 'bold', literal: true });
    if (!lines.length) {
        cv.text('No console logs captured yet. Switch themes or trigger an error.', 28, 72, 14, C.dim, { literal: true });
    } else {
        let y = 68;
        for (let i = 0; i < lines.length; i++) {
            cv.text(String(lines[i]).slice(0, 120), 28, y, 13, C.text, { literal: true });
            y += 20;
            if (y > H - 24) break;
        }
    }
    cv.target(12, 12, W - 24, H - 24, () => { this.consoleOpen = false; this.kick(); }, 'console:close', 99);
    return true;
}
"""

assert k_target in s, "k_target not found"
assert r_target in s, "r_target not found"
s = s.replace(k_target, k_add, 1).replace(r_target, r_add, 1)

cls_idx = s.find("class Page")
assert cls_idx != -1, "class Page not found"
brace_start = s.find("{", cls_idx)
assert brace_start != -1, "opening brace for class Page not found"

depth = 0
in_str = None
escape = False
line_comment = False
block_comment = False
class_end_idx = -1

i = brace_start
n = len(s)
while i < n:
ch = s[i]
nxt = s[i + 1] if i + 1 < n else ""

if line_comment:
    if ch == "\n":
        line_comment = False
elif block_comment:
    if ch == "*" and nxt == "/":
        block_comment = False
        i += 1
elif in_str:
    if escape:
        escape = False
    elif ch == "\\":
        escape = True
    elif ch == in_str:
        in_str = None
else:
    if ch == "/" and nxt == "/":
        line_comment = True
        i += 1
    elif ch == "/" and nxt == "*":
        block_comment = True
        i += 1
    elif ch in ("'", '"', "`"):
        in_str = ch
    elif ch == "{":
        depth += 1
    elif ch == "}":
        depth -= 1
        if depth == 0:
            class_end_idx = i
            break
i += 1

assert class_end_idx != -1, "could not find matching closing brace for class Page"
s = s[:class_end_idx] + hook_init + s[class_end_idx:]

ret_target = "        return this.ctx.ui.image('MAIN_GFX', cv);"
hook = "        if (this.drawConsoleOverlay) this.drawConsoleOverlay(cv);\n" + ret_target
assert ret_target in s, "return statement not found"
if "if (this.drawConsoleOverlay) this.drawConsoleOverlay(cv);" not in s:
s = s.replace(ret_target, hook, 1)

p.write_text(s, encoding="utf-8")
print("CONSOLE_ALWAYS_ENABLED_OK")
