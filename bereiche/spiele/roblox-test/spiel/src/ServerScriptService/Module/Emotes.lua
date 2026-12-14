--!nonstrict
-- Schnell-Emotes: kleine Sprechblase über dem Kopf. Nur feste Texte (kein Freitext).
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local Emotes = {}
local letzter = {}

function Emotes.start(remote)
	remote.OnServerEvent:Connect(function(player, id)
		if type(id) ~= "string" then
			return
		end
		local text
		for _, e in ipairs(Config.Emotes) do
			if e.id == id then
				text = e.text
			end
		end
		local char = player.Character
		local kopf = char and char:FindFirstChild("Head")
		if not text or not kopf then
			return
		end
		if os.clock() - (letzter[player] or 0) < 2 then
			return
		end
		letzter[player] = os.clock()

		local alt = kopf:FindFirstChild("EmoteBlase")
		if alt then
			alt:Destroy()
		end
		local bg = Instance.new("BillboardGui")
		bg.Name = "EmoteBlase"
		bg.Adornee = kopf
		bg.Size = UDim2.fromOffset(150, 40)
		bg.StudsOffset = Vector3.new(0, 3, 0)
		bg.AlwaysOnTop = true
		bg.Parent = kopf
		local tl = Instance.new("TextLabel")
		tl.Size = UDim2.fromScale(1, 1)
		tl.BackgroundColor3 = Color3.fromRGB(255, 255, 255)
		tl.BackgroundTransparency = 0.1
		tl.TextColor3 = Color3.fromRGB(30, 30, 40)
		tl.Font = Enum.Font.GothamBold
		tl.TextSize = 20
		tl.Text = text
		tl.Parent = bg
		local ecke = Instance.new("UICorner")
		ecke.CornerRadius = UDim.new(0, 12)
		ecke.Parent = tl
		Debris:AddItem(bg, 2.5)
	end)
end

function Emotes.weg(player)
	letzter[player] = nil
end

return Emotes
