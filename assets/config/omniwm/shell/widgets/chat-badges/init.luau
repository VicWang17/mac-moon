-- Wayline / Rosé Pine Moon. The input is the Dock label, never notification text.
local function badge(raw)
    if type(raw) ~= "string" or raw == "" then return "–", false end
    local clean = raw:gsub("０","0"):gsub("１","1"):gsub("２","2"):gsub("３","3"):gsub("４","4"):gsub("５","5")
        :gsub("６","6"):gsub("７","7"):gsub("８","8"):gsub("９","9"):gsub("＋","+"):gsub("[,%s]", "")
    local count = clean:match("(%d+%+?)")
    if not count then return "●", true end
    if count:match("^0+$") then return "0", false end
    return count, true
end

local function item(labels, bundle, key, label)
    local text, pending = badge(labels[key])
    local wide = #text >= 4 and text ~= "–" and text ~= "●"
    local hint = if text == "–" then "无数字角标" elseif text == "●" then "有消息提醒" else text
    return ui.row{
        key = key, h = 32, pad = 4, gap = 4, radius = 8,
        hover = "foreground/0.08",
        onClick = "notifications open " .. bundle, help = label .. " · " .. hint,
        ui.icon{ app = bundle, w = 22, h = 22, placeholder = "message.fill" },
        ui.row{ h = 22,
            ui.box{ w = 5, h = 1 },
            ui.text{ text = text, size = if wide then 12 else 14, style = "mono", weight = "semibold",
                reserve = if wide then text else "00", color = if pending or text == "0" then "yellow" else "secondaryForeground" },
            ui.box{ w = 5, h = 1 },
        },
    }
end

function render(ctx)
    local labels = ctx.data.badges or {}
    return ui.row{ gap = 10,
        item(labels, "com.tencent.xinWeChat", "com.tencent.xinwechat", "微信"),
        item(labels, "com.electron.redcity", "com.electron.redcity", "Hi"),
    }
end
