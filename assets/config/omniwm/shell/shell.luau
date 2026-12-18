return {
    profile = "wayline",
    profiles = {
        wayline = {
            theme = "rose-moon",
            leading = { "apple-menu", "omniwm", "workspaces" },
            center = {},
            priority = { "chat-badges", "workspaces", "clock", "omniwm", "control-center", "battery-details", "apple-menu" },
            trailing = { "chat-badges", "battery-details", "control-center", "clock" },
            workspaceBar = {
                fullWidth = true, height = 40, position = "overlappingMenuBar",
                windowLevel = "floating", reserveLayoutSpace = true, hideEmptyWorkspaces = false,
                showLabels = true, showItemBackgrounds = true, showAccentHighlights = true,
                hideInNativeFullscreen = true, deduplicateAppIcons = true, barFill = "surface",
                --[=[@pixel
                transparentBackground = true, backgroundOpacity = 1,
                @pixel]=]
                transparentBackground = false, backgroundOpacity = 0.78,
                -- @end-bar@
            },
            widgets = {
                workspaces = { indicator = "underline", compact = false, occupiedBackground = false },
                omniwm = { iconColor = "#F6C177" },
                clock = { icon = false, date = false },
                lake = { regions = { "music:main", "power:expanded" } },
            },
            island = {
                root = "lake", displays = "notch", fullscreen = "hide",
                width = 760, height = 360,
                components = {
                    { id = "music", widget = "media" },
                    { id = "power", widget = "battery" },
                },
            },
        },
        lake = {
            theme = "rose-pine",
            island = {
                root = "lake", displays = "notch", fullscreen = "hide",
                width = 760, height = 360,
                components = {
                    { id = "music", widget = "media" },
                    { id = "power", widget = "battery" },
                },
            },
        },
    },
}
