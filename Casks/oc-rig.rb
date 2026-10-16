cask "oc-rig" do
  version "0.2.27"
  sha256 "9908b9a701d77479b8cdd4466548bc60cf8ea98f3e667bb039c8f82e550b9df2"

  url "https://github.com/toshon-jennings/opencode-rig/releases/download/v#{version}/opencode-desktop-mac-arm64.dmg"
  name "OpenCode Rig"
  desc "OpenCode fork with an integrated terminal and persistent usage dashboard"
  homepage "https://github.com/toshon-jennings/opencode-rig"

  depends_on macos: :monterey

  app "OpenCode Rig.app"

  zap trash: [
    "~/Library/Application Support/ai.opencode.desktop",
    "~/Library/Preferences/ai.opencode.desktop.plist",
    "~/Library/Saved Application State/ai.opencode.desktop.savedState",
  ]
end
