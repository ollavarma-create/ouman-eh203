# Third-party software notice

Ouman EH-203 Manager source is MIT licensed. Binary candidates contain separate
Python, Qt/PySide6/Shiboken and other third-party components under their own terms.
The licenses directory contains metadata and available license files from the build
environment. The build-dependencies file records exact installed Python package versions.
Nuitka is used to compile the application; Qt shared libraries remain separate in the
standalone directory (inside the AppImage filesystem or Windows ZIP).

- Python: https://www.python.org/downloads/source/
- PySide6 and Shiboken: https://code.qt.io/cgit/pyside/pyside-setup.git/
- Qt 6 source and third-party attributions:
  https://download.qt.io/official_releases/qt/6.10/6.10.3/
  https://doc.qt.io/qt-6.10/licensing.html
  https://doc.qt.io/qt-6.10/qtpdf-licensing.html
- pySerial: https://github.com/pyserial/pyserial
- Nuitka: https://github.com/Nuitka/Nuitka
- Linux packaging: https://github.com/AppImage/appimagetool and
  https://github.com/AppImage/type2-runtime

Source for this application: https://github.com/ollavarma-create/ouman-eh203

Before publishing a public binary release, verify the actual bundled component
inventory, Qt/PDFium and other third-party attribution and source obligations,
and that recipients can replace the LGPL libraries as permitted by their licenses.
The package smoke test is not a license compliance audit. Manufacturer manuals
and private controller captures are not distributed.
