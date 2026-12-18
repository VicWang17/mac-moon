-- SPDX-License-Identifier: GPL-2.0-only
-- Copyright (C) 2026 OmniNull — https://github.com/OmniNull/OmniWM

spanIslands = true

local look = require("../lib/look")

-- Wayline horizontal strip. Leave space for the 326 pt music island on the 1512 pt panel.
local function appIcon(item, size)
    local slot = {
        key = item.id, w = size, h = size, hoverScale = 1.10, hoverAnimate = 0.10,
        target = "window " .. item.id, menu = true, preview = true, drag = true,
        help = item.name .. (if item.count > 1 then "  ·  " .. tostring(item.count) else ""),
        ui.icon{ window = item.id, w = size, h = size, placeholder = "app.dashed",
            opacity = if item.hidden == item.count and item.count > 0 then 0.62 else 1 },
    }
    if item.count > 1 then
        slot.onClick = function(ctx) ctx.state.picker = item.id end
        slot.popout = true
    else
        slot.onClick = "window focus " .. item.id
    end
    return ui.stack(slot)
end

-- A number gets a fixed hit area. Only icon slots are elastic.
local function measure(groups, room)
    local n, count = #groups, 0
    for _, g in ipairs(groups) do count += #g.ws.windows end
    local base, slot = 32, 23
    for _, pair in ipairs({{32,23},{30,22},{28,21},{26,20},{24,19}}) do
        base, slot = pair[1], pair[2]
        if n * base + count * slot <= room then break end
    end
    local available = math.max(0, math.floor((room - n * base) / slot))
    -- Give each occupied space an icon before distributing the remaining slots.
    for i = 1, math.min(count, available) do
        local best = nil
        for _, g in ipairs(groups) do
            if g.shown < #g.ws.windows and (not best or g.shown < best.shown
                or (g.shown == best.shown and g.ws.focused)) then best = g end
        end
        if not best then break end
        best.shown += 1
    end
    return base, slot
end

