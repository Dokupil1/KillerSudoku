# Building and testing Cagework 2.0

The iPhone target requires iOS 16 or later. [codemagic.yaml](../codemagic.yaml) defines the compile check and signed TestFlight workflow. Select branch `cagework-2-gt` in Codemagic.

## Prepare a clean checkout

Run from the repository root in a disposable checkout. The first command overwrites extracted files.

```sh
set -eu
unzip -qo CageworkBeta.zip
python3 selection.py
python3 puzzles/install.py
python3 release/install.py
python3 greater/install.py
test -s CageworkBeta/ios/App/App/public/game.js
```

The archive supplies the base project. The installers apply the gameplay changes, restore the puzzle banks and assemble the web assets for the iOS shell. The final installer checks the Greater Than bank and assembled JavaScript against stored hashes. Editing the TypeScript alone does not update the packaged bundle. Regenerate the corresponding compressed assets and verify the resulting hashes before shipping changes.

## Distribution

The signed workflow sets the build number, applies signing profiles and exports an IPA using the App scheme. Keep credentials in Codemagic. After upload, verify processing, compliance and tester groups in App Store Connect. The workflow leaves review submission manual.

## Test on a physical iPhone

- Check a fresh install and an upgrade with a saved game. Confirm Back, resume and relaunch preserve the board and notes.
- Test games 1, 50,000, 50,001, 70,132 and 100,000. Reject 0 and 100,001. Verify 70,132 opens Greater Than Level 7.
- Check comparison signs beside cage clues in color and monochrome. Verify multi-cell notes, erase confirmation and undo.
- Play in airplane mode and check startup on the oldest supported device available.
- Before public release, verify the privacy link in Settings, public support contact, store screenshots, privacy disclosures, age rating and review information.
