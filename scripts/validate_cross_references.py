from __future__ import annotations

import re
import sys
from pathlib import Path

from _ci_utils import (
    display_path,
    git_ls_files,
    masked_fenced_lines,
    read_text,
)

def main() -> int:
    valid_reqs = set()
    req_pattern = re.compile(r"APTS-[A-Z]{2}-[A-Z0-9]{3}")
    
    md_files = git_ls_files("*.md")
    standard_md_files = [f for f in md_files if Path(f).parts[0] == "standard"]
    
    for md_file in standard_md_files:
        # Fenced code blocks hold examples, not definitions or
        # references. A heading shown in an example must not make
        # its ID valid, and a placeholder ID in an example must
        # not be checked as a cross-reference.
        for _line_number, line in masked_fenced_lines(read_text(md_file)):
            # Match definitions like "## APTS-RP-001: Title"
            defs = re.findall(r"^#{2,4}\s+(APTS-[A-Z]{2}-[A-Z0-9]{3}):", line)
            valid_reqs.update(defs)
        
        # Only headings define a requirement. An ID in a table is a
        # reference to check, not a definition, so a typo in a table
        # cannot make itself valid.

    if not valid_reqs:
        print("Error: No requirements found to validate against.", file=sys.stderr)
        return 1

    failed = False
    for md_file in standard_md_files:
        for line_number, line in masked_fenced_lines(read_text(md_file)):
            refs = req_pattern.findall(line)
            for ref in refs:
                if ref not in valid_reqs:
                    print(f"Error in {display_path(md_file)}:{line_number}")
                    print(f"  Invalid cross-reference: {ref} is not a known requirement.")
                    failed = True

    if failed:
        print("Cross-reference validation failed.", file=sys.stderr)
        return 1
    
    print(f"Successfully validated cross-references against {len(valid_reqs)} known requirements.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
