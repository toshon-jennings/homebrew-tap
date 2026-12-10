cask "oc-rig" do
  version "0.3.3"
  sha256 "e163574321ff91b984faec60d3f1d2fdbdca16b7ef7636d6e29ed0536f4cc6a1"

  url "https://github.com/toshon-jennings/opencode-rig/releases/download/v#{version}/opencode-desktop-mac-arm64.dmg"
  name "OpenCode Rig"
  desc "Unofficial OpenCode desktop fork with usage, GitHub and MCP tool panels"
  homepage "https://github.com/toshon-jennings/opencode-rig"

  depends_on arch: :arm64
  depends_on macos: :ventura

  app "OpenCode Rig.app"

  # Only Rig's own app data. ai.opencode.desktop belongs to the official
  # OpenCode app, and ~/.local/share/opencode (sessions, including Rig's
  # opencode-rig.db) is shared with the OpenCode CLI, so neither is touched.
  zap trash: [
    "~/Library/Application Support/ai.opencode.desktop.rig",
    "~/Library/HTTPStorages/ai.opencode.desktop.rig",
    "~/Library/Preferences/ai.opencode.desktop.rig.plist",
    "~/Library/Saved Application State/ai.opencode.desktop.rig.savedState",
  ]

  # Ad-hoc signed rather than notarized, so Gatekeeper blocks the first launch.
  caveats <<~EOS
    On first launch macOS will say it cannot verify the developer.
    Open System Settings > Privacy & Security, click Open Anyway next to
    OpenCode Rig, and confirm. You only need to do this once.

    Rig tells you when a new release is out; install it with
      brew upgrade --cask oc-rig
  EOS
end
