--!nonstrict
-- v1.2: Quick Emotes (Rad + Tasten 1-6), Ticker, Mega Gust, Rival-Chip, Rematch-Abstimmung + Serie + Krone,
-- Round Awards, Freund-Tag, Invite-Knopf; HUD-Korrekturen H1-H4.
-- v1.1: Brace (F), Swap (X), Curveball (C), Checkpoint-Marken, Curveball-Hinweise.
-- Client Sky Race (v1.0-a): Folgekamera und Overview, Kran-Anzeige, HUD (Zeit, Platz, Hoehenbalken, Windleiste, Gust/Anchor),
-- Juice (Staub, Perfect, Gust-Warnung, Einsturz), Ergebnis mit Podest und XP, Lobby mit Profil und Farbwahl.
-- Alle Effekte nur mit Roblox-Grundteilen. Texte Englisch.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local SocialService = game:GetService("SocialService")
local HttpService = game:GetService("HttpService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
if Config.Modus ~= "rennen" then
	return -- Koop-Modus nutzt ClientKoop
end
local Fortschritt = require(Shared:WaitForChild("Fortschritt"))
local Kran = require(Shared:WaitForChild("Kran"))

local R, M = Config.Rennen, Config.Meter
local spieler = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local info = ReplicatedStorage:WaitForChild("RundenInfo")
local kraeneOrdner = Workspace:WaitForChild("Kraene")
local bloeckeOrdner = Workspace:WaitForChild("Bloecke")
local kamera = Workspace.CurrentCamera

local weiss = Color3.fromRGB(255, 255, 255)
local dunkel = Color3.fromRGB(25, 28, 40)
local mint = Color3.fromHex("#A8E6CF")
local gelb = Color3.fromRGB(255, 220, 120)

local function neu(klasse, eigenschaften, parent)
	local o = Instance.new(klasse)
	for k, v in pairs(eigenschaften) do
		o[k] = v
	end
	o.Parent = parent
	return o
end

local function zeit(sek)
	sek = math.max(0, math.ceil(sek))
	return string.format("%d:%02d", sek // 60, sek % 60)
end

local function ordinal(n)
	local s = { "1st", "2nd", "3rd" }
	return s[n] or (tostring(n) .. "th")
end

-- Sound (leer = still) ------------------------------------------------------------------
local soundAn = true
local function ton(name, tempo, laut)
	if not soundAn then
		return
	end
	local id = Config.Sounds[name]
	if id and id ~= "" then
		local s = neu("Sound", { SoundId = id, Volume = (Config.SoundLautstaerke or 0.5) * (laut or 1), PlaybackSpeed = tempo or 1 }, Workspace)
		s:Play()
		Debris:AddItem(s, 5)
	end
end

-- Zugriff auf Tuerme -----------------------------------------------------------------------
local function teilVon(slot)
	return slot and kraeneOrdner:FindFirstChild("Kran_" .. slot) or nil
end
local function meinSlot()
	return spieler:GetAttribute("Slot")
end
local function phase()
	return info:GetAttribute("Phase") or "Warten"
end
local function aktivTeile()
	local liste = {}
	for _, t in ipairs(kraeneOrdner:GetChildren()) do
		if t:GetAttribute("Aktiv") == true then
			table.insert(liste, t)
		end
	end
	table.sort(liste, function(a, b)
		return a:GetAttribute("Slot") < b:GetAttribute("Slot")
	end)
	return liste
end
-- Rahmen des Turms: Mitte, Tangente (Kamera-rechts), nach innen (zur Kamera)
local function rahmen(teil)
	local tx, tz = teil:GetAttribute("TX") or 1, teil:GetAttribute("TZ") or 0
	local mitte = Vector3.new(teil:GetAttribute("CX") or 0, 0, teil:GetAttribute("CZ") or 0)
	return mitte, Vector3.new(tx, 0, tz), Vector3.new(-tz, 0, tx)
end

-- Oberflaeche ----------------------------------------------------------------------------------
local screen = neu("ScreenGui", { Name = "HUD", ResetOnSpawn = false, IgnoreGuiInset = false }, spieler:WaitForChild("PlayerGui"))
local wurzel = neu("Frame", { Name = "Wurzel", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, screen)
local skala = neu("UIScale", { Scale = 1 }, wurzel)
local function anpassen()
	local v = kamera.ViewportSize
	local s = math.clamp(math.min(v.X / 1100, v.Y / 640), 0.65, 1.2)
	skala.Scale = s
	wurzel.Size = UDim2.fromScale(1 / s, 1 / s)
end
anpassen()
kamera:GetPropertyChangedSignal("ViewportSize"):Connect(anpassen)

local function karte(groesse, pos, parent, transp)
	local f = neu("Frame", { Size = groesse, Position = pos, BackgroundColor3 = dunkel, BackgroundTransparency = transp or 0.3, BorderSizePixel = 0 }, parent or wurzel)
	neu("UICorner", { CornerRadius = UDim.new(0, 10) }, f)
	return f
end
local function text(parent, groesse, pos, schrift, textSize, farbe, inhalt)
	return neu("TextLabel", {
		Size = groesse,
		Position = pos,
		BackgroundTransparency = 1,
		TextColor3 = farbe or weiss,
		Font = schrift or Enum.Font.GothamBold,
		TextSize = textSize or 16,
		Text = inhalt or "",
		TextWrapped = true,
	}, parent)
end
local function knopf(groesse, pos, beschriftung, farbe, textSize)
	local b = neu("TextButton", {
		Size = groesse,
		Position = pos,
		BackgroundColor3 = farbe or dunkel,
		TextColor3 = weiss,
		Font = Enum.Font.GothamBold,
		TextSize = textSize or 18,
		Text = beschriftung,
		AutoButtonColor = true,
	}, wurzel)
	neu("UICorner", { CornerRadius = UDim.new(0, 12) }, b)
	return b
end

-- Kopfleiste
local kopf = karte(UDim2.fromOffset(440, 96), UDim2.new(0.5, -220, 0, 6))
local statusLabel = text(kopf, UDim2.new(1, 0, 0, 40), UDim2.fromOffset(0, 2), Enum.Font.GothamBlack, 30)
local infoLabel = text(kopf, UDim2.new(1, 0, 0, 24), UDim2.fromOffset(0, 42), Enum.Font.GothamMedium, 16, Color3.fromRGB(215, 225, 245))
local vorschauLabel = text(kopf, UDim2.new(1, 0, 0, 24), UDim2.fromOffset(0, 68), Enum.Font.GothamBold, 15, gelb)

-- Banner (Event, Gust, Toast)
local banner = neu("TextLabel", {
	Size = UDim2.fromOffset(440, 46),
	Position = UDim2.new(0.5, -220, 0, 108),
	BackgroundColor3 = Color3.fromRGB(200, 60, 50),
	BackgroundTransparency = 0.15,
	TextColor3 = weiss,
	Font = Enum.Font.GothamBlack,
	TextSize = 24,
	Visible = false,
	Text = "",
}, wurzel)
neu("UICorner", { CornerRadius = UDim.new(0, 10) }, banner)
local toast = neu("TextLabel", {
	Size = UDim2.fromOffset(440, 40),
	Position = UDim2.new(0.5, -220, 0, 160),
	BackgroundColor3 = dunkel,
	BackgroundTransparency = 0.25,
	TextColor3 = weiss,
	Font = Enum.Font.GothamMedium,
	TextSize = 16,
	TextWrapped = true,
	Visible = false,
	Text = "",
}, wurzel)
neu("UICorner", { CornerRadius = UDim.new(0, 8) }, toast)
local hinweis = neu("TextLabel", {
	Size = UDim2.fromOffset(440, 58),
	Position = UDim2.new(0.5, -220, 1, -300),
	BackgroundColor3 = dunkel,
	BackgroundTransparency = 0.3,
	TextColor3 = weiss,
	Font = Enum.Font.Gotham,
	TextSize = 14,
	TextWrapped = true,
	Visible = false,
	Text = "Click, tap or press E to drop. Perfect landings charge the wind meter. Full meter: Q gust, R anchor, C curveball. X swaps your next block. F braces when a gust warns you. Keys 1-6: emotes.",
}, wurzel)
neu("UICorner", { CornerRadius = UDim.new(0, 8) }, hinweis)

-- Gust-Warnung (Ring mit Zahl, Pfeilband)
local ring = neu("Frame", {
	Size = UDim2.fromOffset(120, 120),
	Position = UDim2.new(0.5, 236, 0, 100), -- v1.2 (H2): rechts neben Banner und Toast, ueberdeckt keinen Text
	BackgroundColor3 = dunkel,
	BackgroundTransparency = 0.35,
	Visible = false,
}, wurzel)
neu("UICorner", { CornerRadius = UDim.new(1, 0) }, ring)
local ringStrich = neu("UIStroke", { Color = mint, Thickness = 8 }, ring)
local ringZahl = text(ring, UDim2.fromScale(1, 0.62), UDim2.fromScale(0, 0.08), Enum.Font.GothamBlack, 52, mint)
local ringPfeil = text(ring, UDim2.fromScale(1, 0.3), UDim2.fromScale(0, 0.64), Enum.Font.GothamBold, 18, weiss)
local randPfeil = neu("TextLabel", {
	Size = UDim2.fromOffset(150, 70),
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	BackgroundColor3 = Color3.fromRGB(200, 60, 50),
	BackgroundTransparency = 0.25,
	TextColor3 = weiss,
	Font = Enum.Font.GothamBlack,
	TextSize = 30,
	Visible = false,
	Text = "",
}, wurzel)
neu("UICorner", { CornerRadius = UDim.new(0, 10) }, randPfeil)

-- Vignette (4 Raender mit Verlauf)
local vignette = {}
for _, d in ipairs({ { 0, 0, 1, 0.18, 90 }, { 0, 0.82, 1, 0.18, 270 }, { 0, 0, 0.12, 1, 0 }, { 0.88, 0, 0.12, 1, 180 } }) do
	local f = neu("Frame", {
		Position = UDim2.fromScale(d[1], d[2]),
		Size = UDim2.fromScale(d[3], d[4]),
		BackgroundColor3 = Color3.fromRGB(10, 10, 20),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		Active = false,
	}, screen)
	neu("UIGradient", { Rotation = d[5], Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) }) }, f)
	table.insert(vignette, f)
