# Project Instructions

Use `$pente-ai` for advanced single-player diagnosis, tuning and regression tests. Identify a reported game before relaunching.

## Simulator Workflow

- After making iOS app code changes, rebuild and run the active simulator before handing work back so the installed app is ready for manual testing.
- Use XcodeBuildMCP only when its build/run tools are actually available. Otherwise build with `xcodebuild` against the booted simulator UDID and a fixed derived-data path, install the resulting `Pente.app` with `xcrun simctl install`, and launch bundle id `io.alias.pente` with `xcrun simctl launch`.
- Pass `-PenteDebugStartSinglePlayer` as a launch argument when a fresh Advanced single-player game is needed. Current XcodeBuildMCP builds capture runtime logs directly; do not call obsolete `start_sim_log_cap` or `stop_sim_log_cap` tools.
- When controlling the Simulator UI, prefer Computer Use when available. Use XcodeBuildMCP taps/gestures only when those tools exist; otherwise leave visual interaction to the user rather than inventing unavailable automation.
- If no simulator is active and app verification is required, boot/open the standard `iPhone 17` simulator before building.
