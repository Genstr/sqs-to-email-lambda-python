from __future__ import annotations

import re
from typing import List, Dict, Any


class SimpleVelocityRenderer:
    """A minimal subset Velocity-like renderer supporting the provided template pattern.

    Supported:
    - $subject variable replacement
    - #foreach( $item in $properties ) ... #end loops where $item appears inside loop body
    - $item inside loop expands to property key: value string for each dict in properties list
    - Escaping or complex expressions are NOT supported (not needed for this use case)
    """

    foreach_pattern = re.compile(r"#foreach\(\s*\$([a-zA-Z_][\w]*)\s+in\s+\$properties\s*\)(.*?)#end", re.DOTALL)

    def render(self, template: str, context: Dict[str, Any]) -> str:
        subject = context.get("subject", "")
        properties: List[Dict[str, Any]] = context.get("properties", []) or []

        # Replace foreach loops
        def foreach_repl(match: re.Match) -> str:
            var_name = match.group(1)
            body = match.group(2)
            rendered_items: List[str] = []
            for prop in properties:
                # Convert dict to single key-value line(s)
                parts = []
                for k, v in prop.items():
                    parts.append(f"{k}: {v}")
                item_str = ", ".join(parts)
                # Replace $item occurrences (variable name) inside body
                replaced = re.sub(rf"\${var_name}\b", item_str, body)
                rendered_items.append(replaced.strip())
            return "\n".join(rendered_items)

        rendered = re.sub(self.foreach_pattern, foreach_repl, template)
        # Replace $subject
        rendered = re.sub(r"\$subject\b", subject, rendered)
        # Clean possible extra blank lines
        return "\n".join(line for line in (l.rstrip() for l in rendered.splitlines()) if line.strip() or line == "")