function render(ctx)
    local bar = ctx.data.bar
    local groups = {}
    for _, ws in ipairs(bar.workspaces) do
        if bar.island == "all" or ws.focused == (bar.island == "active") then
            groups[#groups+1] = { ws = ws, shown = 0 }
        end
    end
    --[=[@pixel
    local available = bar.workspacesRoom or 575
    local notched = (bar.style and bar.style.notchWidth or 0) > 0
    local room = if notched or available < 700 then math.max(0, math.min(472, available - 104))
        else math.min(670, available - 14)
    @pixel]=]
    -- The host deducts the hardware notch but not the music controls beside it.
    local available = bar.workspacesRoom or 575
    local notch = (bar.style and bar.style.notchWidth or 0) > 0
    local room = if notch or available < 700 then math.max(0, math.min(476, available - 99))
        else math.min(680, available)
    -- @end-bar@
    local base, slot = measure(groups, room)
    --[=[@pixel
    local strip = { h = 32, gap = 0, scroll = true, fill = "#211F2EED", border = "#98899A75", borderWidth = 1, radius = 7, ui.box{ w = 5, h = 1 } }
    @pixel]=]
    local strip = { h = 34, gap = 0, scroll = true }
    -- @end-bar@
    for i, g in ipairs(groups) do
        local ws, k = g.ws, g.shown
        local occupied = #ws.windows > 0
        local cellWidth = base + k * slot
        --[=[@pixel
        local number = ui.text{ text = ws.name, font = "Moon Arcade", size = 16,
            color = if ws.focused then "#FFD083" elseif occupied then "#ECE1D5" else "#9993AC" }
        @pixel]=]
        local number = ui.text{ text = ws.name, size = if occupied or ws.focused then 14 else 13,
            weight = if ws.focused then "bold" else "semibold", style = "mono",
            color = if ws.focused then "accent" elseif occupied then "foreground" else "mutedForeground/0.78" }
        -- @end-bar@
        local row = { gap = 0, h = 30, ui.stack{ w = if k > 0 then 17 else base, h = 30, number } }
        local overflow = #ws.windows - k
        local focused = nil
        for j, item in ipairs(ws.windows) do
            if item.focused and j > k then focused = item end
        end
        for j = 1, k do
            local item = if j == k and focused then focused else ws.windows[j]
            row[#row+1] = appIcon(item, slot)
        end
        local cell = {
            --[=[@pixel
            key = ws.id, w = cellWidth, h = 30, radius = 4, hover = "foreground/0.07", hoverAnimate = 0.12,
            @pixel]=]
            key = ws.id, w = cellWidth, h = 34, radius = 7, hover = "foreground/0.07", hoverAnimate = 0.12,
            -- @end-bar@
            target = "workspace " .. ws.id, onClick = "switch-workspace " .. ws.id, menu = true, drop = true,
            help = "工作区 " .. ws.name .. (if overflow > 0 then "  ·  另有 " .. tostring(overflow) .. " 个应用" else ""),
            ui.row(row),
        }
        if ws.focused or (bar.drag and table.find(bar.drag.workspaces, ws.id)) then
            cell[#cell+1] = ui.box{ align = "bottom", dy = -1, w = math.max(16, cellWidth - 14),
                --[=[@pixel
                h = 2, radius = 0, fill = "#FFD083" }
                @pixel]=]
                h = 2.5, radius = 1.25, fill = "accent" }
                -- @end-bar@
        end
        if overflow > 0 then
            cell[#cell+1] = ui.box{ align = "trailing", dx = -1, w = 3, h = 3, radius = 1.5, fill = "secondaryForeground" }
        elseif occupied and i < #groups then
            cell[#cell+1] = ui.box{ align = "trailing", w = 1, h = 13, radius = 0.5, fill = "border/0.65" }
        end
        strip[#strip+1] = ui.stack(cell)
    end
    --[=[@pixel
    strip[#strip+1] = ui.box{ w = 5, h = 1 }
    @pixel]=]
    -- @end-bar@
    return ui.row(strip)
end

local function findItem(bar: Bar, id: string): BarItem?
    for _, workspace in ipairs(bar.workspaces) do
        for _, item in ipairs(workspace.windows) do
            if item.id == id then
                return item
            end
        end
    end
    return nil
end

local function hiddenBadge()
    return ui.row{ gap = 4, h = 18, radius = look.radius(9), fill = "error/0.18", border = "error/0.65", borderWidth = 1,
        ui.box{ w = 3, h = 1 },
        look.glyph{ name = "eye.slash.fill", size = 11, weight = "semibold", color = "foreground" },
        look.text{ text = "App hidden", size = 11, weight = "semibold", color = "foreground" },
        ui.box{ w = 3, h = 1 } }
end

function popout(ctx: Context)
    local item = findItem(ctx.data.bar, ctx.state.picker)
    if not item or item.count < 2 then
        return ui.column{}
    end
    local custom = ctx.data.bar.style.textColor ~= nil
    local width = look.panelWidth("workspaces")
    local rows = { scroll = true, gap = 2 }
    for _, window in ipairs(item.windows) do
        local title = window.title ~= "" and window.title or item.name
        local reserved = (window.focused and 22 or 0) + (window.hidden and 130 or 0)
        local row = { w = width, pad = 8, gap = 6, radius = look.radius(7), hover = look.hover,
            look.text{ text = title, color = (window.focused or custom) and "foreground" or "secondaryForeground",
                size = 13, maxWidth = width - 16 - reserved, lines = 255 },
            ui.box{ grow = 1, h = 1 } }
        if look.pickerRow then
            look.pickerRow(row, window, item)
        end
        if window.focused then
            row[#row + 1] = look.glyph{ name = "checkmark.circle.fill", color = "accent" }
        end
        if window.hidden then
            row[#row + 1] = hiddenBadge()
        end
        row.key = window.id
        row.onClick = "window focus " .. window.id
        row.help = window.hidden and "Unhide and focus " .. title or "Focus " .. title
        rows[#rows + 1] = ui.row(row)
    end
    local header = { w = width, gap = 8,
        look.text{ text = item.name, size = 14, weight = "semibold", maxWidth = width - 60 },
        ui.box{ grow = 1, h = 1 },
        look.button("xmark", ui.popout, { help = "Close" }) }
    if look.pickerHeader then
        look.pickerHeader(header, item)
    end
    return look.panel(ctx, { ui.row(header), look.list(rows) })
end
