# Changelog

All notable changes to iNaturalist Voucher Sync are recorded here. Versions
follow the `vMAJOR.MINOR.PATCH` tags on the repository; pushing a `v*` tag
builds `VoucherSync.exe` and attaches it to the matching GitHub Release.

## [1.4.1] - 2026-08-23

### Added
- The project now carries an explicit **MIT license** (`LICENSE`), and a
  `CITATION.cff` so GitHub shows a **Cite this repository** box and archived
  releases get proper author and title metadata.

### Changed
- The release workflow moved off the deprecated Node 20 runner actions. No
  change to the built executable.

## [1.4.0] - 2026-07-28

### Added
- **Pick which rows to apply.** Every `UPDATE` row in the preview queue now has
  a checkbox in a new leading column. Rows start checked, so a run behaves as it
  always has — but a false positive can be unticked and left alone instead of
  forcing a re-scan. Click the cell, or press `Space` over a focused row, to
  toggle it; click the column heading to select or deselect every visible row
  (an active chip filter is respected). `SKIP` and `FLAG` rows have no checkbox,
  since **Apply updates** never writes them.
- The chip row gains an **N of M selected** read-out, and the **Apply updates**
  button carries the count it will write, e.g. `Apply updates (3)`. It disables
  when nothing is checked.
- **Export CSV** gains a `selected` column (`yes`/`no` on update rows, blank
  otherwise). It still exports the whole run, so the record of what was skipped
  or flagged is unchanged.

### Changed
- The run controls and the progress read-out swapped sides in the action bar:
  status, progress bar and scan count now sit on the left, with **Preview run**,
  **Apply updates**, **Export CSV** and **Clear** right-aligned.

## [1.3.0] - 2026-07-28

### Added
- **Pop-out panels.** The preview queue and the run log can each be opened in
  their own window with the **Pop out ↗** link in their header, and put back
  with **Dock ↙** (or by closing the window). They're independent windows, so
  they get their own taskbar entry and can sit on a second monitor while the
  main window is used for configuration; each remembers its size and position.
  Rows and log lines keep streaming into a popped-out panel during a run.
- **The summary chips are now filters.** Click **update**, **skip** or **flag**
  to show only those rows; click the active chip again — or press `Escape` over
  the queue, or use the **Show all** link — to clear it. The active chip is
  ringed, and the counts now update live during a scan instead of staying at
  zero until it finishes. Filtering only affects the view: **Export CSV** always
  writes the whole run, and **Apply updates** still applies every update.

### Changed
- The "Double-click any row to open in browser" hint now sits under the
  **Preview queue** title, which makes room for the pop-out link.

### Fixed
- Sorting the queue no longer leaves the alternating row shading stale.
- A Tcl error while dispatching a UI update could permanently stop the app's
  message pump, silently freezing every further update. It is now contained and
  the pump always reschedules.

## [1.2.2] - 2026-07-27

### Fixed
- Much better barcode recall on hard field photos. Tube labels that are tilted,
  curved, small in frame, in shade, or washed out by glare — and those beside
  competing texture like mushroom gills or foliage — now decode reliably. The
  reader adds CLAHE contrast equalization, tries both a plain and an equalized
  Otsu threshold per candidate (neither wins alone), searches four window scales
  with rotation, and caps its work so a photo with no barcode still returns
  promptly. Verified against a set of previously-failing observations.

## [1.2.1] - 2026-07-27

### Fixed
- The window's content is now vertically scrollable, so the preview queue and
  run log stay reachable on short (laptop) screens where the configuration
  section previously pushed them off the bottom. A scrollbar appears only when
  the content overflows; the mouse wheel scrolls the page but yields to the
  preview table and run-log text. The minimum window height was lowered so the
  window can shrink and rely on scrolling.

## [1.2.0] - 2026-07-27

### Added
- **1D barcode reading.** The app now decodes a linear barcode (Code 128/39/93,
  EAN/UPC, and related symbologies) from an observation's last photo — e.g. the
  printed label on a specimen tube such as a CryoKing cryovial — in addition to
  the existing QR and OCR paths. Like a QR, a barcode is a hard decode, so its
  value is treated as confirmed (green), not the blue "review" an OCR guess
  gets. Decoding uses ZBar (`pyzbar`) with a coherence-ranked, multi-scale tiled
  search so a small, angled barcode on a curved, shiny tube in leaf litter still
  reads. Verified against real field observations.
- New `raw_barcode` column in the CSV export and a `[barcode]` tag in the run
  log, so a value's origin (QR / barcode / OCR) is always clear.

### Changed
- `pyzbar` is now a required dependency (the app still runs without it, falling
  back to QR + OCR) and is bundled into the Windows executable.
- `decode_qr`'s ZBar pass is scoped to QR symbologies so a 1D barcode in the
  same frame is attributed to the barcode reader, not mislabeled as a QR.

## [1.1.0] - 2026-07-02

### Added
- **Browser sign-in** ("Sign in with iNaturalist") via OAuth2 Authorization Code
  with PKCE over a localhost redirect, with silent token refresh on each launch
  so you normally sign in only once. A signed-in banner shows your login and
  auto-fills the username; a **Sign out** link forgets the saved session.

### Changed
- Voucher Matching and date-filter UX improvements: a pop-up calendar date
  picker, a live pattern hint, an API-token page link (replacing token
  file-load), inset connection inputs, and a last-photo reminder.

## [1.0.1] - 2026-06-17

### Changed
- Widened the **Prefix-Number** voucher format to an alphanumeric prefix plus a
  5-digit suffix, while still requiring at least one letter in the prefix.

## [1.0.0] - 2026-06-17

### Added
- Initial release: fetch iNaturalist observations, decode a QR code (with an OCR
  fallback) from each observation's last photo, match it against a configurable
  voucher pattern, preview a color-coded queue of update/skip/flag actions, and
  apply the updates or export the queue to CSV. Includes a voucher-format picker,
  cached label detection, and a standalone Windows executable.
