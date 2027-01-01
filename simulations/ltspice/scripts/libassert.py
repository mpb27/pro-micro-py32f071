"""
libassertpy - A Python assertion library inspired by libassert (C++).

This library provides enhanced assertion functionality with detailed diagnostics, 
stack traces, and custom failure messages, replicating the style and features of 
libassert for C++ in Python.

This code was generated using AI assistance; see LICENSE for details.

@author     Mark Butowski
@date       2026.01.22
@license    MIT
@copyright  Copyright (c) 2026 - libassertpy contributors
"""

import sys
import inspect
import traceback
import os
import ast


def ASSERT(condition, message="", **diagnostics):
    if condition:
        return
    current_frame = inspect.currentframe()
    if current_frame is None or current_frame.f_back is None:
        filename = "<unknown>"
        lineno = 0
        funcname = "<unknown>"
        offending_lines = None
    else:
        frame = current_frame.f_back
        filename = frame.f_code.co_filename
        lineno = frame.f_lineno
        funcname = frame.f_code.co_name
        # Get source lines
        offending_lines = None
        try:
            source_lines, start_lineno = inspect.getsourcelines(frame)
            line_index = lineno - start_lineno
            if 0 <= line_index < len(source_lines):
                # Check if the source line is a complete Python statement
                accumulated = source_lines[line_index].strip()
                current_index = line_index + 1
                while current_index < len(source_lines):
                    try:
                        ast.parse(accumulated)
                        break
                    except SyntaxError:
                        accumulated += "\n" + source_lines[current_index]
                        current_index += 1
                offending_lines = source_lines[line_index : current_index + 1]
        except (OSError, TypeError):
            pass  # Fall back to default

    # Print header
    print(
        f"Assertion failed at {os.path.basename(filename)}:{lineno}: {funcname}(): {message}"
    )

    # Print statement
    if offending_lines is not None:
        for i, line in enumerate(offending_lines):
            prefix = ">>> " if i == 0 else "    "
            print(f"{prefix}{line.rstrip()}")
    else:
        print("    ASSERT(...)")

    # Extra diagnostics
    if diagnostics:
        print("Extra diagnostics:")
        for name, value in diagnostics.items():
            print(f"    {name} => {repr(value)}")

    # Stack trace
    print("Stack trace:")
    tb = traceback.extract_stack()[:-1]  # Exclude this function
    for i, frame_summary in enumerate(reversed(tb), 1):
        print(
            f"#{i} {os.path.basename(frame_summary.filename)}:{frame_summary.lineno} {frame_summary.name}()"
        )

    # Abort
    sys.exit(1)
