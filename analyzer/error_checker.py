# analyzer/error_checker.py
import clang.cindex
import tempfile
import os

def analyze_code(code):
    # Create a temporary file and write code into it
    with tempfile.NamedTemporaryFile(delete=False, mode='w', suffix='.c') as temp_file:
        temp_file.write(code)
        temp_file_path = temp_file.name

    # Parse the code using Clang
    index = clang.cindex.Index.create()

    # Specify the include paths (change to match your environment)
    include_paths = [
        '/usr/include',               # Linux default
        '/usr/local/include',         # For macOS, or in case of custom installations
        '/opt/homebrew/include',      # For Homebrew on macOS (if installed this way)
        '/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/include/c++/v1'  # For Xcode on macOS
    ]

    # Check for macOS system paths for SDK
    if os.uname().sysname == 'Darwin':
        include_paths.append('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include')

    # Adding the include paths to clang parse arguments
    args = ['-std=c99'] + [f'-I{path}' for path in include_paths]

    # For macOS, add the sysroot to ensure Clang finds system headers
    if os.uname().sysname == 'Darwin':
        args += ['-isysroot', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk']

    # Parse the C code using Clang
    translation_unit = index.parse(temp_file_path, args=args)

    # Map severity level to readable names
    severity_names = ["Ignored", "Note", "Warning", "Error", "Fatal"]

    # Collect diagnostic errors
    errors = []
    for diag in translation_unit.diagnostics:
        severity = diag.severity
        error = {
            "line": diag.location.line,
            "col": diag.location.column,
            "message": diag.spelling,
            "severity": severity,  # 1 = Warning, 2 = Error, etc.
            "type": severity_names[severity] if severity < len(severity_names) else "Unknown"
        }
        errors.append(error)

    # Cleanup the temporary file
    os.remove(temp_file_path)

    return errors
