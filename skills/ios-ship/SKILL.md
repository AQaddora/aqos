---
name: ios-ship
description: Ship an iOS app (Swift with xcodegen, or Expo) to TestFlight from GitHub Actions macOS runners, or fix a failed TestFlight build. Use when asked to "ship", "build to TestFlight", "upload a build", "fix the iOS build", or when a TestFlight run failed.
---

# Ship an iOS app to TestFlight from GitHub Actions

Agents run on Linux boxes. iOS builds need a Mac, so the build runs on GitHub's hosted macOS
runners and the agent only dispatches the run and reads the result. Nobody builds by hand on a
laptop, and no steering box ever runs `xcodebuild`.

A working example for an xcodegen Swift app is in `examples/ios-testflight.yml`. Copy it into
`.github/workflows/`, fill in the `env` block and the secrets listed at its top.

## The flow

1. The repo has a `workflow_dispatch` workflow (`ios-testflight.yml` for Swift, or an EAS one for Expo).
2. Pick the build number: Apple's highest existing build for the app, plus one. Read it from the
   App Store Connect API (`GET /v1/builds?filter[app]=<id>`), not from git tags or memory. The
   example does this when you leave `build_number` empty.
3. Dispatch:
   ```bash
   gh workflow run ios-testflight.yml -R acme/acme-ios --ref main -f build_number=42
   gh run watch -R acme/acme-ios $(gh run list -R acme/acme-ios -w ios-testflight.yml -L 1 --json databaseId -q '.[0].databaseId')
   ```
   If the workflow exists only on a branch, dispatch with `--ref <that branch>`. GitHub only lists a
   workflow for dispatch once the file is on the default branch, so land it there first if `gh` says
   it can't find it.
4. Expo: `gh workflow run eas-testflight.yml -R acme/acme-app --ref main -f profile=testflight`, where
   the workflow runs `eas build --platform ios --profile testflight --non-interactive --auto-submit`.
5. On failure, read the real error, not the last line:
   ```bash
   gh run view <run-id> -R acme/acme-ios --log-failed | grep -E 'error:|::error' | head -40
   gh run download <run-id> -R acme/acme-ios -n ship-logs
   ```
6. Done means Apple says so: the upload succeeded and the build's `processingState` is `VALID` in
   App Store Connect. A green job alone is not done.

## Secrets

- The App Store Connect API key lives in GitHub secrets: `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8`.
  Signing material for manual signing: a base64 `.p12` with its password, and a base64 App Store
  provisioning profile.
- Set secrets over stdin: `gh secret set ASC_KEY_P8 < AuthKey_ABC123.p8`. Never pass a key as a
  command-line argument, where it lands in shell history and process lists.
- Never print a key, a p12 password or a profile into a log, a chat or a PR comment. If you build an
  error summary from logs, drop anything that looks like a key before you post it.

## The traps (each one cost a run)

1. xcodegen projects: the `.xcodeproj` is usually gitignored and `project.yml` is the source of truth.
   Run `xcodegen generate` first, every time.
2. Generated Info.plists can carry a literal `CFBundleVersion`. Stamp every plist the project ships,
   and the extension's version (a widget, say) must equal the app's or the upload is rejected.
3. Some projects keep the build number in a root-level Info.plist, not the target's. Find where it
   really lives before you stamp.
4. Export compliance: set `ITSAppUsesNonExemptEncryption` to `false` in every Info.plist (if that is
   true for your app), or TestFlight sits on "missing compliance". Have the workflow assert it.
5. Placeholder secrets build fine. A third-party map SDK token left as a placeholder compiled cleanly
   and shipped a black map. Assert the real token is present and fail the build if it is not.
6. Subscription metadata errors in review (`MISSING_METADATA` on in-app purchases) are often the Paid
   Apps agreement not being signed in App Store Connect. That is paperwork, not code.
7. Never trust a Linux green. Only a macOS run that uploaded, followed by Apple's `VALID`, counts.
8. Never revoke a certificate. Revoking a distribution certificate breaks every other app and
   machine that signs with it. Need a new one? Create an additional certificate through the API and
   store its p12 as a secret.
9. "Cloud signing permission error" means the API key is not allowed to use cloud-managed signing.
   Use manual signing with a p12 and profile, or create a key with that permission.
10. "SDK version" upload errors mean the Xcode on the runner is too old for Apple's current minimum.
    Pick the Xcode version explicitly (the example's `xcode` input); the image default lags.
11. Provisioning profiles: create your own App Store profiles with a clear suffix (for example
    "... (ci)"). Never delete or rename profiles someone else made; another machine may depend on them.
12. Respect the repo's merge rules. If the app's team merges into a dev branch and ships from there,
    open a PR and wait. Never trigger a ship of someone else's production app on your own.
13. Archive signed, always. An unsigned archive re-signed at export loses entitlements such as Sign
    in with Apple, and the bug shows up only on device.

## Never

- Never revoke certificates or delete other people's profiles.
- Never print or paste keys, passwords or p12s.
- Never call a build shipped before Apple reports it `VALID`.
- Never build iOS on a steering box. Dispatch to macOS CI.