end
local function vignetteSetzen(wert)
	for _, f in ipairs(vignette) do
		f.BackgroundTransparency = 1 - wert
	end
end

-- Hoehenbalken rechts
local balkenRahmen = karte(UDim2.fromOffset(74, 300), UDim2.new(1, -86, 0.5, -170), wurzel, 0.4)
local balkenSpur = neu("Frame", { Size = UDim2.new(0, 8, 1, -44), Position = UDim2.new(0.5, -4, 0, 28), BackgroundColor3 = Color3.fromRGB(90, 100, 130), BorderSizePixel = 0 }, balkenRahmen)
neu("UICorner", { CornerRadius = UDim.new(1, 0) }, balkenSpur)
text(balkenRahmen, UDim2.new(1, 0, 0, 20), UDim2.fromOffset(0, 4), Enum.Font.GothamBold, 11, weiss, "CLOUD LINE")
for _, anteil in ipairs(R.Checkpoints) do
	neu("Frame", { Size = UDim2.fromOffset(16, 2), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 1 - anteil), BackgroundColor3 = gelb, BorderSizePixel = 0 }, balkenSpur)
end
local marker = {} -- slot -> {kreis, label}
local function markerHolen(slot)
	local m = marker[slot]
	if not m then
		local k = neu("Frame", { Size = UDim2.fromOffset(18, 18), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 1), BorderSizePixel = 0 }, balkenSpur)
		neu("UICorner", { CornerRadius = UDim.new(1, 0) }, k)
		local strich = neu("UIStroke", { Color = weiss, Thickness = 0 }, k)
		local l = text(k, UDim2.fromOffset(60, 14), UDim2.fromOffset(-66, 2), Enum.Font.GothamBold, 11, weiss)
		l.TextXAlignment = Enum.TextXAlignment.Right
		m = { kreis = k, strich = strich, label = l }
		marker[slot] = m
	end
	return m
end

-- Windleiste und Knoepfe unten
local meterRahmen = karte(UDim2.fromOffset(380, 24), UDim2.new(0.5, -190, 1, -164), wurzel, 0.35)
local meterFuell = neu("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = mint, BorderSizePixel = 0 }, meterRahmen)
neu("UICorner", { CornerRadius = UDim.new(0, 10) }, meterFuell)
local meterText = text(meterRahmen, UDim2.fromScale(1, 1), UDim2.fromScale(0, 0), Enum.Font.GothamBold, 14, dunkel, "WIND 0%")
meterText.ZIndex = 3
local comboLabel = text(wurzel, UDim2.fromOffset(120, 24), UDim2.new(0.5, 200, 1, -164), Enum.Font.GothamBlack, 20, gelb)
comboLabel.TextXAlignment = Enum.TextXAlignment.Left

-- Knopfreihe unten, 662 breit, mittig: SWAP 100 | GUST 110 | DROP 200 | ANCHOR 110 | CURVE 110 (Abstand 8)
local swapKnopf = knopf(UDim2.fromOffset(100, 66), UDim2.new(0.5, -331, 1, -90), "SWAP (X)", Color3.fromRGB(70, 90, 120), 15)
local gustKnopf = knopf(UDim2.fromOffset(110, 66), UDim2.new(0.5, -223, 1, -90), "GUST (Q)", Color3.fromRGB(70, 90, 120), 16)
local wurfKnopf = knopf(UDim2.fromOffset(200, 66), UDim2.new(0.5, -105, 1, -90), "DROP", Color3.fromRGB(60, 150, 90), 24)
local ankerKnopf = knopf(UDim2.fromOffset(110, 66), UDim2.new(0.5, 103, 1, -90), "ANCHOR (R)", Color3.fromRGB(70, 90, 120), 15)
local curveKnopf = knopf(UDim2.fromOffset(110, 66), UDim2.new(0.5, 221, 1, -90), "CURVE (C)", Color3.fromRGB(70, 90, 120), 16)
-- Brace: nur sichtbar, solange ein Gust auf den eigenen Turm warnt (mittig unter dem Warnring)
local braceKnopf = knopf(UDim2.fromOffset(220, 64), UDim2.new(0.5, -110, 0.5, 20), "BRACE (F)", Color3.fromRGB(200, 120, 40), 26)
braceKnopf.Visible = false
braceKnopf.ZIndex = 6
local wurfBalken = neu("Frame", { Size = UDim2.new(0, 0, 0, 6), Position = UDim2.new(0, 0, 1, -6), BackgroundColor3 = weiss, BackgroundTransparency = 0.3, BorderSizePixel = 0 }, wurfKnopf)

local viewKnopf = knopf(UDim2.fromOffset(112, 34), UDim2.new(1, -124, 1, -52), "Overview (Tab)", dunkel, 12)
viewKnopf.BackgroundTransparency = 0.25
local soundKnopf = knopf(UDim2.fromOffset(112, 34), UDim2.new(1, -124, 1, -92), "Sound: on", dunkel, 13)
soundKnopf.BackgroundTransparency = 0.25
soundKnopf.Activated:Connect(function()
	soundAn = not soundAn
	soundKnopf.Text = soundAn and "Sound: on" or "Sound: off"
end)

-- v1.2: Invite (nur Roblox-Einladungsfenster, ohne Belohnung, alles in pcall) --------------------------------
local darfEinladen = false
if Config.Einladen and Config.Einladen.Aktiv then
	task.spawn(function()
		local ok, res = pcall(function()
			return SocialService:CanSendGameInviteAsync(spieler)
		end)
		darfEinladen = ok and res == true
	end)
end
local function einladen()
	pcall(function()
		SocialService:PromptGameInvite(spieler)
	end)
end

-- v1.2: Quick Emotes (6 feste Texte, Taste 1-6 oder Rad) ------------------------------------------------------
local emoteKnopf = knopf(UDim2.fromOffset(100, 40), UDim2.new(0, 12, 1, -92), "EMOTE", Color3.fromRGB(70, 90, 120), 14)
emoteKnopf.Visible = false
local emoteRad = neu("Frame", { Size = UDim2.fromOffset(280, 280), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0, 150, 1, -250), BackgroundTransparency = 1, Visible = false, ZIndex = 8 }, wurzel)
local letzteEmoteOs = -100
local function emoteSenden(id)
	local ph = phase()
	if not meinSlot() or (ph ~= "Bau" and ph ~= "Ende") then
		return
	end
	if os.clock() - letzteEmoteOs < M.EmoteCooldown then
		return
	end
	letzteEmoteOs = os.clock()
	emoteRad.Visible = false
	remotes.Emote:FireServer(id)
	ton("emote")
