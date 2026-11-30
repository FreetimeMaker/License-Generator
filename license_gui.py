"""PyQt6 front end for the shared license generator."""

from pathlib import Path

from license_gen import (
    LICENSE_GUIDE,
    LICENSES,
    PERSONALIZED,
    VERSION,
    copyright_year,
    detect_license,
    git_author,
    git_root,
    license_filename,
    license_key,
    render,
    save_config,
    search_licenses,
    spdx_expression,
    write_license,
)


def run(config, project_name=""):
    try:
        from PyQt6.QtGui import QIcon
        from PyQt6.QtWidgets import (
            QApplication,
            QComboBox,
            QFileDialog,
            QFormLayout,
            QHBoxLayout,
            QInputDialog,
            QLabel,
            QLineEdit,
            QMessageBox,
            QPlainTextEdit,
            QPushButton,
            QVBoxLayout,
            QWidget,
        )
    except ModuleNotFoundError as error:
        if error.name != "PyQt6":
            raise
        raise ValueError(
            "PyQt6 is missing. Install PyQt6 or your distribution's package."
        ) from error

    # Match the desktop entry even when the launcher executes Python directly.
    app = QApplication(["license-gen"])
    app.setDesktopFileName("license-gen")
    fallback_icon = QIcon(str(Path(__file__).with_name("license-gen.png")))
    app.setWindowIcon(QIcon.fromTheme("license-gen", fallback_icon))
    window = QWidget()
    window.setWindowTitle(f"License Generator v{VERSION}")
    window.resize(820, 640)
    layout = QVBoxLayout(window)
    form = QFormLayout()
    layout.addLayout(form)
    selection = QComboBox()
    for key, label in search_licenses(""):
        selection.addItem(label, key)
    selection.setCurrentIndex(
        selection.findData(license_key(config.get("license", "mit")))
    )
    holder = QLineEdit(config.get("author") or git_author())
    year = QLineEdit()
    project = QLineEdit(project_name)
    project.setPlaceholderText("Optional")
    form.addRow("&Project name:", project)
    template_actions = QHBoxLayout()
    append = QPushButton("&Append license")
    replace = QPushButton("&Replace text")
    template_actions.addWidget(append)
    template_actions.addWidget(replace)
    search = QLineEdit()
    search.setPlaceholderText("Filter by SPDX ID or license name")
    form.addRow("Search licenses:", search)
    form.addRow("&License template:", selection)
    form.addRow(template_actions)
    form.addRow("&Author / copyright holder:", holder)
    form.addRow("&Year:", year)
    directory = QLineEdit(str(Path.cwd()))
    browse = QPushButton("&Browse…")
    location = QHBoxLayout()
    location.addWidget(directory)
    location.addWidget(browse)
    filename = QLineEdit()
    destination = QLabel()
    destination.setWordWrap(True)
    form.addRow("&Save folder:", location)
    form.addRow("&File name:", filename)
    form.addRow("Target:", destination)
    status = QLabel()
    status.setWordWrap(True)
    layout.addWidget(status)
    preview = QPlainTextEdit()
    preview.setAccessibleName("License text")
    layout.addWidget(preview, 1)
    actions = QHBoxLayout()
    layout.addLayout(actions)
    defaults = QPushButton("Save as &default")
    copy = QPushButton("Cop&y")
    save = QPushButton("&Save…")
    guide = QPushButton("License guide")
    header = QPushButton("Copy SPDX header")
    combine = QPushButton("Combine licenses…")
    for button in (guide, header, combine, defaults, copy, save):
        actions.addWidget(button)
    suggested_name = license_filename(project.text())
    loaded_key = selection.currentData()
    root = None
    folder = None
    target = None
    combined_expression = None

    def filter_licenses(query):
        key = selection.currentData()
        selection.clear()
        for match, label in search_licenses(query):
            selection.addItem(label, match)
        index = selection.findData(key)
        selection.setCurrentIndex(index if index >= 0 else 0)
        for button in (append, replace, defaults):
            button.setEnabled(selection.count() > 0)
        header.setEnabled(selection.count() > 0 or combined_expression is not None)

    def update_actions():
        has_text = bool(preview.toPlainText().strip())
        copy.setEnabled(has_text)
        save.setEnabled(has_text and target is not None)

    def refresh(force=False):
        nonlocal loaded_key, combined_expression
        key = selection.currentData()
        if key is None:
            return
        if not force and (preview.document().isModified() or key != loaded_key):
            return
        try:
            text = render(key, holder.text(), year.text())
            status.setText(
                ""
                if key in PERSONALIZED
                else "Copyright fields do not change this template. Edit the text directly."
            )
        except (ValueError, OSError) as error:
            status.setText(str(error))
            if force:
                return
            text = ""
        loaded_key = key
        combined_expression = None
        preview.setPlainText(text)
        preview.document().setModified(False)
        update_actions()

    def append_template():
        if combined_expression is not None:
            status.setText("Use Combine licenses to change an explicit combination.")
            return
        key = selection.currentData()
        try:
            text = render(key, holder.text(), year.text())
        except (ValueError, OSError) as error:
            status.setText(str(error))
            return
        cursor = preview.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        current = preview.toPlainText()
        trailing_newlines = len(current) - len(current.rstrip("\n"))
        separator = "\n" * max(0, 2 - trailing_newlines) if current else ""
        cursor.insertText(separator + text)
        preview.setTextCursor(cursor)
        preview.document().setModified(True)
        status.setText(
            f"Appended {LICENSES[key]}. Edit the text to explain how the licenses apply."
        )

    def combine_templates():
        nonlocal combined_expression
        selected = selection.currentData()
        ids, accepted = QInputDialog.getText(
            window,
            "Combine licenses",
            "Enter comma-separated SPDX IDs.",
            text=LICENSES[selected] if selected else "",
        )
        if not accepted:
            return
        operator, accepted = QInputDialog.getItem(
            window,
            "License relationship",
            "How do the licenses apply?",
            ["OR (choose one)", "AND (all apply)"],
            0,
            False,
        )
        if not accepted:
            return
        try:
            keys = list(
                dict.fromkeys(license_key(value.strip()) for value in ids.split(","))
            )
            if len(keys) < 2:
                raise ValueError("Enter at least two distinct license IDs.")
            expression = spdx_expression(keys, operator.split()[0])
            texts = [
                render(key, holder.text(), year.text()).rstrip("\n") for key in keys
            ]
        except (OSError, ValueError) as error:
            status.setText(str(error))
            return
        if (
            preview.document().isModified()
            and QMessageBox.question(
                window,
                "Replace license text?",
                "Replace the current draft with the combined licenses?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        combined_expression = expression
        preview.setPlainText(
            f"SPDX-License-Identifier: {expression}\n\n" + "\n\n".join(texts) + "\n"
        )
        preview.document().setModified(True)
        header.setEnabled(True)
        status.setText(f"SPDX expression: {expression}")

    def replace_template():
        if preview.document().isModified() and preview.toPlainText().strip():
            answer = QMessageBox.question(
                window,
                "Replace license text?",
                "Replace the entire document with the selected template?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
        refresh(force=True)

    def update_target():
        nonlocal target
        name = filename.text().strip()
        target = None
        if root is not None:
            target = root / "LICENSE"
        elif folder is not None and name not in {"", ".", ".."} and "/" not in name:
            target = folder / name
        destination.setText(
            str(target) if target else "Choose a folder and a valid file name."
        )
        update_actions()

    def update_folder():
        nonlocal root, folder
        path = Path(directory.text().strip()).expanduser()
        folder = path.absolute() if directory.text().strip() and path.is_dir() else None
        root = git_root(folder) if folder is not None else None
        if folder is not None and not year.isModified():
            year.setText(copyright_year(folder))
        filename.setReadOnly(root is not None)
        filename.setText("LICENSE" if root is not None else suggested_name)
        update_target()

    def update_project():
        nonlocal suggested_name
        suggested_name = license_filename(project.text())
        if root is None:
            filename.setText(suggested_name)

    def browse_folder():
        selected = QFileDialog.getExistingDirectory(
            window, "Choose save folder", directory.text()
        )
        if selected:
            directory.setText(selected)
            update_folder()

    def export():
        # Recheck Git in case the working tree changed after the folder was selected.
        current_root = git_root(folder) if folder is not None else None
        if current_root != root:
            update_folder()
        if target is None:
            return
        text = preview.toPlainText().rstrip("\n") + "\n"

        def confirm():
            return (
                QMessageBox.question(
                    window,
                    "Overwrite file?",
                    f"Replace the existing file at {target}?\nDetected: {detect_license(target)}",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )
                == QMessageBox.StandardButton.Yes
            )

        try:
            if write_license(target, text, confirm):
                status.setText(f"License saved to {target}.")
        except OSError as error:
            QMessageBox.critical(window, "Could not save the file", str(error))

    def persist():
        try:
            save_config(
                {
                    **config,
                    "license": selection.currentData(),
                    "author": holder.text().strip(),
                }
            )
            status.setText("Defaults saved for the CLI and GUI.")
        except OSError as error:
            QMessageBox.critical(window, "Could not save defaults", str(error))

    append.clicked.connect(append_template)
    replace.clicked.connect(replace_template)
    holder.textChanged.connect(lambda: refresh())
    year.textChanged.connect(lambda: refresh())
    project.textChanged.connect(update_project)
    directory.editingFinished.connect(update_folder)
    browse.clicked.connect(browse_folder)
    filename.textChanged.connect(update_target)
    preview.textChanged.connect(update_actions)

    def copy_header():
        expression = combined_expression or spdx_expression([selection.currentData()])
        app.clipboard().setText(f"# SPDX-License-Identifier: {expression}")
        status.setText(f"Copied Python SPDX header for {expression}.")

    guide.clicked.connect(
        lambda: QMessageBox.information(window, "License guide", LICENSE_GUIDE)
    )
    header.clicked.connect(copy_header)
    combine.clicked.connect(combine_templates)
    search.textChanged.connect(filter_licenses)
    defaults.clicked.connect(persist)
    copy.clicked.connect(lambda: app.clipboard().setText(preview.toPlainText()))
    save.clicked.connect(export)
    update_folder()
    refresh()
    window.show()
    return app.exec()
