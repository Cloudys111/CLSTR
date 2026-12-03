from pathlib import Path

p = Path("shared/page.js")
s = p.read_text(encoding="utf-8")

k_target = "if (this.hud.restartCluster) keys.push('@restart');"
k_add = k_target + "\n        if (this.hud.getRecentLogs || this.hud.recentLogs || (this.hud.log && this.hud.log.recent)) keys.push('@console');"

r_target = "if (k === '@cleanram') { this.cleanRamRow(cv, x, y, colW, h); return; }"
r_add = r_target + "\n            if (k === '@console') { this.consoleRow(cv, x, y, colW, h); return; }"

methods = """

consoleRow(cv, x, y, w, h) {
    const base = this.rowBox(cv, x, y, w, 'Console', h);
    const bt = 'Open', bw = cv.textWidth(bt, 16, { font: 'bold', literal: true }) + 40, bh = Math.min(36, h - 8);
    cv.roundRect(x + w - bw - 14, y + (h - bh) / 2, bw, bh, bh / 2, C.blue);
    cv.text(bt, x + w - 14 - bw / 2, base - 1, 16, '#ffffff', { align: 'center', font: 'bold', literal: true });
    cv.target(x, y, w, h, () => { this.consoleOpen = true; this.kick(); }, 'console:open', 12);
}

drawConsoleOverlay(cv) {
    if (!this.consoleOpen) return false;
    const rawLogs = this.hud.getRecentLogs ? this.hud.getRecentLogs() : (this.hud.recentLogs || (this.hud.log && this.hud.log.recent ? this.hud.log.recent() : []));
    const lines = (Array.isArray(rawLogs) ? rawLogs : []).slice(-18);
    cv.roundRect(12, 12, W - 24, H - 24, 14, '#09080df2');
    cv.strokeRoundRect(12, 12, W - 24, H - 24, 14, 1, C.line);
    cv.text('Console (tap anywhere to close)', 28, 38, 18, C.gold, { font: 'bold', literal: true });
    let y = 68;
    for (let i = 0; i < lines.length; i++) {
        cv.text(String(lines[i]).slice(0, 120), 28, y, 13, C.text, { literal: true });
        y += 20;
        if (y > H - 24) break;
    }
    cv.target(12, 12, W - 24, H - 24, () => { this.consoleOpen = false; this.kick(); }, 'console:close', 99);
    return true;
}
"""

assert k_target in s, "k_target not found"
assert r_target in s, "r_target not found"

s = s.replace(k_target, k_add, 1).replace(r_target, r_add, 1)

export_marker = "\nmodule.exports = Page;"
exp_idx = s.rfind(export_marker)
assert exp_idx != -1, "module.exports = Page not found"

class_close_idx = s.rfind("\n}", 0, exp_idx)
assert class_close_idx != -1, "class Page closing brace not found"

s = s[:class_close_idx] + methods + s[class_close_idx:]
p.write_text(s, encoding="utf-8")
print("PATCHED_CLASS_OK")
