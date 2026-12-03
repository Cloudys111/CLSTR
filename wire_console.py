from pathlib import Path

p = Path("shared/page.js")
s = p.read_text(encoding="utf-8")

ret_target = "        return this.ctx.ui.image('MAIN_GFX', cv);"
hook = "        if (this.drawConsoleOverlay) this.drawConsoleOverlay(cv);\n" + ret_target

assert ret_target in s, "return statement not found"
assert "if (this.drawConsoleOverlay) this.drawConsoleOverlay(cv);" not in s, "hook already present"

s = s.replace(ret_target, hook, 1)
p.write_text(s, encoding="utf-8")
print("HOOKED_RENDER_OK")
