"""Shared tool invocation checks and JSON Schema constructors."""
from collections.abc import Callable
from dataclasses import dataclass
import json

from ..planner import obj


@dataclass(frozen=True)
class Tool:
    description: str
    input_schema: dict
    output_schema: dict
    run: Callable[[dict], dict]

    def definition(self, name, structured):
        result = {"name": name, "description": self.description, "inputSchema": self.input_schema}
        if structured:
            result["outputSchema"] = self.output_schema
        return result

    def call(self, args):
        missing = set(self.input_schema["required"]) - args.keys()
        if missing:
            raise ValueError("Missing arguments: " + ", ".join(sorted(missing)))
        if args.keys() - self.input_schema["properties"].keys():
            raise ValueError("Unexpected tool arguments. Check the input schema.")
        try:
            result = self.run(args)
            shapes = self.output_schema.get("oneOf", [self.output_schema])
            if not isinstance(result, dict) or sum(
                    set(shape["required"]) <= result.keys() <= shape["properties"].keys()
                    for shape in shapes) != 1:
                raise ValueError("Unexpected result from Whitescroll.")
            return result
        except (KeyError, TypeError, json.JSONDecodeError, RecursionError):
            raise ValueError("Incomplete or invalid result from Whitescroll.") from None


def text(limit, minimum=1):
    return {"type": "string", "minLength": minimum, "maxLength": limit}


def optional(schema, **fields):
    return {**schema, "properties": {**schema["properties"], **fields}}


def sequence(items, minimum, maximum):
    return {"type": "array", "items": items, "minItems": minimum, "maxItems": maximum}


def row(*fields):
    return {"type": "array", "minItems": len(fields), "maxItems": len(fields), "prefixItems": list(fields)}


def operation_schema(kinds):
    return {**obj(op={"type": "string", "enum": list(kinds)}, title=text(110), args={"type": "object"}),
            "oneOf": [{"properties": {"op": {"const": op}, "args": schema}} for op, schema in kinds.items()]}