end
for i, e in ipairs(Config.QuickEmotes) do
	local w = math.rad(-90 + (i - 1) * 60)
	local b = neu("TextButton", {
		Size = UDim2.fromOffset(78, 78),
		Position = UDim2.fromOffset(140 + 98 * math.cos(w) - 39, 140 + 98 * math.sin(w) - 39),
		BackgroundColor3 = Color3.fromRGB(70, 90, 120),
		TextColor3 = weiss,
		Font = Enum.Font.GothamBlack,
		TextSize = 14,
		Text = e.text,
		ZIndex = 9,
	}, emoteRad)
	neu("UICorner", { CornerRadius = UDim.new(1, 0) }, b)
	neu("UIStroke", { Color = weiss, Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, b)
	b.Activated:Connect(function()
		emoteSenden(e.id)
	end)
end
emoteKnopf.Activated:Connect(function()
	emoteRad.Visible = not emoteRad.Visible
	ton("ui_klick")
end)

-- Ticker (1 Zeile ueber dem Rennbalken) und Rival-Chip
local tickerLabel = neu("TextLabel", {
	AnchorPoint = Vector2.new(1, 1),
	Size = UDim2.fromOffset(280, 24),
	Position = UDim2.new(1, -12, 0.5, -176),
	BackgroundColor3 = dunkel,
	BackgroundTransparency = 0.2,
	TextColor3 = weiss,
	Font = Enum.Font.GothamBold,
	TextScaled = true,
	TextWrapped = false,
	Visible = false,
	Text = "",
}, wurzel)
neu("UICorner", { CornerRadius = UDim.new(0, 8) }, tickerLabel)
neu("UITextSizeConstraint", { MaxTextSize = 15, MinTextSize = 9 }, tickerLabel)
local tickerBis = 0
local function tickerZeigen(txt)
	tickerLabel.Text = txt
	tickerBis = os.clock() + M.TickerDauer
end
local rivalChip = neu("TextButton", {
	Size = UDim2.fromOffset(230, 22),
	Position = UDim2.new(0.5, -115, 1, -134),
	BackgroundColor3 = dunkel,
	TextColor3 = weiss,
	Font = Enum.Font.GothamBold,
	TextSize = 13,
	TextStrokeTransparency = 0.2,
	Text = "",
	Visible = false,
}, wurzel)
neu("UICorner", { CornerRadius = UDim.new(0, 8) }, rivalChip)
neu("UIStroke", { Color = weiss, Thickness = 1.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, rivalChip)

-- Zielwahl (Chips) ueber der Windleiste
local chipLeiste = neu("Frame", { Size = UDim2.fromOffset(560, 30), Position = UDim2.new(0.5, -280, 1, -198), BackgroundTransparency = 1 }, wurzel)
neu("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 5) }, chipLeiste)
local zielSlot = nil -- nil = Fuehrender
local chipSchluessel = ""

local function chipsAufbauen()
	local eigen = meinSlot()
	local schluessel = tostring(zielSlot)
	local teile = {}
	for _, t in ipairs(aktivTeile()) do
		if t:GetAttribute("Slot") ~= eigen then
			table.insert(teile, t)
			schluessel ..= "|" .. t:GetAttribute("Slot") .. (t:GetAttribute("Besitzer") or "")
		end
	end
	if schluessel == chipSchluessel then
		return
	end
	chipSchluessel = schluessel
	for _, c in ipairs(chipLeiste:GetChildren()) do
		if c:IsA("TextButton") then
			c:Destroy()
		end
	end
	local function chip(beschr, farbe, slot)
		-- v1.2 (H1): "Leader"-Chip mit festem dunklen Hintergrund und schwarzem Textrand, Auswahlrahmen nur als Border
		local b = neu("TextButton", {
			Size = UDim2.fromOffset(slot == nil and 70 or 66, 28),
			BackgroundColor3 = (slot == nil) and dunkel or farbe,
			BackgroundTransparency = (slot == nil) and 0.1 or 0,
			TextColor3 = (slot == nil) and weiss or dunkel,
			Font = Enum.Font.GothamBold,
			TextSize = 12,
			Text = beschr,
			TextTruncate = Enum.TextTruncate.AtEnd,
		}, chipLeiste)
		neu("UICorner", { CornerRadius = UDim.new(0, 8) }, b)
		if slot == nil then
			neu("UIStroke", { Color = Color3.fromRGB(0, 0, 0), Thickness = 1.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual }, b)
		end
		neu("UIStroke", { Color = weiss, Thickness = (zielSlot == slot) and 3 or 0, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, b)
		b.Activated:Connect(function()
			zielSlot = slot
			chipSchluessel = ""
			ton("ui_klick")
		end)
	end
	chip("Leader", Color3.fromRGB(90, 100, 130), nil)
	for _, t in ipairs(teile) do
		local n = t:GetAttribute("Besitzer") or "?"
		n = string.gsub(n, " %(bot%)", "")
		chip(n, t:GetAttribute("BlockFarbe") or weiss, t:GetAttribute("Slot"))
	end
end

rivalChip.Activated:Connect(function()
	local t = teilVon(meinSlot())
	local rs = t and t:GetAttribute("RivalSlot") or 0
	if rs > 0 then
		zielSlot = rs
		chipSchluessel = ""
		ton("ui_klick")
	end
end)

-- Toast
local toastZaehler = 0
remotes.Nachricht.OnClientEvent:Connect(function(txt, art)
	toastZaehler += 1
	local mein = toastZaehler
	toast.Text = txt
	toast.BackgroundColor3 = (art == "gut" and Color3.fromRGB(40, 130, 70)) or (art == "schlecht" and Color3.fromRGB(150, 50, 50)) or dunkel
	toast.Visible = true
	task.delay(4.5, function()
		if toastZaehler == mein then
			toast.Visible = false
		end
	end)
end)

-- Lobby-Karte (Profil, Farbwahl)
local lobbyKarte = karte(UDim2.fromOffset(330, 378), UDim2.new(0, 14, 0.5, -170), wurzel, 0.25)
local lobbyTitel = text(lobbyKarte, UDim2.new(1, -20, 0, 26), UDim2.fromOffset(10, 8), Enum.Font.GothamBlack, 20, mint, "Your profile")
local lobbyLevel = text(lobbyKarte, UDim2.new(1, -20, 0, 24), UDim2.fromOffset(10, 36), Enum.Font.GothamBold, 17)
local xpRahmen = neu("Frame", { Size = UDim2.new(1, -20, 0, 14), Position = UDim2.fromOffset(10, 64), BackgroundColor3 = Color3.fromRGB(70, 78, 105), BorderSizePixel = 0 }, lobbyKarte)
neu("UICorner", { CornerRadius = UDim.new(1, 0) }, xpRahmen)
local xpFuell = neu("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = mint, BorderSizePixel = 0 }, xpRahmen)
neu("UICorner", { CornerRadius = UDim.new(1, 0) }, xpFuell)
local lobbyXp = text(lobbyKarte, UDim2.new(1, -20, 0, 18), UDim2.fromOffset(10, 82), Enum.Font.Gotham, 13, Color3.fromRGB(210, 220, 240))
local lobbyNaechste = text(lobbyKarte, UDim2.new(1, -20, 0, 20), UDim2.fromOffset(10, 102), Enum.Font.GothamMedium, 13, gelb)
local lobbyRekorde = text(lobbyKarte, UDim2.new(1, -20, 0, 54), UDim2.fromOffset(10, 124), Enum.Font.Gotham, 13)
lobbyRekorde.TextXAlignment = Enum.TextXAlignment.Left
lobbyRekorde.TextYAlignment = Enum.TextYAlignment.Top
text(lobbyKarte, UDim2.new(1, -20, 0, 20), UDim2.fromOffset(10, 184), Enum.Font.GothamBold, 14, weiss, "Tower color")
local farbReihe = neu("Frame", { Size = UDim2.new(1, -20, 0, 100), Position = UDim2.fromOffset(10, 206), BackgroundTransparency = 1 }, lobbyKarte)
neu("UIGridLayout", { CellSize = UDim2.fromOffset(66, 44), CellPadding = UDim2.fromOffset(6, 6) }, farbReihe)
local farbKnoepfe = {}
for _, e in ipairs(Fortschritt.Freischaltungen) do
	local b = neu("TextButton", {
		BackgroundColor3 = e.farbe,
		TextColor3 = dunkel,
		Font = Enum.Font.GothamBold,
		TextSize = 11,
		Text = e.name,
	}, farbReihe)
	neu("UICorner", { CornerRadius = UDim.new(0, 8) }, b)
	local strich = neu("UIStroke", { Color = weiss, Thickness = 0 }, b)
	b.Activated:Connect(function()
		remotes.FarbeWaehlen:FireServer(e.id)
		ton("ui_klick")
	end)
	farbKnoepfe[e.id] = { knopf = b, strich = strich, eintrag = e }
end

local einladeKnopfLobby = neu("TextButton", {
	Size = UDim2.new(1, -20, 0, 34),
	Position = UDim2.fromOffset(10, 330),
	BackgroundColor3 = Color3.fromRGB(70, 90, 120),
	TextColor3 = weiss,
	Font = Enum.Font.GothamBold,
	TextSize = 15,
	Text = "Invite friends",
	Visible = false,
}, lobbyKarte)
neu("UICorner", { CornerRadius = UDim.new(0, 10) }, einladeKnopfLobby)
einladeKnopfLobby.Activated:Connect(einladen)
local serieLobby = text(wurzel, UDim2.fromOffset(330, 36), UDim2.new(0, 14, 0.5, 216), Enum.Font.GothamBold, 14, mint)
serieLobby.TextXAlignment = Enum.TextXAlignment.Left
serieLobby.Visible = false

local function profilAktualisieren()
	local level = spieler:GetAttribute("Level") or 1
	lobbyLevel.Text = string.format("Level %d  -  %s", level, spieler:GetAttribute("Titel") or "Rookie Stacker")
	local im, noetig = spieler:GetAttribute("XpImLevel") or 0, spieler:GetAttribute("XpNoetig") or 0
	xpFuell.Size = UDim2.fromScale(noetig > 0 and math.clamp(im / noetig, 0, 1) or 1, 1)
	lobbyXp.Text = noetig > 0 and string.format("%d / %d XP to level %d", im, noetig, level + 1) or "Max level reached"
	local n = Fortschritt.naechste(level)
	lobbyNaechste.Text = n and string.format("Level %d unlocks: %s color", n.level, n.name) or "Everything unlocked"
	local zt = spieler:GetAttribute("RekZeit") or 0
	lobbyRekorde.Text = string.format(
		"Best height: %.0f\nBest combo: x%d    Best perfects: %d\nFastest Cloud Line: %s    Wins: %d",
		spieler:GetAttribute("RekHoehe") or 0,
		spieler:GetAttribute("RekCombo") or 0,
		spieler:GetAttribute("RekPerfekt") or 0,
		zt > 0 and string.format("%.1f s", zt) or "-",
		spieler:GetAttribute("Siege") or 0
	)
	local gewaehlt = spieler:GetAttribute("Gewaehlt")
	for id, f in pairs(farbKnoepfe) do
		local frei = level >= f.eintrag.level
		f.knopf.BackgroundTransparency = frei and 0 or 0.65
		f.knopf.Active = frei
		f.knopf.Text = frei and f.eintrag.name or ("Lv " .. f.eintrag.level)
		f.strich.Thickness = (id == gewaehlt) and 3 or 0
	end
end
for _, n in ipairs({ "Level", "Xp", "XpImLevel", "XpNoetig", "Titel", "Gewaehlt", "RekHoehe", "RekCombo", "RekPerfekt", "RekZeit", "Siege" }) do
	spieler:GetAttributeChangedSignal(n):Connect(profilAktualisieren)
end
profilAktualisieren()

-- Ergebnis-Overlay -------------------------------------------------------------------------------
local function esc(t)
	return (string.gsub(string.gsub(string.gsub(tostring(t), "&", "&amp;"), "<", "&lt;"), ">", "&gt;"))
end
local ergRahmen = karte(UDim2.fromOffset(600, 0), UDim2.fromScale(0.5, 0.5), wurzel, 0.15)
ergRahmen.AnchorPoint = Vector2.new(0.5, 0.5)
ergRahmen.AutomaticSize = Enum.AutomaticSize.Y
ergRahmen.Visible = false
neu("UIListLayout", { Padding = UDim.new(0, 4), HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, ergRahmen)
neu("UIPadding", { PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 8) }, ergRahmen)
local function ergZeile(ordnung, hoehe, schrift, groesse, farbe)
	local l = text(ergRahmen, UDim2.new(1, -40, 0, hoehe), UDim2.new(), schrift, groesse, farbe)
	l.LayoutOrder = ordnung
	return l
end
local ergTitel = ergZeile(1, 30, Enum.Font.GothamBlack, 26, mint)
ergTitel.Text = "RACE RESULTS"
local podiumRahmen = neu("Frame", { Size = UDim2.new(1, -40, 0, 116), BackgroundTransparency = 1, LayoutOrder = 2 }, ergRahmen)
local ergListe = ergZeile(3, 16, Enum.Font.Gotham, 13)
ergListe.TextXAlignment = Enum.TextXAlignment.Left
ergListe.TextYAlignment = Enum.TextYAlignment.Top
local ergXp = ergZeile(4, 20, Enum.Font.GothamBold, 16, gelb)
local ergXpRahmen = neu("Frame", { Size = UDim2.new(1, -40, 0, 12), BackgroundColor3 = Color3.fromRGB(70, 78, 105), BorderSizePixel = 0, LayoutOrder = 5 }, ergRahmen)
neu("UICorner", { CornerRadius = UDim.new(1, 0) }, ergXpRahmen)
local ergXpFuell = neu("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = mint, BorderSizePixel = 0 }, ergXpRahmen)
neu("UICorner", { CornerRadius = UDim.new(1, 0) }, ergXpFuell)
local ergLevel = ergZeile(6, 18, Enum.Font.GothamBold, 15)
local ergRekord = ergZeile(7, 18, Enum.Font.GothamBold, 14, Color3.fromRGB(255, 140, 120))
-- v1.2: Round Awards, Serie, Rematch-Abstimmung, Invite
local awardsLabel = ergZeile(8, 0, Enum.Font.Gotham, 14)
awardsLabel.AutomaticSize = Enum.AutomaticSize.Y
awardsLabel.RichText = true
awardsLabel.TextXAlignment = Enum.TextXAlignment.Left
awardsLabel.TextYAlignment = Enum.TextYAlignment.Top
local serieLabel = ergZeile(9, 18, Enum.Font.GothamBold, 14, mint)
local voteReihe = neu("Frame", { Size = UDim2.new(1, -40, 0, 40), BackgroundTransparency = 1, LayoutOrder = 10 }, ergRahmen)
local function voteKnopf(x, beschr, farbe)
	local b = neu("TextButton", {
		Size = UDim2.new(0.5, -4, 1, 0),
		Position = UDim2.new(x, x == 0 and 0 or 4, 0, 0),
		BackgroundColor3 = farbe,
		TextColor3 = weiss,
		Font = Enum.Font.GothamBold,
		TextSize = 15,
		Text = beschr,
	}, voteReihe)
	neu("UICorner", { CornerRadius = UDim.new(0, 10) }, b)
	local st = neu("UIStroke", { Color = weiss, Thickness = 0, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, b)
	return b, st
end
local sameKnopf, sameStrich = voteKnopf(0, "Rematch (same blocks)", Color3.fromRGB(60, 150, 90))
local newKnopf, newStrich = voteKnopf(0.5, "New blocks", Color3.fromRGB(70, 110, 160))
local voteInfo = ergZeile(11, 16, Enum.Font.GothamMedium, 13, Color3.fromRGB(215, 225, 245))
local einladeKnopfErg = neu("TextButton", {
	Size = UDim2.fromOffset(170, 28),
	BackgroundColor3 = Color3.fromRGB(70, 90, 120),
	TextColor3 = weiss,
	Font = Enum.Font.GothamBold,
	TextSize = 14,
	Text = "Invite friends",
	LayoutOrder = 12,
	Visible = false,
}, ergRahmen)
neu("UICorner", { CornerRadius = UDim.new(0, 10) }, einladeKnopfErg)
einladeKnopfErg.Activated:Connect(einladen)

local konfettiLaeuft = false
local function konfetti(zentrum, farbe)
	if konfettiLaeuft then
		return
	end
	konfettiLaeuft = true
	local rng = Random.new()
	local ordner = neu("Folder", { Name = "Konfetti" }, Workspace)
	Debris:AddItem(ordner, 5)
	local farben = { farbe, weiss, mint, gelb, Color3.fromRGB(240, 120, 160) }
	for _ = 1, 36 do
		local p = neu("Part", {
			Anchored = true,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			CastShadow = false,
			Size = Vector3.new(0.8, 0.12, 0.5),
			Color = farben[rng:NextInteger(1, #farben)],
			Material = Enum.Material.Neon,
			CFrame = CFrame.new(zentrum + Vector3.new(rng:NextNumber(-6, 6), rng:NextNumber(0, 6), rng:NextNumber(-6, 6))) * CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0),
		}, ordner)
		TweenService:Create(p, TweenInfo.new(rng:NextNumber(2, 3.4), Enum.EasingStyle.Quad), {
			Position = p.Position + Vector3.new(rng:NextNumber(-8, 8), -rng:NextNumber(18, 30), rng:NextNumber(-8, 8)),
			Orientation = Vector3.new(rng:NextNumber(0, 360), rng:NextNumber(0, 360), rng:NextNumber(0, 360)),
			Transparency = 1,
		}):Play()
	end
	task.delay(4, function()
		konfettiLaeuft = false
	end)
end

local meineStimme = nil
local function serieText()
	local roh = info:GetAttribute("Serie")
	if type(roh) ~= "string" or roh == "" then
		return ""
	end
	local ok, liste = pcall(function()
		return HttpService:JSONDecode(roh)
	end)
	if not ok or type(liste) ~= "table" or #liste == 0 then
		return ""
	end
	local mein = "u" .. spieler.UserId
	local teile = {}
	for _, e in ipairs(liste) do
		table.insert(teile, string.format("%s %d", e.k == mein and "You" or tostring(e.n), tonumber(e.s) or 0))
	end
	return "Series: " .. table.concat(teile, " - ")
end

local function ergebnisZusatz(erg)
	meineStimme = nil
	local zeilen = {}
	for _, a in ipairs(erg.awards or {}) do
		table.insert(zeilen, string.format('<font color="#FFDC78"><b>%s</b></font>  %s  <font color="#C8D2E6">(%s)</font>', esc(a.titel), esc(a.name), esc(a.detail)))
	end
	awardsLabel.Text = table.concat(zeilen, "\n")
	awardsLabel.Visible = #zeilen > 0
	ergLevel.Visible = ergLevel.Text ~= ""
	ergRekord.Visible = ergRekord.Text ~= ""
	ergXp.Visible = ergXp.Text ~= ""
	serieLabel.Text = serieText()
	serieLabel.Visible = serieLabel.Text ~= ""
	if #zeilen > 0 then
		ton("award")
	end
end

local function stimmeAbgeben(wahl)
	meineStimme = wahl
	remotes.Rematch:FireServer(wahl)
	ton("rematch")
end
sameKnopf.Activated:Connect(function()
	stimmeAbgeben("same")
end)
newKnopf.Activated:Connect(function()
	stimmeAbgeben("new")
end)

local function abstimmungAnzeigen(jetzt)
	sameKnopf.Text = string.format("Rematch (same blocks)  %d", info:GetAttribute("RematchSame") or 0)
	newKnopf.Text = string.format("New blocks  %d", info:GetAttribute("RematchNew") or 0)
	sameStrich.Thickness = meineStimme == "same" and 3 or 0
	newStrich.Thickness = meineStimme == "new" and 3 or 0
	local entscheid = info:GetAttribute("RematchEntscheid") or ""
	local bis = info:GetAttribute("RematchBis") or 0
	if entscheid ~= "" then
		local startIn = math.max(0, math.ceil((info:GetAttribute("RematchStart") or 0) - jetzt))
		voteInfo.Text = (entscheid == "same" and "Rematch with the same blocks" or "Next race with new blocks") .. string.format(" - starting in %d", startIn)
	elseif bis > jetzt then
		voteInfo.Text = string.format("Vote ends in %d s - the majority decides", math.ceil(bis - jetzt))
	else
		voteInfo.Text = "Next race soon ..."
	end
end
info:GetAttributeChangedSignal("Serie"):Connect(function()
	if ergRahmen.Visible then
		serieLabel.Text = serieText()
		serieLabel.Visible = serieLabel.Text ~= ""
	end
end)

local letzterLevelGespielt = 0
remotes.Ergebnis.OnClientEvent:Connect(function(erg)
	for _, c in ipairs(podiumRahmen:GetChildren()) do
		c:Destroy()
	end
	local liste = erg.liste or {}
	-- Podest: Reihenfolge 2, 1, 3
	local hoehen = { [1] = 112, [2] = 92, [3] = 76 }
	local positionen = { [2] = 0, [1] = 1, [3] = 2 }
	for platz = 1, math.min(3, #liste) do
		local e = liste[platz]
		local breite = 170
		local saeule = neu("Frame", {
			Size = UDim2.fromOffset(breite, hoehen[platz]),
			AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, positionen[platz] * (breite + 10) + 10, 1, 0),
			BackgroundColor3 = e.farbe,
			BorderSizePixel = 0,
		}, podiumRahmen)
		neu("UICorner", { CornerRadius = UDim.new(0, 8) }, saeule)
		text(saeule, UDim2.new(1, 0, 0, 26), UDim2.fromOffset(0, 4), Enum.Font.GothamBlack, 22, dunkel, ordinal(platz))
		text(saeule, UDim2.new(1, -8, 0, 34), UDim2.fromOffset(4, 28), Enum.Font.GothamBold, 13, dunkel, e.name)
		text(saeule, UDim2.new(1, 0, 0, 18), UDim2.new(0, 0, 1, -20), Enum.Font.GothamMedium, 13, dunkel, string.format("%.0f studs", e.hoehe))
	end
	local zeilen = {}
	for _, e in ipairs(liste) do
		table.insert(zeilen, string.format("%s  %s   %.0f studs   %d perfects   best combo x%d%s", ordinal(e.platz), e.name, e.hoehe, e.perfects, e.combo, e.zeit and string.format("   Cloud Line %.1f s", e.zeit) or ""))
	end
	ergListe.Text = table.concat(zeilen, "\n")
	ergListe.Size = UDim2.new(1, -40, 0, 16 * #zeilen)

	if erg.zuschauer then
		ergXp.Text = "You were watching this round."
		ergXpFuell.Size = UDim2.fromScale(0, 1)
		ergLevel.Text = ""
		ergRekord.Text = ""
	else
		local p = erg.posten
		ergXp.Text = string.format("+%d XP  (join %d, height %d, perfects %d, place %d)", erg.xp, p.teilnahme, p.hoehe, p.perfects, p.platz)
		local res = erg.res
		if res then
			local vorher = res.levelVorher
			local nachher = res.levelNachher
			ergXpFuell.Size = UDim2.fromScale(0, 1)
			local ziel = res.xpNoetig > 0 and math.clamp(res.xpImLevel / res.xpNoetig, 0, 1) or 1
			TweenService:Create(ergXpFuell, TweenInfo.new(1.2, Enum.EasingStyle.Quad), { Size = UDim2.fromScale(ziel, 1) }):Play()
			if nachher > vorher then
				ergLevel.Text = string.format("LEVEL UP!  Level %d  -  %s", nachher, Fortschritt.titelFuerLevel(nachher))
				ergLevel.TextColor3 = gelb
				if #erg.neu > 0 then
					ergLevel.Text ..= "   New: " .. table.concat(erg.neu, ", ")
				end
				if nachher ~= letzterLevelGespielt then
					letzterLevelGespielt = nachher
					task.delay(1.2, function()
						ton("levelup")
					end)
				end
			else
				ergLevel.Text = string.format("Level %d  -  %s", nachher, Fortschritt.titelFuerLevel(nachher))
				ergLevel.TextColor3 = weiss
			end
			ergRekord.Text = #res.rekorde > 0 and ("New record! " .. table.concat(res.rekorde, ", ")) or ""
		end
		if erg.platz == 1 then
			ton("sieg")
		else
			ton("niederlage")
		end
	end
	ergRahmen.Visible = true
	ergebnisZusatz(erg)
	ton("podest")
	local sieger = liste[1]
	if sieger then
		local t = teilVon(sieger.slot)
		if t then
			local mitte = rahmen(t)
			konfetti(mitte + Vector3.new(0, (t:GetAttribute("TurmHoehe") or 0) + 14, 0), sieger.farbe)
		end
	end
end)

-- Eingabe ------------------------------------------------------------------------------------------
local letzterWurfOs = -100
local function werfen()
	if phase() ~= "Bau" or not meinSlot() then
		return
	end
	if os.clock() - letzterWurfOs < Config.WurfPause then
		return
	end
	letzterWurfOs = os.clock()
	remotes.Wurf:FireServer(Workspace:GetServerTimeNow())
	ton("wurf", 1, 0.8)
end
local function gustSenden()
	if phase() == "Bau" and meinSlot() then
		remotes.Aktion:FireServer("gust", zielSlot)
	end
end
local function ankerNutzen()
	if phase() == "Bau" and meinSlot() then
		remotes.Aktion:FireServer("anchor")
	end
end
local function curveSenden()
	if phase() == "Bau" and meinSlot() then
		remotes.Aktion:FireServer("curveball", zielSlot)
	end
end
local function tauschen()
	if phase() == "Bau" and meinSlot() then
		remotes.Aktion:FireServer("swap")
	end
end
local touchGeraet = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
local function bracen()
	if phase() == "Bau" and meinSlot() then
		remotes.Aktion:FireServer("brace", Workspace:GetServerTimeNow(), touchGeraet)
	end
end
local overview = false
local function overviewUmschalten()
	overview = not overview
	viewKnopf.Text = overview and "Follow tower (Tab)" or "Overview (Tab)"
	ton("ui_klick")
end
wurfKnopf.Activated:Connect(werfen)
gustKnopf.Activated:Connect(gustSenden)
ankerKnopf.Activated:Connect(ankerNutzen)
curveKnopf.Activated:Connect(curveSenden)
swapKnopf.Activated:Connect(tauschen)
braceKnopf.Activated:Connect(bracen)
viewKnopf.Activated:Connect(overviewUmschalten)
local EMOTE_TASTEN = {
	[Enum.KeyCode.One] = 1,
	[Enum.KeyCode.Two] = 2,
	[Enum.KeyCode.Three] = 3,
	[Enum.KeyCode.Four] = 4,
	[Enum.KeyCode.Five] = 5,
	[Enum.KeyCode.Six] = 6,
}
UserInputService.InputBegan:Connect(function(eingabe, verarbeitet)
	if verarbeitet then
		return
	end
	local k = eingabe.KeyCode
	if eingabe.UserInputType == Enum.UserInputType.MouseButton1 or k == Enum.KeyCode.E or k == Enum.KeyCode.Space then
		werfen()
	elseif k == Enum.KeyCode.Q then
		gustSenden()
	elseif k == Enum.KeyCode.R then
		ankerNutzen()
	elseif k == Enum.KeyCode.C then
		curveSenden()
	elseif k == Enum.KeyCode.X then
		tauschen()
	elseif k == Enum.KeyCode.F then
		bracen()
	elseif k == Enum.KeyCode.Tab then
		overviewUmschalten()
	elseif EMOTE_TASTEN[k] and Config.QuickEmotes[EMOTE_TASTEN[k]] then
		emoteSenden(Config.QuickEmotes[EMOTE_TASTEN[k]].id)
	end
end)
UserInputService.TouchTapInWorld:Connect(function(_p, vonUI)
	if not vonUI then
		werfen()
	end
end)

-- Kran-Anzeige ----------------------------------------------------------------------------------------
local lokal = neu("Folder", { Name = "KraeneLokal" }, Workspace)
local visuals = {}
local FORM_ROT = {}
local freundIds = {} -- UserIds von Freunden im Server (vom Server gemeldet)

local function stueck(name, groesse, farbe, material)
	return neu("Part", {
		Name = name,
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Size = groesse,
		Color = farbe,
		Material = material or Enum.Material.SmoothPlastic,
		Transparency = 1,
	}, lokal)
end

local function baueVisual(teil)
	local v = { teil = teil, y = nil }
	v.balken = stueck("Balken", Vector3.new(2 * Config.Kran.Amplitude + 6, 0.5, 0.5), Color3.fromRGB(230, 160, 50))
	v.wagen = stueck("Wagen", Vector3.new(3, 1, 3), Color3.fromRGB(230, 150, 40))
	v.vorschau = stueck("Vorschau", Vector3.new(3, 3, 3), Color3.fromRGB(200, 200, 200), Enum.Material.Plastic)
	v.zielstrahl = stueck("Zielstrahl", Vector3.new(0.15, 10, 0.15), weiss, Enum.Material.Neon)
	local bg = neu("BillboardGui", { Size = UDim2.fromOffset(170, 42), StudsOffset = Vector3.new(0, 3.2, 0), MaxDistance = 400, Adornee = v.wagen, AlwaysOnTop = true }, v.wagen)
	v.name = text(bg, UDim2.new(1, 0, 0, 24), UDim2.fromOffset(0, 0), Enum.Font.GothamBold, 16)
	v.name.TextStrokeTransparency = 0.3
	v.titel = text(bg, UDim2.new(1, 0, 0, 16), UDim2.fromOffset(0, 24), Enum.Font.Gotham, 12, Color3.fromRGB(225, 232, 245))
	v.titel.TextStrokeTransparency = 0.5
	-- Schutzsymbol (Anchor) und Immunitaet
	v.status = text(bg, UDim2.new(1, 0, 0, 16), UDim2.fromOffset(0, -16), Enum.Font.GothamBold, 12, mint)
	v.status.TextStrokeTransparency = 0.4
	-- v1.2: Emote-Banner, Krone (Serien-Meister), Freund-Tag
	v.emote = text(bg, UDim2.new(1, 0, 0, 28), UDim2.fromOffset(0, -50), Enum.Font.GothamBlack, 20, weiss)
	v.emote.BackgroundColor3 = dunkel
	v.emote.BackgroundTransparency = 0.3
	v.emote.TextStrokeTransparency = 0.2
	v.emote.Visible = false
	neu("UICorner", { CornerRadius = UDim.new(0, 8) }, v.emote)
	v.krone = text(bg, UDim2.new(1, 0, 0, 18), UDim2.fromOffset(0, -70), Enum.Font.GothamBlack, 15, Color3.fromRGB(255, 215, 0), "CROWN")
	v.krone.TextStrokeTransparency = 0.2
	v.krone.Visible = false
	v.freund = text(bg, UDim2.new(1, 0, 0, 14), UDim2.fromOffset(0, 40), Enum.Font.GothamBold, 12, Color3.fromRGB(255, 130, 170), "<3 Friend")
	v.freund.TextStrokeTransparency = 0.4
	v.freund.Visible = false
	v.formZuletzt = ""
	visuals[teil] = v
end
for _, t in ipairs(kraeneOrdner:GetChildren()) do
	baueVisual(t)
end
kraeneOrdner.ChildAdded:Connect(baueVisual)

local function parseVorschau(s)
	local erste = string.match(s or "", "^([^,]+)")
	if not erste then
		return nil, 0
	end
	local f, d = string.match(erste, "^(%w+):(%d+)$")
	return f, tonumber(d) or 0
end

local function kraeneBewegen(dt)
	local t = Workspace:GetServerTimeNow()
	local meins = meinSlot()
	local bau = phase() == "Bau"
	for teil, v in pairs(visuals) do
		local aktiv = teil:GetAttribute("Aktiv") == true
		v.wagen.Transparency = aktiv and 0 or 1
		v.balken.Transparency = aktiv and 0.2 or 1
		v.name.Parent.Enabled = aktiv
		local istMeins = aktiv and teil:GetAttribute("Slot") == meins
		local farbe = teil:GetAttribute("BlockFarbe") or weiss
		local formName = nil
		local rotDeg = 0
		if aktiv then
			formName, rotDeg = parseVorschau(teil:GetAttribute("Vorschau"))
		end
		local form = formName and Config.Formen[formName]
		v.vorschau.Transparency = (aktiv and form and bau) and 0.12 or 1
		v.zielstrahl.Transparency = (istMeins and bau) and 0.45 or 1
		if aktiv then
			local mitte, tang = rahmen(teil)
			local ziel = teil:GetAttribute("Hoehe") or 20
			v.y = v.y and (v.y + (ziel - v.y) * (1 - math.exp(-5 * dt))) or ziel
			local pos = Kran.positionBogen(mitte.X, mitte.Z, tang.X, tang.Z, v.y, teil:GetAttribute("Amp") or 8, teil:GetAttribute("Speed") or 1.5, teil:GetAttribute("Phase") or 0, t)
			local rot = CFrame.fromMatrix(Vector3.zero, tang, Vector3.yAxis, tang:Cross(Vector3.yAxis))
			v.wagen.CFrame = CFrame.new(pos) * rot
			v.wagen.Color = farbe
			v.balken.CFrame = CFrame.new(mitte.X, v.y + 0.8, mitte.Z) * rot
			local nm = istMeins and "You" or (teil:GetAttribute("Besitzer") or "")
			if v.name.Text ~= nm then
				v.name.Text = nm
			end
			v.name.TextColor3 = farbe
			local tt = teil:GetAttribute("Titel") or ""
			if v.titel.Text ~= tt then
				v.titel.Text = tt
			end
			v.emote.Visible = (teil:GetAttribute("EmoteBis") or 0) > t
			if v.emote.Visible then
				v.emote.Text = teil:GetAttribute("EmoteText") or ""
				v.emote.TextColor3 = farbe
			end
			v.krone.Visible = teil:GetAttribute("Krone") == true
			v.freund.Visible = (not istMeins) and freundIds[teil:GetAttribute("UserId") or 0] == true
			local st = ""
			if (teil:GetAttribute("AnchorBis") or 0) > t then
				st = "ANCHORED"
			elseif (teil:GetAttribute("WarnBis") or 0) > t then
				st = "GUST INCOMING"
			elseif (teil:GetAttribute("ImmunBis") or 0) > t then
				st = "protected"
			end
			if v.status.Text ~= st then
				v.status.Text = st
			end
			if form and bau then
				if v.formZuletzt ~= formName then
					v.formZuletzt = formName
					v.vorschau.Size = form.groesse
				end
				v.vorschau.Color = farbe
				v.vorschau.CFrame = CFrame.new(pos - Vector3.new(0, 0.5 + form.groesse.Y / 2 + 0.2, 0)) * rot * CFrame.Angles(0, math.rad(rotDeg), 0)
			end
			if istMeins then
				local spitzeY = Config.Karte.PlattformOben + (teil:GetAttribute("TurmHoehe") or 0)
				local laenge = math.max(1, pos.Y - spitzeY)
				v.zielstrahl.Size = Vector3.new(0.15, laenge, 0.15)
				v.zielstrahl.CFrame = CFrame.new(pos.X, spitzeY + laenge / 2, pos.Z)
			end
		else
			v.y = nil
		end
	end
	local anteil = math.clamp((os.clock() - letzterWurfOs) / Config.WurfPause, 0, 1)
	wurfBalken.Size = UDim2.new(anteil, 0, 0, 6)
end

-- Kamera ---------------------------------------------------------------------------------------------------
local camY = 12
local camCF = nil
local fovPunch = 0
local ruckelBis, ruckelStaerke = 0, 0
local einsturzBis = 0
local overviewBlend = 0
local OVERVIEW_CF = CFrame.lookAt(Vector3.new(0, 82, 64), Vector3.new(0, 30, -44))
local fotoFinish = false
local megaSichtBis = 0 -- Kamera weitet auf, solange die Mega Gust laeuft
local kameraZiel

local function kameraAktualisieren(dt)
	kamera.CameraType = Enum.CameraType.Scriptable
	local ph = phase()
	local slot = meinSlot()
	local teil = teilVon(slot)
	local wunschOverview = overview or ph == "Warten" or ph == "Ende" or not teil or fotoFinish or os.clock() < megaSichtBis
	overviewBlend += ((wunschOverview and 1 or 0) - overviewBlend) * (1 - math.exp(-3.5 * dt))

	local cf = OVERVIEW_CF
	local fov = 72
	if teil then
		local mitte, tang, innen = rahmen(teil)
		local h = teil:GetAttribute("TurmHoehe") or 0
		camY += ((math.max(8, h + 6)) - camY) * (1 - math.exp(-3 * dt))
		local d = R.KameraAbstand
		local zoomEin = 0
		if os.clock() < einsturzBis then
			zoomEin = math.clamp((einsturzBis - os.clock()), 0, 1)
			d *= (1 - 0.3 * zoomEin)
		end
		local posFolge = mitte + innen * d + Vector3.new(0, camY + 5, 0)
		local blick = mitte + Vector3.new(0, camY - 1, 0)
		local folge = CFrame.lookAt(posFolge, blick)
		cf = folge:Lerp(OVERVIEW_CF, overviewBlend)
		fov = R.FOV + 2 * overviewBlend - 12 * zoomEin
	end
	kameraZiel = cf
	camCF = camCF and camCF:Lerp(cf, 1 - math.exp(-9 * dt)) or cf
	local shake = Vector3.zero
	if os.clock() < ruckelBis then
		local a = ruckelStaerke * ((ruckelBis - os.clock()) / 0.12)
		shake = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * a
	end
	kamera.CFrame = camCF * CFrame.new(shake)
	fovPunch += (0 - fovPunch) * (1 - math.exp(-9 * dt))
	kamera.FieldOfView = fov + fovPunch
end

-- Einsturz-Look (lokal: Entsaettigung und Vignette)
local farbEffekt = neu("ColorCorrectionEffect", { Name = "SkyRaceGrading", Saturation = 0, Brightness = 0, Contrast = 0 }, Lighting)
local function einsturzLook()
	einsturzBis = os.clock() + 1
	TweenService:Create(farbEffekt, TweenInfo.new(0.15), { Saturation = -0.75, Brightness = -0.08 }):Play()
	vignetteSetzen(0.85)
	task.delay(1, function()
		TweenService:Create(farbEffekt, TweenInfo.new(0.6), { Saturation = 0, Brightness = 0 }):Play()
		for i = 1, 10 do
			vignetteSetzen(0.85 * (1 - i / 10))
			task.wait(0.05)
		end
		vignetteSetzen(0)
	end)
end

-- Effekte ---------------------------------------------------------------------------------------------------
local function ringWelle(position, farbe)
	local p = neu("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.3, 3, 3),
		CFrame = CFrame.new(position) * CFrame.Angles(0, 0, math.pi / 2),
		Color = farbe,
		Material = Enum.Material.Neon,
		Transparency = 0.2,
	}, Workspace)
	TweenService:Create(p, TweenInfo.new(0.55, Enum.EasingStyle.Quad), { Size = Vector3.new(0.3, 13, 13), Transparency = 1 }):Play()
	Debris:AddItem(p, 0.7)
end

local staubZaehler = 0
local function staub(position, anzahl)
	if staubZaehler > 24 then
		return
	end
	for _ = 1, anzahl do
		staubZaehler += 1
		local p = neu("Part", {
			Anchored = true,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			CastShadow = false,
			Shape = Enum.PartType.Ball,
			Size = Vector3.new(0.9, 0.9, 0.9),
			Color = Color3.fromRGB(245, 247, 252),
			Material = Enum.Material.SmoothPlastic,
			Transparency = 0.35,
			Position = position + Vector3.new(math.random() * 2 - 1, 0, math.random() * 2 - 1) * 1.6,
		}, Workspace)
		TweenService:Create(p, TweenInfo.new(0.5, Enum.EasingStyle.Quad), {
			Size = Vector3.new(2.6, 2.6, 2.6),
			Transparency = 1,
			Position = p.Position + Vector3.new((math.random() - 0.5) * 3, 1.4, (math.random() - 0.5) * 3),
		}):Play()
		Debris:AddItem(p, 0.6)
		task.delay(0.6, function()
			staubZaehler = math.max(0, staubZaehler - 1)
		end)
	end
end

local function schwebText(part, inhalt, farbe)
	if not part or not part.Parent then
		return
	end
	local bg = neu("BillboardGui", { Size = UDim2.fromOffset(220, 50), StudsOffset = Vector3.new(0, 5, 0), AlwaysOnTop = true, MaxDistance = 300, Adornee = part }, part)
	local l = text(bg, UDim2.fromScale(1, 1), UDim2.fromScale(0, 0), Enum.Font.GothamBlack, 30, farbe, inhalt)
	l.TextStrokeTransparency = 0.2
	TweenService:Create(bg, TweenInfo.new(0.9, Enum.EasingStyle.Quad), { StudsOffset = Vector3.new(0, 9, 0) }):Play()
	TweenService:Create(l, TweenInfo.new(0.9), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
	Debris:AddItem(bg, 1)
end

local function gustFlug(vonTeil, zuTeil)
	if not vonTeil or not zuTeil then
		return
	end
	local function spitze(t)
		local m = rahmen(t)
		return m + Vector3.new(0, 1 + (t:GetAttribute("TurmHoehe") or 0) + 3, 0)
	end
	local p = neu("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Shape = Enum.PartType.Ball,
		Size = Vector3.new(2, 2, 2),
		Color = mint,
		Material = Enum.Material.Neon,
		Position = spitze(vonTeil),
	}, Workspace)
	local a0 = neu("Attachment", { Position = Vector3.new(0, 0.9, 0) }, p)
	local a1 = neu("Attachment", { Position = Vector3.new(0, -0.9, 0) }, p)
	neu("Trail", {
		Attachment0 = a0,
		Attachment1 = a1,
		Lifetime = 0.6,
		Color = ColorSequence.new(mint),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) }),
		LightEmission = 1,
	}, p)
	local ziel = spitze(zuTeil)
	TweenService:Create(p, TweenInfo.new(0.9, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), { Position = ziel }):Play()
	Debris:AddItem(p, 1.6)
end

remotes.Ereignis.OnClientEvent:Connect(function(art, a, b, c)
	local eigen = meinSlot()
	if art == "perfect" then
		local slot, stufe, part = a, b, c
		local t = teilVon(slot)
		local farbe = t and t:GetAttribute("BlockFarbe") or weiss
		schwebText(part, stufe >= 2 and ("PERFECT x" .. stufe) or "PERFECT!", farbe)
		if part and part.Parent then
			ringWelle(part.Position, farbe)
		end
		if slot == eigen then
			fovPunch = 3
			ton("combo_ping", 1 + 0.1 * (stufe - 1))
			ton("perfekt", 1 + 0.05 * (stufe - 1))
		end
	elseif art == "gust" then
		gustFlug(teilVon(a), teilVon(b))
		if a == eigen then
			ton("gust_senden")
		elseif b == eigen then
			ton("gust_warnung")
		end
	elseif art == "anchor" then
		if a == eigen then
			ton("anchor")
		end
	elseif art == "einsturz" then
		if a == eigen then
			einsturzLook()
			ton("einsturz", 0.5)
		end
	elseif art == "ladung" then
		if a == eigen then
			ton("meilenstein", 1.2)
		end
	elseif art == "ziel" then
		local t = teilVon(a)
		if t then
			local m = rahmen(t)
			konfetti(m + Vector3.new(0, 60, 0), t:GetAttribute("BlockFarbe") or weiss)
		end
	elseif art == "brace" then
		-- a = Slot des Verteidigers, b = "perfekt" | "halb"
		local t = teilVon(a)
		if t then
			local m = rahmen(t)
			ringWelle(m + Vector3.new(0, 1 + (t:GetAttribute("TurmHoehe") or 0) + 3, 0), b == "perfekt" and gelb or mint)
		end
		if b == "perfekt" then
			ton("reflect")
			if a == eigen then
				fovPunch = 6
			end
		else
			ton("brace")
		end
	elseif art == "curve" then
		-- a = Sender, b = Ziel
		if b == eigen then
			ton("curveball")
		end
	elseif art == "swap" then
		if a == eigen then
			ton("swap")
		end
	elseif art == "checkpoint" then
		local t = teilVon(a)
		if t then
			local m = rahmen(t)
			local hoehe = R.Ziel * (R.Checkpoints[b] or 0.5)
			ringWelle(m + Vector3.new(0, Config.Karte.PlattformOben + hoehe, 0), t:GetAttribute("BlockFarbe") or weiss)
		end
		if a == eigen then
			fovPunch = 4
		end
		ton("checkpoint")
	elseif art == "rush" then
		ton("countdown_start", 1.3)
	elseif art == "breeze_warnung" then
		ton("boe_kommt")
	elseif art == "ticker" then
		if type(a) == "string" then
			tickerZeigen(string.sub(a, 1, 80))
		end
	elseif art == "freund" then
		-- a = UserId, b = Name, c = Freund ist gerade beigetreten
		if type(a) == "number" then
			freundIds[a] = true
			if c == true then
				tickerZeigen("Your friend " .. tostring(b) .. " joined!")
			end
		end
	elseif art == "mega_warnung" then
		ton("mega_warnung")
		fovPunch = 4
	elseif art == "mega" then
		ton("mega")
		ruckelBis = os.clock() + 0.4
		ruckelStaerke = 0.35
	end
end)

-- Landungen, Wackeln --------------------------------------------------------------------------------------
local letzteLandung = 0
local function blockBeobachten(block)
	if not block:IsA("BasePart") then
		return
	end
	local fertig = false
	block.Touched:Connect(function()
		if fertig then
			return
		end
		local tempo = block.AssemblyLinearVelocity.Magnitude
		if tempo < Config.LandungMinTempo then
			return
		end
		fertig = true
		local slot = block:GetAttribute("Slot")
		local meins = slot == meinSlot()
		local unten = block.Position - Vector3.new(0, block.Size.Y / 2, 0)
		staub(unten, meins and 4 or (tempo > 30 and 2 or 1))
		if meins then
			ruckelBis = os.clock() + 0.12
			ruckelStaerke = math.clamp(tempo / 160, 0.05, 0.4)
			-- kurzer Aufheller des Blocks (lokal)
			local alt = block.Color
			block.Color = alt:Lerp(weiss, 0.6)
			task.delay(0.1, function()
				if block.Parent then
					block.Color = alt
				end
			end)
		end
		local jetzt = os.clock()
		if meins or jetzt - letzteLandung > Config.LandungMinAbstand then
			letzteLandung = jetzt
			local h = math.clamp(((teilVon(slot) and teilVon(slot):GetAttribute("TurmHoehe")) or 0) / R.Ziel, 0, 1)
			ton("landung", 0.9 + 0.4 * h, math.clamp(tempo / 60, 0.3, 1) * (meins and 1 or 0.4))
		end
	end)
end
bloeckeOrdner.ChildAdded:Connect(blockBeobachten)
for _, b in ipairs(bloeckeOrdner:GetChildren()) do
	blockBeobachten(b)
end

local wackelHighlight = nil
local wackelSound = nil
local function wackelnPruefen()
	local slot = meinSlot()
	local hoechster, hoehe = nil, -math.huge
	if slot and phase() == "Bau" then
		for _, b in ipairs(bloeckeOrdner:GetChildren()) do
			if b:IsA("BasePart") and b:GetAttribute("Slot") == slot and b.Position.Y > hoehe and b.Position.Y < 400 then
				hoehe = b.Position.Y
				hoechster = b
			end
		end
	end
	local tempo = hoechster and hoechster.AssemblyLinearVelocity.Magnitude or 0
	if hoechster and tempo > 2.5 and not hoechster.Anchored then
		if not wackelHighlight then
			wackelHighlight = neu("Highlight", { FillColor = Color3.fromRGB(255, 70, 60), FillTransparency = 0.5, OutlineColor = Color3.fromRGB(255, 120, 100) }, Workspace)
		end
		wackelHighlight.Adornee = hoechster
	elseif wackelHighlight then
		wackelHighlight.Adornee = nil
	end
	local id = Config.Sounds.wackeln
	if id and id ~= "" then
		if tempo > 1.5 and soundAn then
			if not wackelSound then
				wackelSound = neu("Sound", { SoundId = id, Looped = true, Volume = 0 }, Workspace)
				wackelSound:Play()
			end
			wackelSound.Volume = (Config.SoundLautstaerke or 0.5) * math.clamp(tempo / 8, 0.2, 1)
		elseif wackelSound then
			wackelSound:Destroy()
			wackelSound = nil
		end
	end
end

-- HUD-Aktualisierung -----------------------------------------------------------------------------------------
local letztePhase = ""
local letzteSekunde = nil
local letzterTick = 0
local hinweisBis = 0

local function hudAktualisieren()
	local ph = phase()
	local jetzt = Workspace:GetServerTimeNow()
	local slot = meinSlot()
	local teil = teilVon(slot)
	local bau = ph == "Bau"
	local ende = info:GetAttribute("EndeZeit") or jetzt
	local rest = ende - jetzt

	-- Photo Finish: letzte 10 s (Kamera weitet auf)
	fotoFinish = bau and rest <= 10 and rest > 0
	if fotoFinish then
		local s = math.ceil(rest)
		if s ~= letzteSekunde then
			letzteSekunde = s
			ton("finish_tick", 1 + (10 - s) * 0.03)
		end
	else
		letzteSekunde = nil
	end

	-- Sichtbarkeiten
	local imSpiel = bau and slot ~= nil
	wurfKnopf.Visible = imSpiel
	gustKnopf.Visible = imSpiel
	ankerKnopf.Visible = imSpiel
	curveKnopf.Visible = imSpiel
	swapKnopf.Visible = imSpiel
	meterRahmen.Visible = imSpiel
	comboLabel.Visible = imSpiel
	chipLeiste.Visible = imSpiel and teil ~= nil and teil:GetAttribute("Ladung") == true
	balkenRahmen.Visible = bau or ph == "Ende"
	lobbyKarte.Visible = ph == "Warten" or ph == "Countdown"
	if ph == "Warten" or ph == "Countdown" or bau then
		ergRahmen.Visible = false
	end
	-- v1.2: Emote-Knopf, Serie in der Lobby, Invite, Ticker, Abstimmung
	local emoteMoeglich = slot ~= nil and (bau or ph == "Ende")
	emoteKnopf.Visible = emoteMoeglich
	if not emoteMoeglich then
		emoteRad.Visible = false
	end
	local emRest = M.EmoteCooldown - (os.clock() - letzteEmoteOs)
	emoteKnopf.Text = emRest > 0 and string.format("EMOTE %ds", math.ceil(emRest)) or "EMOTE"
	einladeKnopfLobby.Visible = darfEinladen
	einladeKnopfErg.Visible = darfEinladen and ergRahmen.Visible
	local serieTxt = serieText()
	serieLobby.Text = serieTxt
	serieLobby.Visible = (ph == "Warten" or ph == "Countdown") and serieTxt ~= ""
	tickerLabel.Visible = os.clock() < tickerBis
	if ph == "Ende" and ergRahmen.Visible then
		abstimmungAnzeigen(jetzt)
	end

	-- Statuszeile
	local s1, s2, s3 = "", "", ""
	if ph == "Warten" then
		local bis = info:GetAttribute("WarteBis") or 0
		if bis > 0 then
			s1 = string.format("Race starts in %d", math.max(0, math.ceil(bis - jetzt)))
			s2 = "Pick your tower color on the left"
		else
			s1 = "Waiting for players ..."
			s2 = "Bots fill the empty towers"
		end
	elseif ph == "Countdown" then
		s1 = string.format("Get ready: %d", math.max(0, math.ceil(rest)))
		s2 = (info:GetAttribute("FolgeArt") == "same") and "Rematch: same blocks as last race!" or string.format("First to the Cloud Line (%d studs) wins", R.Ziel)
	elseif bau then
		local platz = teil and teil:GetAttribute("Platz") or 0
		local gesamt = info:GetAttribute("Tuerme") or 0
		s1 = zeit(rest) .. ((slot and platz > 0) and ("    " .. ordinal(platz) .. "/" .. gesamt) or "")
		if teil then
			s2 = string.format("Height %.0f / %d    Perfects %d", teil:GetAttribute("TurmHoehe") or 0, R.Ziel, teil:GetAttribute("Perfects") or 0)
			local namen = {}
			local curveNr = teil:GetAttribute("CurveNr") or 0
			local curveVon = string.gsub(teil:GetAttribute("CurveVon") or "", " %(bot%)", "")
			local idxF = 0
			for f in string.gmatch(teil:GetAttribute("Vorschau") or "", "([^,:]+):%d+") do
				idxF += 1
				local nm = (Config.Formen[f] and Config.Formen[f].name) or f
				if idxF == curveNr then
					nm = nm .. "! (from " .. curveVon .. ")"
				end
				table.insert(namen, nm)
			end
			s3 = "Next: " .. table.concat(namen, "  >  ")
		else
			s2 = "Spectating, you join the next race"
		end
		if (info:GetAttribute("Rush") == true) then
			s1 ..= "  RUSH"
		end
	else
		s1 = "Race over"
		s2 = "Next race soon ..."
	end
	statusLabel.Text = s1
	infoLabel.Text = s2
	vorschauLabel.Text = s3
	statusLabel.TextColor3 = fotoFinish and Color3.fromRGB(255, 130, 110) or weiss

	-- Hinweis nach Rundenstart
	if ph ~= letztePhase then
		if bau and letztePhase == "Countdown" then
			ton("countdown_start")
			hinweisBis = os.clock() + 28
			camY = 12
		elseif ph == "Countdown" then
			overview = false
			viewKnopf.Text = "Overview (Tab)"
		end
		letztePhase = ph
	end
	hinweis.Visible = bau and slot ~= nil and os.clock() < hinweisBis and not braceKnopf.Visible

	-- Countdown-Pieper
	if ph == "Countdown" then
		local r = math.max(0, math.ceil(rest))
		if r ~= letzterTick and r >= 1 and r <= 3 then
			ton("countdown")
		end
		letzterTick = r
	else
		letzterTick = 0
	end

	-- Windleiste, Gust/Anchor
	local bannerAn = false
	if teil then
		local leiste = teil:GetAttribute("Leiste") or 0
		local ladung = teil:GetAttribute("Ladung") == true
		meterFuell.Size = UDim2.fromScale(math.clamp(leiste / M.Voll, 0, 1), 1)
		meterText.Text = ladung and "WIND READY!  Q gust  R anchor  C curveball" or string.format("WIND %d%%", leiste)
		meterFuell.BackgroundColor3 = ladung and Color3.fromRGB(255, 240, 150) or mint
		local combo = teil:GetAttribute("Combo") or 0
		comboLabel.Text = combo >= 2 and ("COMBO x" .. math.min(combo, M.ComboMax)) or ""
		local blink = ladung and (0.5 + 0.5 * math.sin(os.clock() * 8)) or 0
		gustKnopf.BackgroundColor3 = ladung and Color3.fromRGB(70, 90, 120):Lerp(mint, 0.4 + 0.6 * blink) or Color3.fromRGB(60, 66, 85)
		ankerKnopf.BackgroundColor3 = ladung and Color3.fromRGB(70, 90, 120):Lerp(Color3.fromRGB(140, 190, 255), 0.4 + 0.6 * blink) or Color3.fromRGB(60, 66, 85)
		curveKnopf.BackgroundColor3 = ladung and Color3.fromRGB(70, 90, 120):Lerp(Color3.fromRGB(255, 170, 90), 0.4 + 0.6 * blink) or Color3.fromRGB(60, 66, 85)
		gustKnopf.TextColor3 = ladung and dunkel or Color3.fromRGB(170, 175, 190)
		ankerKnopf.TextColor3 = gustKnopf.TextColor3
		curveKnopf.TextColor3 = gustKnopf.TextColor3
		-- Swap-Cooldown
		local swapRest = (teil:GetAttribute("SwapBis") or 0) - jetzt
		if swapRest > 0 then
			swapKnopf.Text = string.format("SWAP %ds", math.ceil(swapRest))
			swapKnopf.BackgroundColor3 = Color3.fromRGB(60, 66, 85)
			swapKnopf.TextColor3 = Color3.fromRGB(170, 175, 190)
		else
			swapKnopf.Text = "SWAP (X)"
			swapKnopf.BackgroundColor3 = Color3.fromRGB(70, 110, 140)
			swapKnopf.TextColor3 = weiss
		end
		if ladung then
			chipsAufbauen()
		end
		local rs = teil:GetAttribute("RivalSlot") or 0
		local rt = rs > 0 and teilVon(rs) or nil
		if imSpiel and rt then
			rivalChip.Visible = true
			rivalChip.Text = "Revenge: " .. (teil:GetAttribute("RivalName") or "?")
			rivalChip.BackgroundColor3 = rt:GetAttribute("BlockFarbe") or dunkel
		else
			rivalChip.Visible = false
		end
		-- Gust-Warnung am eigenen Turm
		local warn = teil:GetAttribute("WarnBis") or 0
		local gustEnde = teil:GetAttribute("GustBis") or 0
		local winkel = teil:GetAttribute("GustWinkel") or 0
		local von = teil:GetAttribute("GustVon") or ""
		braceKnopf.Visible = false
		local mega = teil:GetAttribute("GustMega") == true
		if mega then
			megaSichtBis = os.clock() + 3
		end
		if bau and jetzt < warn then
			local n = math.ceil(warn - jetzt)
			-- Brace-Knopf nur waehrend der Vorwarnung; leuchtet im Fenster der letzten 0,6 s
			braceKnopf.Visible = true
			local braceRest = (teil:GetAttribute("BraceBis") or 0) - jetzt
			if braceRest > 0 then
				braceKnopf.Text = string.format("BRACE %ds", math.ceil(braceRest))
				braceKnopf.BackgroundColor3 = Color3.fromRGB(80, 80, 90)
			else
				local fenster = M.BraceFenster * (touchGeraet and M.BraceTouch or 1)
				local imFenster = (warn - jetzt) <= fenster
				braceKnopf.Text = imFenster and "BRACE NOW! (F)" or "BRACE (F)"
				braceKnopf.BackgroundColor3 = imFenster and Color3.fromRGB(255, 190, 60) or Color3.fromRGB(200, 120, 40)
			end
			ring.Visible = true
			ringZahl.Text = tostring(n)
			ringPfeil.Text = mega and "MEGA" or "GUST"
			ringStrich.Color = mega and gelb or mint
			ringStrich.Transparency = 0.5 - 0.5 * math.sin(os.clock() * 10)
			bannerAn = true
			banner.BackgroundColor3 = mega and Color3.fromRGB(170, 40, 120) or Color3.fromRGB(200, 60, 50)
			if mega then
				banner.Text = string.format("MEGA GUST on every tower in %d", n)
			else
				banner.Text = string.format("GUST from %s in %d", (string.gsub(von, " %(bot%)", "")), n)
			end
			-- Richtung relativ zur Kamera
			local dir = Vector3.new(math.cos(winkel), 0, math.sin(winkel))
			local rechts = kamera.CFrame.RightVector
			local vor = Vector3.new(kamera.CFrame.LookVector.X, 0, kamera.CFrame.LookVector.Z)
			local dx = dir:Dot(rechts)
			local dz = vor.Magnitude > 0.01 and dir:Dot(vor.Unit) or 0
			if math.abs(dx) >= math.abs(dz) then
				randPfeil.Text = dx > 0 and "WIND  >>>" or "<<<  WIND"
				randPfeil.Position = UDim2.fromScale(dx > 0 and 0.88 or 0.12, 0.5)
			else
				-- v1.2 (H3): neben dem Brace-Knopf statt am unteren/oberen Rand (kein Ueberlappen mit DROP-Reihe/Banner)
				randPfeil.Text = dz > 0 and "WIND ^^^" or "WIND vvv"
				randPfeil.Position = UDim2.new(0.5, 205, 0.5, 52)
			end
			randPfeil.Visible = true
		elseif bau and jetzt < (teil:GetAttribute("CurveWarnBis") or 0) then
			-- Curveball-Warnung (kein Gust aktiv)
			local n = math.ceil((teil:GetAttribute("CurveWarnBis") or 0) - jetzt)
			ring.Visible = false
			randPfeil.Visible = false
			bannerAn = true
			banner.BackgroundColor3 = Color3.fromRGB(190, 110, 30)
			local art = teil:GetAttribute("CurveArt") == "schwer" and "Heavy" or "Wedge"
			banner.Text = string.format("CURVEBALL from %s in %d: %s next", (string.gsub(teil:GetAttribute("CurveWarnVon") or "", " %(bot%)", "")), n, art)
		elseif bau and jetzt < gustEnde then
			ring.Visible = false
			randPfeil.Visible = false
			bannerAn = true
			banner.BackgroundColor3 = mega and Color3.fromRGB(170, 40, 120) or Color3.fromRGB(220, 90, 50)
			banner.Text = mega and "MEGA GUST!  Hold on!" or "GUST!  Hold on!"
			ruckelBis = os.clock() + 0.12
			ruckelStaerke = mega and 0.3 or 0.12
		else
			ring.Visible = false
			randPfeil.Visible = false
		end
	else
		ring.Visible = false
		randPfeil.Visible = false
		chipLeiste.Visible = false
		braceKnopf.Visible = false
		rivalChip.Visible = false
	end

	-- Event-Banner (Breeze), nur wenn kein eigener Gust angezeigt wird
	local ev = info:GetAttribute("EventName") or ""
	local evStart = info:GetAttribute("EventStart") or 0
	local evEnde = info:GetAttribute("EventEnde") or 0
	if bau and ev ~= "" and not bannerAn then
		bannerAn = true
		banner.BackgroundColor3 = Color3.fromRGB(60, 140, 190)
		if jetzt < evStart then
			banner.Text = string.format("%s in %d", string.upper(ev), math.max(0, math.ceil(evStart - jetzt)))
		elseif jetzt < evEnde then
			banner.Text = string.upper(ev) .. "!  Light wind on all towers"
		end
	end
	banner.Visible = bannerAn

	-- Hoehenbalken: Marker je Turm
	local ziel = math.max(1, info:GetAttribute("Ziel") or R.Ziel)
	local aktive = {}
	local ordnung = {}
	for _, t in ipairs(aktivTeile()) do
		local sl = t:GetAttribute("Slot")
		aktive[sl] = true
		local m = markerHolen(sl)
		local h = t:GetAttribute("TurmHoehe") or 0
		m.kreis.Visible = true
		m.kreis.BackgroundColor3 = t:GetAttribute("BlockFarbe") or weiss
		m.kreis.Position = UDim2.fromScale(0.5, 1 - math.clamp(h / ziel, 0, 1))
		local eigen = sl == slot
		local gr = (eigen and 24 or 18) + ((fotoFinish and eigen) and 4 * math.sin(os.clock() * 8) or 0)
		m.kreis.Size = UDim2.fromOffset(gr, gr)
		m.strich.Thickness = eigen and 3 or 0
		m.kreis.ZIndex = eigen and 5 or 2
		local nm = string.gsub(t:GetAttribute("Besitzer") or "", " %(bot%)", "")
		m.label.Text = eigen and "You" or string.sub(nm, 1, 8)
		table.insert(ordnung, { m = m, y = (1 - math.clamp(h / ziel, 0, 1)) * (balkenSpur.Size.Y.Offset > 0 and 256 or 256) })
	end
	-- v1.2 (H4): Labels, deren Marken naeher als 18 px liegen, abwechselnd nach unten/oben versetzen (nur Lesbarkeit)
	table.sort(ordnung, function(a, b)
		return a.y < b.y
	end)
	local VERSATZ = { 0, 14, -14, 28, -28, 42, -42, 56 }
	local letzteY, idx = -100, 0
	for _, e in ipairs(ordnung) do
		if e.y - letzteY < 18 then
			idx += 1
		else
			idx = 0
		end
		letzteY = e.y
		e.m.label.Position = UDim2.fromOffset(-66, 2 + (VERSATZ[idx + 1] or 0))
	end
	for sl, m in pairs(marker) do
		if not aktive[sl] then
			m.kreis.Visible = false
		end
	end

	wackelnPruefen()
end

local zaehler = 0
RunService.RenderStepped:Connect(function(dt)
	kraeneBewegen(dt)
	kameraAktualisieren(dt)
	zaehler += dt
	if zaehler >= 0.1 then
		zaehler = 0
		hudAktualisieren()
	end
end)
