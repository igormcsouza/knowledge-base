---
tags:

- mobile
- expo
- react-native
- android
- ci-cd

---

# Expo and React Native: Shipping Updates

What bites when one app ships both as an installed APK and as over-the-air (OTA)
JavaScript updates through EAS Update.

## An update only reaches a matching runtime

Every build has a **runtime version**. With the fingerprint policy it is computed from the
native side of the project. An update published for another fingerprint reaches **no
device, and nothing reports an error**.

Make the pipeline compare before publishing:

```bash
want=$(cat released-runtime-version.txt)   # saved with the last APK release
have=$(npx expo-updates runtimeversion:resolve --platform android |
  node -p 'JSON.parse(require("fs").readFileSync(0)).runtimeVersion')

[ "$have" = "$want" ] || { echo "Native code changed: build a new APK" >&2; exit 3; }
```

Attaching the fingerprint to each APK release gives the pipeline something to compare
with. A distinct exit code lets the workflow warn instead of failing the whole deploy.

With sideloaded APKs this matters more: there is no store to push the new native build.

## Android mounts views in a different order

By default React Native may apply deletions last within a mount batch. After a render
error that an error boundary recovered from, a freshly rebuilt view could be deleted and
the app crashed. The `disableMountItemReorderingAndroid` flag keeps React's order.

!!! warning
    The flag is experimental. Recheck it on every React Native upgrade.

## Patching native dependencies

When a library's native code has the bug, `patch-package` applies your fix after
`npm install`. A patch that stops applying fails the install, which is the point: an
upgrade cannot silently drop the fix.

## Protect sensitive screens

For apps showing private data, an opt-in device lock (`expo-local-authentication`) should
be checked **before** the screen stack renders, so cached content never flashes, and again
after some time in the background.

## Related Articles

- [React Principles](../web-development/react-principles.md)
- [CI with GitHub Actions](../devops-tools/github-actions-ci.md)
