-- SPDX-License-Identifier: GPL-2.0-only
-- Copyright (C) 2026 OmniNull — https://github.com/OmniNull/OmniWM



function render(ctx: Context)
    if not ctx.select("bar", "style", "hidesMenuBar") then
        return ui.box{ w = 0, h = 0 }
    end
    return ui.row{ h = 32, gap = 0, ui.box{ w = 6, h = 1 }, ui.stack{ w = 34, h = 32, fill = "#211F2EED", border = "#98899A75", borderWidth = 1, radius = 7, hover = "foreground/0.10",
        onClick = "menu apple", help = "Apple Menu",
        ui.symbol{ name = "applelogo", size = 17, color = "#F1E3CF" } } }
end
