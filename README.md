# License Generator

## This Repo is sponsored by

[![Sponsor](https://readme.cash/i/gg9k963fkf.svg)](https://readme.cash/c/gg9k963fkf)

License Generator is a free and open-source tool for creating license files on Linux. It provides an interactive terminal menu and a graphical desktop app. Both fetch license texts from [SPDX](https://spdx.org/licenses/) when available and work offline using bundled fallbacks.

Built with **Python 3** and **PyQt6**. The command-line interface uses only the Python standard library. Inspired by [anth0nycodes/license-generator](https://github.com/anth0nycodes/license-generator).

## Features

### Supported Licenses

- **187 supported license IDs** and offline fallbacks covering every non-deprecated entry in the [SPDX License List v3.29.0](https://github.com/spdx/license-list-data/tree/v3.29.0) marked OSI-approved or FSF-libre.
- **GitHub and GitLab coverage**: Includes the licenses offered by [GitHub's Choose a License catalog](https://github.com/github/choosealicense.com/tree/gh-pages/_licenses) and the [GitLab.com license templates API](https://gitlab.com/api/v4/templates/licenses). The generator uses SPDX texts, not byte-for-byte copies of the platform templates.
- **Short identifiers**: `gpl-3.0`, `gfdl-1.3`, and `lgpl-3.0` select their `-only` variants. Use the explicit SPDX ID to select an `-or-later` variant. Deprecated SPDX IDs and exceptions are not separate templates.

### Key Capabilities

- **Edit, copy, and save** license text from the desktop app, or generate a license directly from the terminal. Select a template and click **Append license** to add it to the same editable document. Use **Replace text** if you want to start over with the selected template.
- **Copyright details**: Fill in the holder and year for MIT, BSD-2-Clause, and BSD-3-Clause. Interactive CLI generation asks for the project name and author unless you supply `--project` and `--holder`. The author defaults to the saved author or Git user name. The year defaults to the first commit's author year in the current Git repository (or the selected save folder's repository in the GUI); without a commit, it uses the current year. Override it with `--year` or by editing the GUI’s year field.
- **Shared defaults**: Settings are stored in `$XDG_CONFIG_HOME/license-gen/config.json` or `~/.config/license-gen/config.json`.
- **Project-specific filenames**: The optional project name changes the suggested filename (for example, `LICENSE-My-Project`), not the license text. The default filename is `LICENSE`. The interactive CLI asks for the output filename; press Enter to keep the suggestion. Use `-o` / `--output` to specify the filename without this prompt. Quick mode also skips it. In the GUI, choose a save folder and edit the suggested filename. If the selected folder is inside a Git working tree, the GUI always targets `LICENSE` at the repository root and asks before overwriting it. Git must be installed for repository detection.
- **Overwrite protection**: Interactive mode asks before replacing a file. Quick mode requires `--force` to overwrite one.

### Online and Offline Behavior

CLI generation, `--info`, and the GUI request only the selected license IDs from the SPDX JSON endpoints over HTTPS. Copyright holders, project names, and edits stay local. If SPDX cannot be reached or does not return a valid text for the requested ID, the generator uses the bundled fallback. Texts are reused within the running process; restart the GUI to retry a license that was loaded offline. Listing license IDs does not require a connection.

## Installation

### Linux

Download the package for your distribution from [GitHub Releases](https://github.com/FreetimeMaker/License-Generator/releases). The package manager installs Python and PyQt6 as runtime dependencies.

#### Debian / Ubuntu (APT)

Download the `.deb` file or use the APT Repository:

```bash
curl -fSLo freetime-repository.gpg https://repo.free-time.me/public.gpg
gpg --show-keys --with-fingerprint freetime-repository.gpg
```

after that do:

```bash
sudo install -d -m 0755 /etc/apt/keyrings
sudo install -m 0644 freetime-repository.gpg /etc/apt/keyrings/freetime-repository.gpg
```

then do:

```bash
sudo nano /etc/apt/sources.list.d/freetime-repository.list
```

paste this:

```text
deb [arch=amd64 signed-by=/etc/apt/keyrings/freetime-repository.gpg] https://repo.free-time.me/apt/ stable main
```

then run:

```bash
sudo apt update
sudo apt install license-gen
```

#### Fedora / Red Hat (RPM)

Download the `.rpm` file or use the YUM Repository:

```bash
curl -fSLo freetime-repository.asc https://repo.free-time.me/yum/x86_64/public.asc
gpg --show-keys --with-fingerprint freetime-repository.asc
```

then do:

```bash
sudo nano /etc/yum.repos.d/freetime-repository.repo
```

then add:

```text
[freetime-repository]
name=Freetime Repository
baseurl=https://repo.free-time.me/yum/x86_64/
enabled=1
gpgcheck=1
repo_gpgcheck=1
gpgkey=https://repo.free-time.me/yum/x86_64/public.asc
```

then run:

```bash
sudo dnf --refresh makecache
sudo dnf install license-gen
```

Open **License Generator** from the application menu or run `license-gen --gui`. For the interactive terminal menu, run `generate-license`.

To remove a packaged installation, run `sudo apt remove license-gen` or `sudo dnf remove license-gen`.

## Running from Source

Run these commands from the repository root with Python 3.9 or newer:

```sh
python3 license_gen.py          # Terminal menu
python3 license_gen.py --gui    # Desktop app; requires PyQt6
```

Install PyQt6 separately for the desktop app, for example with `sudo apt install python3-pyqt6` on Debian or Ubuntu, or `sudo dnf install python3-pyqt6` on Fedora.

## Makefile Commands

### Install and Uninstall

```sh
sudo make install
sudo make uninstall
```

Direct installation uses `/usr/local` by default and expects the runtime dependencies to be installed separately. To install without `sudo`, run `make install PREFIX="$HOME/.local"` and make sure `$HOME/.local/bin` is on your `PATH`. Use the same `PREFIX` to uninstall. Both targets honor `DESTDIR`; uninstalling leaves user settings intact.

### Build Packages

```sh
make deb    # Debian / Ubuntu
make rpm    # Fedora
```

`make` must already be installed. If the selected packaging tool is missing, the build installs `dpkg` via `apt-get` or `rpm-build` via `dnf`. This requires access to the package repositories and uses `sudo` when not running as root. Pass `AUTO_INSTALL_DEPS=0` to use only preinstalled tools.

Packages appear in the repository root; intermediate files go into `build/`. If Debian packaging fails on a Windows-mounted filesystem under WSL, try `make deb DEB_WORK=/tmp` to stage the files on the Linux filesystem.

## Command Line Options

| Command                               | What it does                           |
| ------------------------------------- | -------------------------------------- |
| `generate-license`                    | Opens the interactive terminal menu.   |
| `generate-license --ls`               | Lists available license identifiers.   |
| `generate-license --version`          | Shows the installed version.           |
| `generate-license --info MIT`         | Shows the original license text.       |
| `generate-license --sl MIT`           | Saves the default license.             |
| `generate-license --sa 'Ada Example'` | Saves the default author.              |
| `generate-license --sc`               | Shows saved defaults.                  |
| `generate-license --rc`               | Clears saved defaults.                 |
| `generate-license -q`                 | Generates a license without prompting. |
| `license-gen --gui`                   | Opens the desktop app.                 |

Generate a BSD-3-Clause license with explicit copyright details:

```sh
generate-license -q --license BSD-3-Clause --holder 'Ada Example' \
  --year 2024-2026 --project 'My Project'
```

Use `-o LICENSE` to override the project-specific filename. Use `generate-license --help` for all options.

To combine templates in one file, repeat `--license`, or enter comma-separated numbers or IDs in the interactive menu. Choose `OR` to offer a choice, or `AND` when all terms apply. Interactive mode asks if you omit `--combine`; noninteractive modes require it for multiple licenses. The generated document starts with the SPDX expression. This does not verify license compatibility or grant permission to relicense third-party work. Add `--edit` to open the draft in `$VISUAL`, `$EDITOR`, or `vi` before saving:

```sh
generate-license -q --license MIT --license Apache-2.0 --combine OR \
  --holder 'Ada Example' --edit -o LICENSE
```

More commands:

```sh
generate-license --search 'apache 2.0'
generate-license --detect .
generate-license --dry-run --license MIT --project 'My Project'
generate-license --reuse . --license MIT --license Apache-2.0 --combine OR
```

- `--search` filters the available SPDX IDs and full names. The GUI also has a search field. Deprecated identifiers are marked using the bundled SPDX catalog.
- `--detect` scans common license filenames in the given directory and reports exact matches against bundled templates (ignoring line endings and trailing newlines). Personalized or otherwise modified text may show as unknown. Interactive overwrite prompts also show the result for the target file.
- `--dry-run` reports the expression, target path, and planned action without rendering, opening an editor, or writing anything.
- `--reuse` writes separate, unmodified license texts to `LICENSES/`, refuses conflicting files, and prints a Python SPDX header. Add that header and applicable `SPDX-FileCopyrightText` information to each covered source file yourself; exporting license texts alone does not make the project REUSE-compliant.
- In the GUI, **Combine licenses…** creates a new draft with an explicit `AND` or `OR` expression. **Copy SPDX header** copies the generated combination, or the selected template if no combination is active. If you manually edit the expression in the draft, update any copied header to match.

Use `--stdout` to print the generated license without prompts or writing a file. Use `--spdx-header` for a Python source header instead of a full license, and `--guide` to compare licensing approaches. The GUI includes the same guide and can copy a Python header for the selected template.

```sh
generate-license --stdout --license MIT --holder 'Ada Example'
generate-license --spdx-header --license MIT
generate-license --guide
```

Save and close the editor to continue. If your editor launches in the background, configure it to wait for the draft window to close. An existing output file is still protected unless you confirm the overwrite in interactive mode or use `--force`.

## Contribute

### Support the Project

If you find this tool useful, you can support development via [Open Collective](https://opencollective.com/freetimemaker) or the [donation page](https://donation.free-time.me/).

### Development

Run the tests from the repository root with `make test` or `python3 -m unittest -v`. Bug reports and pull requests are welcome on [GitHub](https://github.com/FreetimeMaker/License-Generator). See the [changelog](CHANGELOG.md) for release notes.

To publish a release, update the version in the `Makefile`, build both packages, and attach the tested artifacts to the GitHub release.

## License

The generator is licensed under [GPL-3.0-only](LICENSE). Bundled templates retain their own terms. The 174 newer templates come from SPDX v3.29.0; the original 13 use SPDX v3.26.0 texts except for GPL-3.0-only, which uses this repository's `LICENSE`.

When combining licenses in one file, explain whether they apply as alternatives, together, or to different files or components. Appending templates does not check compatibility or create a licensing declaration. Edit notices and placeholders rather than rewriting standard license terms.

Before publishing a generated license, check for placeholders and any required copyright notices, source headers, or `NOTICE` files. The generator only substitutes copyright details for MIT, BSD-2-Clause, and BSD-3-Clause.
