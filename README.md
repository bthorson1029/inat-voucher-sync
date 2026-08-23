# iNaturalist Voucher Sync

A self-contained desktop GUI for syncing physical voucher IDs to
[iNaturalist](https://www.inaturalist.org) observation fields.

If you photograph a labelled voucher alongside each specimen — a QR code, a 1D
barcode (like the printed label on a specimen tube), or just a printed ID — this
tool reads the voucher ID straight out of your observation photos and writes it
into a custom observation field — so you never have to type voucher numbers in
by hand. 

Note: You must have the photo that contains the specimen and voucher as the **last** image in your observation.

## Download (Windows)

The easiest way to run it: grab **`VoucherSync.exe`** from the
[Releases page](../../releases) and double-click it. No Python, no installs —
OCR and barcode reading are built in. (Windows may show a SmartScreen "unknown
publisher" warning the first time; choose **More info → Run anyway**.)

Prefer to run from source, or on macOS/Linux? See [Usage](#usage) below. For
what changed between releases, see [CHANGELOG.md](CHANGELOG.md).

## How it works

1. **Fetch** your observations from the iNaturalist API (optionally filtered by
   date).
2. **Read the voucher** from each observation's last photo:
   - First it tries to **decode a QR code** (OpenCV `QRCodeDetector`, with
     `pyzbar` as a secondary decoder). The label is located, deskewed, and
     upscaled before decoding so angled field shots still work.
   - If no QR is found, it tries to **decode a 1D barcode** — the linear
     barcode printed on a specimen-tube label (Code 128/39/93, EAN/UPC, and
     related symbologies), read with ZBar (`pyzbar`). A coherence-ranked,
     multi-scale search with contrast equalization (CLAHE) and rotation reads
     the barcode even when the tube is tilted, curved, small in frame, in shade,
     or washed out by glare, and beside competing texture like mushroom gills or
     foliage. A barcode is a **hard decode**, so — like a QR — its value is
     treated as confirmed (green), not flagged for review.
   - If neither a QR nor a barcode is found, an **OCR fallback** reads the
     printed ID off the label. It's **on by default** and uses a bundled engine
     that needs no separate install. OCR-derived values are flagged blue for
     review, since OCR is less certain than a scanned code.
3. **Match** the decoded text against a voucher pattern (regex).
4. **Decide** an action per observation by comparing the detected voucher to the
   field's current value:

   | Color | Action | Meaning |
   |-------|--------|---------|
   | 🟢 Green | **Update** | Voucher confirmed by a QR or barcode scan; field was empty or being filled |
   | 🔵 Blue | **Update (review)** | Voucher came from OCR, not a scanned code — double-check it |
   | ⚪ Grey | **Skip** | Field already holds the correct value |
   | 🟡 Amber | **Flag** | Detected voucher conflicts with an existing value |

5. **Review** the color-coded preview queue — summary chips tally the
   update / skip / flag counts — then **Apply updates**, or **export the queue
   to CSV** for record-keeping. A long scan can be aborted mid-run with
   **Stop**.

   Every **Update** row carries a **checkbox** in the first column, ticked by
   default. Untick one to leave that observation alone — handy for the occasional
   OCR false positive — and the **Apply updates** button's count follows along.
   Click the cell or press `Space` over a row to toggle it; click the column
   heading to select or deselect every visible row. Skip and Flag rows have no
   checkbox, because Apply never writes them.

   The chips double as **filters**: click one to show only those rows, and click
   it again (or press `Escape` over the queue) to show everything. Filtering
   changes the view only — Export CSV always writes the whole run (with a
   `selected` column recording your choices), and select-all only ever touches
   the rows you can see.

   The queue and the run log each have a **Pop out ↗** link that opens them in
   their own window — handy for putting the queue on a second monitor while you
   work in the main window. **Dock ↙**, or closing the window, brings it back;
   rows and log lines keep arriving either way.

Nothing is written to iNaturalist until you click **Apply updates** and confirm.

## Requirements

- Python 3.8+
- Required: `requests`, `opencv-python`, `numpy`, `pyzbar`

  ```bash
  pip install requests opencv-python numpy pyzbar
  ```

  `pyzbar` is the ZBar barcode/QR reader used to decode 1D tube-label
  barcodes. Its Windows and macOS wheels bundle the native ZBar library; on
  Linux also install it with `sudo apt-get install libzbar0`. If `pyzbar` is
  missing the app still runs — it just falls back to the OpenCV QR decoder and
  OCR, and can't read 1D barcodes.

- **OCR fallback (recommended, on by default):** the bundled `RapidOCR`
  engine — pip-installable, no separate program to download. The first time
  you run a preview with OCR on, the app offers to **install it for you**
  (into its own Python environment). To install it yourself instead:

  ```bash
  pip install rapidocr-onnxruntime
  ```

- Optional, **alternative** OCR engine — Tesseract, for users who already
  have it. Selectable via the **Engine** picker in the OCR fallback section;
  needs both the Python wrapper and the engine itself:

  ```bash
  pip install pytesseract
  ```

  - Windows: https://github.com/UB-Mannheim/tesseract/wiki
  - macOS: `brew install tesseract`
  - Debian/Ubuntu: `sudo apt-get install tesseract-ocr`

  If `tesseract` isn't on your PATH, point the app at the executable with
  **Browse…** (the path field appears only when the Tesseract engine is
  selected).

## Usage

```bash
python inat_voucher_sync.py
```

Then in the window:

1. **Connect to iNaturalist.** Click **Sign in with iNaturalist** — it opens
   your browser, you click **Authorize** (you're usually already signed in, so
   it's one click), and the app fetches a token for you. The status pill in the
   top-right turns green and shows your login. Nothing to copy. After the first
   sign-in the app **remembers you and silently refreshes the token on each
   launch**, so you normally won't sign in again; use the small **Sign out**
   link to forget the saved session.
   *Prefer to do it by hand?* Paste a token via the **Get a token ↗** link or
   https://www.inaturalist.org/users/api_token, or supply one through the
   `INAT_API_TOKEN` environment variable. Tokens expire after about 24 hours.
   (Browser sign-in requires a one-time developer setup — see
   [Enabling browser sign-in](#enabling-browser-sign-in) — and falls back to
   manual paste until that's done.)
2. Enter your **username**, then choose the **observation field** to write to:
   start typing its name in the **Observation field** box and pick from the
   live suggestions — matching iNaturalist fields appear as you type, so you
   don't need to know the numeric ID.
3. Pick the **code format** that matches your label (see below) — a live hint
   under the **Pattern** field shows example codes for the selected format.
   Optionally set a **date filter** (single day or range; click the 📅 button
   to pick dates from a pop-up calendar, or type them as `DD/MM/YYYY`) or flip
   the **Overwrite existing values** toggle. The **OCR fallback** is on by
   default; you can turn it off or switch its **Engine** (built-in vs.
   Tesseract) in the OCR section.
4. Click **Preview run** to build the queue — hit **Stop** to abort a scan in
   progress — then review the color-coded results, untick any row you don't want
   written, and **Apply updates**. **Export CSV** saves the queue, and the
   collapsible **Run log** at the bottom expands for a line-by-line trace.

### Configuration defaults

Every setting is editable in the GUI. The starting values live in a
`USER CONFIGURATION` block at the top of `inat_voucher_sync.py` — set them there
if you'd rather not retype them each session.

| Setting | Default | Notes |
|---------|---------|-------|
| Username | *(blank)* | Your iNaturalist login — required |
| Observation field | Personal voucher number (`#1907`) | The public field vouchers are written to |
| Code format | Prefix-Number | See the format picker below |

To target a different field, just start typing its name in the **Observation
field** box and pick from the live suggestions — the numeric ID is resolved for
you. You can also change the starting field via `DEFAULT_FIELD_NAME` /
`DEFAULT_FIELD_ID` in the `USER CONFIGURATION` block.

### Code format

The **Code format** control (under **Voucher matching**) chooses how a voucher
ID is recognized in the decoded QR / barcode / OCR text. Pick a preset, or **Custom** to
type your own regex.
Matching is always case-insensitive, and the presets are word-bounded so stray
text from a photo with no label is unlikely to be mistaken for a voucher.

| Option | Pattern | Matches |
|--------|---------|---------|
| **Prefix-Number** (default) | `\b(?=[A-Za-z0-9]*[A-Za-z])[A-Za-z0-9]{2,4}-\d{3,5}\b` | 2–4 alphanumeric chars (≥1 letter) + hyphen + 3–5 digits — `BT-001`, `ABC-1234`, `AB12-34567` |
| **Numbers only** | `\b\d{3,6}\b` | 3–6 digits — `00421`, `123456` |
| **Alphanumeric** | `\b…[A-Za-z0-9]{4,10}\b` | 4–10 chars with at least one letter *and* one digit — `AB12`, `A1B2C3`, and printed tube-barcode codes like `10638747MB` |
| **Custom** | *(your regex)* | Whatever you enter; the box unlocks when selected |

The default selection is set by `DEFAULT_VOUCHER_FORMAT` in the
`USER CONFIGURATION` block, and the preset patterns live in `VOUCHER_FORMATS`.

## Enabling browser sign-in

**Sign in with iNaturalist** lets users authorize in their browser instead of
copying a token by hand. Under the hood it's the OAuth2 Authorization Code flow
with PKCE over a `localhost` loopback redirect: the app opens the browser,
catches the redirect on a short-lived local server, exchanges the code for an
access token, then calls `/users/api_token` to mint the same 24-hour JWT the app
already uses. No extra dependencies — it's all Python standard library.

This build is already wired to a registered iNaturalist application
([#1027](https://www.inaturalist.org/oauth/applications/1027)), configured as a
**public (non-confidential) client** — so PKCE alone secures the flow and **no
client secret is shipped or committed**. The Client ID lives in the `OAuth
sign-in` constants block near the top of `inat_voucher_sync.py`.

To point it at your own application instead (one-time, by the developer — not by
each user):

1. Register an application at
   https://www.inaturalist.org/oauth/applications, leaving **Confidential**
   unchecked so it's a public client.
2. Set its **redirect URI** to exactly `http://127.0.0.1:8579/callback`
   (must match `OAUTH_REDIRECT_PORT` in `inat_voucher_sync.py`).
3. Put the app's **Client ID** in `OAUTH_CLIENT_ID`.
4. Leave `OAUTH_CLIENT_SECRET` blank for a public client. Only set it if you
   register a *confidential* client — and if so, load it from an environment
   variable rather than committing it, especially in a public repo.

If `OAUTH_CLIENT_ID` is ever blanked out, the Sign-in button just explains that
it isn't set up, and the manual token paste / `INAT_API_TOKEN` paths keep working
unchanged.

### Staying signed in

After a successful sign-in the app saves the long-lived OAuth credentials (the
access token, and a refresh token if iNaturalist issues one) to
`~/.inat_voucher_sync/credentials.json` — **not** the 24-hour JWT. On each
launch it uses them to mint a fresh JWT silently, so you don't sign in again. If
the saved session has been revoked, it's discarded quietly and you just sign in
once more.

This file is an account credential. It's written with owner-only permissions
where the OS supports it (POSIX `chmod 600`; on Windows it relies on your user
profile's normal protection). **Sign out** deletes it. If you'd rather not store
anything on disk, skip browser sign-in and paste a token each session instead.

> **Status:** implemented and wired to a registered public client, but not yet
> smoke-tested end-to-end (browser authorize → token) on this machine. Run one
> sign-in to confirm before relying on it.

## Building the Windows executable

The standalone `VoucherSync.exe` is produced with
[PyInstaller](https://pyinstaller.org/) from `inat_voucher_sync.spec`, which
bundles the OCR engine (RapidOCR models + the onnxruntime runtime) and the ZBar
barcode reader (`pyzbar` + its native library) so the app works with no install.

- **Automatically (recommended):** the
  [`Build Windows executable`](.github/workflows/build-windows.yml) GitHub
  Actions workflow builds it on a clean Windows runner. Run it manually from
  the **Actions** tab to download the exe as a build artifact, or push a
  version tag (`git tag v1.2.0 && git push --tags`) to build it **and** attach
  it to the matching GitHub Release. Keep the tag in step with `__version__` in
  `inat_voucher_sync.py` and the top entry in [CHANGELOG.md](CHANGELOG.md).
- **Locally on Windows:**

  ```bash
  pip install -r requirements.txt pyinstaller
  pyinstaller --noconfirm inat_voucher_sync.spec
  # → dist/VoucherSync.exe
  ```

The build is a single windowed `.exe` (no console). It's large (~hundreds of
MB) because it bundles opencv, numpy, and the onnxruntime OCR models, and the
first launch is a little slow as it unpacks. It is unsigned, so Windows
SmartScreen may warn on first run.

## Notes

- The tool gets its token from browser sign-in, the input field, or the
  `INAT_API_TOKEN` environment variable — **no credentials are stored in the
  source.** Browser sign-in keeps your password in your browser (the app never
  sees it). If you sign in, the OAuth credentials are saved to
  `~/.inat_voucher_sync/credentials.json` so the app can refresh your token
  without prompting; **Sign out** removes it. Don't commit your token.
- API requests are paced (rate-limited) to be a good iNaturalist API citizen.
- This is personal tooling shared as-is; the defaults are tailored to one
  workflow but every field is configurable in the GUI.

## License

[MIT](LICENSE) © Bryce Thorson
