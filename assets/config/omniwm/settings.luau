--!strict
-- Rosé Pine Moon. Wayline reserves its own height on both displays.
local gold = { red=0.965, green=0.757, blue=0.467, alpha=1 }
local iris = { red=0.769, green=0.655, blue=0.906, alpha=1 }
local settings: OmniWMSettings = {
    general = {
        defaultLayoutType = "niri", animationsEnabled = true,
        slideWorkspaceSwitches = true, focusBorderFadeIn = true,
        animationSpeed = 1.15, workspaceAutoBackAndForth = true,
    },
    gestures = {
        scrollEnabled = true, fingerCount = 3, trackpadScrollStyle = "momentum",
        workspaceSwipeEnabled = true, workspaceSwipeFingerCount = 4,
        workspaceSwipeAxis = "horizontal", workspaceSwipeSensitivity = 1.0,
    },
    focus = { followsMouse = false, crossesMonitorAtEdge = true },
    gaps = { size = 8, outer = { top = 10, left = 10, right = 10, bottom = 10 }, fullscreenUsesOuterGaps = true },
    niri = { defaultContainerPrimarySpan = 0.65, edgePeekPercent = 3, centerFocusedColumn = "onOverflow" },
    quakeTerminal = {
        enabled = true, provider = "kitty",
        kitty = { opacity = 0.82, autoHide = true, placement = { position = "top", widthPercent = 90, heightPercent = 48 } },
    },
    -- Initial destinations only, so additional windows can stay where opened.
    appRules = {
        { bundleId = "net.kovidgoyal.kitty", assignToWorkspace = "1" },
        { bundleId = "com.openai.codex", assignToWorkspace = "2" },
        { bundleId = "com.google.antigravity", assignToWorkspace = "2" },
        { bundleId = "com.microsoft.VSCode", assignToWorkspace = "2" },
        { bundleId = "com.tinyapp.TablePlus", assignToWorkspace = "2" },
        { bundleId = "", appNameSubstring = "Gemini", assignToWorkspace = "2" },
        { bundleId = "com.tencent.xinWeChat", assignToWorkspace = "3" },
        { bundleId = "com.electron.redcity", assignToWorkspace = "3" },
        { bundleId = "com.netease.163music", assignToWorkspace = "4" },
    },
    dwindle = { singleWindowFit = "fill", defaultSplitRatio = 1, useGlobalGaps = true },
    borders = {
        enabled = true, width = 1.5, color = iris,
        inactiveWindowDimming = { enabled = true, direction = "dark", strength = 0.15 },
        glow = { enabled = true, radius = 5, opacity = 0.24 },
        gradient = { enabled = true, start = gold, ["end"] = iris, direction = "topLeftToBottomRight" },
    },
    workspaceBar = { enabled = true, notificationBadgeRefreshIntervalSeconds = 2, hideEmptyWorkspaces = false, hoverPreviewsEnabled = false, hideInNativeFullscreen = true, windowLevel = "floating" },
    island = { enabled = true },
    statusBar = { enabled = true, showWorkspaceName = true, showIcon = true },
    clipboard = { historyEnabled = false },
    workspaces = {
        {
            id = "@UUID1@",
            layoutType = "default",
            monitorAssignment = {
                type = "main",
            },
            name = "1",
        },
        {
            id = "@UUID2@",
            layoutType = "default",
            monitorAssignment = {
                type = "main",
            },
            name = "2",
        },
        {
            id = "@UUID3@",
            layoutType = "default",
            monitorAssignment = {
                type = "main",
            },
            name = "3",
        },
        {
            id = "@UUID4@",
            layoutType = "default",
            monitorAssignment = {
                type = "main",
            },
            name = "4",
        },
        {
            id = "@UUID5@",
            layoutType = "default",
            monitorAssignment = {
                type = "main",
            },
            name = "5",
        },
        {
            id = "@UUID6@",
            layoutType = "default",
            monitorAssignment = {
                type = "secondary",
            },
            name = "6",
        },
        {
            id = "@UUID7@",
            layoutType = "default",
            monitorAssignment = {
                type = "secondary",
            },
            name = "7",
        },
        {
            id = "@UUID8@",
            layoutType = "default",
            monitorAssignment = {
                type = "main",
            },
            name = "8",
        },
        {
            id = "@UUID9@",
            layoutType = "default",
            monitorAssignment = {
                type = "main",
            },
            name = "9",
        },
    },
}
return settings
