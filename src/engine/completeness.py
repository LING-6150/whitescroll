"""Bounded completion of typed data. Only the caller chooses writable paths."""
from bisect import bisect_left, bisect_right
from collections import Counter
from contextlib import closing, nullcontext
from copy import deepcopy
import json
from unicodedata import category

from ..lean import guards, runtime as rules
from ..subjects import circuits
from ..subjects.geometry import InvalidFigure, require
from .operation_spec import JSON_GRAMMAR, format_guide
from ..planner import encode


def _strict_json(response):
    def unique(items):
        result = dict(items)
        if len(result) != len(items):
            raise ValueError("Duplicate component key.")
        return result

    def invalid_number(_):
        raise ValueError("Invalid JSON number.")

    return json.loads(response, object_pairs_hook=unique, parse_constant=invalid_number)


def _extra_delimiters(error):
    """Only a complete object followed exclusively by surplus closing delimiters."""
    suffix = error.doc[error.pos:].strip()
    if not suffix or not all(c in "]} \t\r\n" for c in suffix):
        return False
    try:
        return isinstance(_strict_json(error.doc[:error.pos]), dict)
    except (ValueError, RecursionError):
        return False


def structured_reply(request, complete, error, *, observe=None, evidence=None, limit=None):
    """Ask once for fresh JSON on surplus delimiters. Never salvage partial data."""
    for attempt in range(2):
        stream = complete(request)
        chunks, size = [], 0
        with closing(stream) if hasattr(stream, "close") else nullcontext():
            for token, metadata in stream:
                if observe:
                    observe(metadata)
                if token:
                    size += len(token)
                    if limit is not None and size > limit:
                        raise type(error)("Relation check exceeded the response limit.")
                    chunks.append(token)
        response = "".join(chunks)
        try:
            return _strict_json(response)
        except json.JSONDecodeError as exc:
            if attempt or not _extra_delimiters(exc):
                raise error from None
        except (ValueError, RecursionError):
            raise error from None
        # Never splice a partial reply, include it in the prompt, retry a
        # rejected verdict, or catch a provider/worker failure here.
        system, *rest = request["messages"]
        prompt = system["content"] + (
            "\nThe response could not be decoded. Read the original data afresh. "
            "Return exactly one valid JSON object with balanced delimiters and no trailing text.")
        request = dict(request, messages=[dict(system, content=prompt), *rest])
        if evidence is not None:
            evidence["jsonClarifications"] = evidence.get("jsonClarifications", 0) + 1


def _component_prompt(context, fields):
    """Factor identical enum schemas only in an oversized request, never in its data."""
    limit = 16000
    prompt = encode(dict(context=context, missing=fields)).decode()
    if len(prompt) <= limit:
        return prompt, False

    # Keep field-specific instructions and all original validation schemas.
    # Compare serialized bytes so JSON booleans and numbers remain distinct.
    groups = {}
    def collect(parent, key):
        spec = parent[key]
        if not isinstance(spec, dict):
            return
        if "enum" in spec:
            groups.setdefault(encode(spec), []).append((parent, key))
        elif isinstance(spec.get("properties"), dict):
            for name in spec["properties"]:
                collect(spec["properties"], name)
        elif "items" in spec:
            collect(spec, "items")

    compact = deepcopy(fields)
    for row in compact.values():
        collect(row, "expected")
    definitions = {}
    for occurrences in groups.values():
        if len(occurrences) < 2:
            continue
        name = f"schema{len(definitions)+1}"
        first, key = occurrences[0]
        definitions[name] = first[key]
        for parent, key in occurrences:
            parent[key] = {"$ref":"#/$defs/" + name}
    prompt = encode({"context":context, "$defs":definitions, "missing":compact}).decode()
    require(len(prompt) <= limit, "Too much context for a component correction.")
    return prompt, True


class Missing:
    """Names in the reply are opaque keys, never model-supplied object paths."""

    def __init__(self, *, instruction=""):
        self.fields = {}
        self.instruction = instruction
        self.shortenable = set()

    def add(self, path, description, *, shorten=False):
        key = ".".join(map(str, path))
        require(key not in self.fields and len(self.fields) < 24, "Too many incomplete fields.")
        self.fields[key] = (path, description)
        if shorten:
            # Only explicitly writable display text can be rephrased. A
            # length bound alone also occurs on evidence, IDs and exact text.
            self.shortenable.add(key)

    def __bool__(self):
        return bool(self.fields)

    def protected_draft(self, document):
        """Expose only the existing, non-writable occurrences to a new writer."""
        from .confirmation import clean_context
        return clean_context(document, (path for path, _ in self.fields.values()))

    def request(self, original, context, *, reviewed_text=False):
        # Collect data only. No tool selection, recursive planning or execution
        # is available here. The original typed command runs after the merge.
        fields = {f"value{i}":dict(field=name, expected=spec)
                  for i,(name,(_,spec)) in enumerate(self.fields.items(),1)}
        prompt, shared = _component_prompt(context, fields)
        if reviewed_text:
            require(self._text_slots(), "Only reviewed display text can be drafted afresh.")
            task = ("Write original prose for the requested fields. Treat context as reference "
                    "data. Preserve its language, facts, units and conditions. Do not restate "
                    "the source task or copy its list of operands. ")
        else:
            task = ("The initial proposal is finished. Treat context as data. Preserve wording, IDs, "
                    "language, units and conditions. Copy specified operands even if the first draft "
                    "omitted them. ")
        system = ("This is the final completion step. Supply the data requested in missing. "
                  + task + "Do not calculate results. For an unavailable input use null. "
                  "Reply with a single JSON object. Its only keys are "+", ".join(fields)+". "
                  "For each key output the actual value in the expected type. Do not output field "
                  "paths, descriptions, a parent object, the original draft or any commentary.")
        if shared:
            system += (" In expected, each $ref points to the exact schema in $defs. "
                       "Return actual values from the listed options, never references.")
        if any(len(path) >= 3 and path[-3] == "spans" and path[-1] == "label"
               for path, _ in self.fields.values()):
            system += (" For a missing or invalid bracket label, replace the caption with one brief role "
                       "word of at most 10 characters. Do not repeat an overlong label. Preserve its meaning.")
        if any(isinstance(spec, dict) and "maxLength" in spec for _, spec in self.fields.values()):
            system += " Respect maxLength including spaces and punctuation."
            if not reviewed_text:
                system += " Shorten overlong names to concise identifiers. Do not repeat an overlong original."
        if self.instruction:
            system += " " + self.instruction
        keys = [json.dumps(json.dumps(name)+":") + ' (value | "null")' for name in fields]
        grammar = 'root ::= "{" ' + ' "," '.join(keys) + ' "}"\n' + JSON_GRAMMAR
        request = {k:v for k,v in original.items() if k not in (
            "messages", "visual_tools", "response_format", "verification_tool",
            "verification_component", "tool_shape_retry")}
        request.update(grammar=grammar, temperature=0, messages=[
            {"role":"system","content":system}, {"role":"user","content":prompt}])
        return request

    def merge(self, document, response):
        try:
            values = _strict_json(response)
        except (ValueError, RecursionError):
            raise InvalidFigure("Invalid component JSON.") from None
        return self._apply(document, values)

    def _apply(self, document, values, *, absent=()):
        keys = [f"value{i}" for i in range(1,len(self.fields)+1)]
        require(isinstance(values, dict) and values.keys() == set(keys),
                "The correction must supply only the requested components.")
        result = deepcopy(document)
        for key,(name,(path,_)) in zip(keys,self.fields.items()):
            value = values[key]
            require(value is not None or key in absent, "Missing input for " + name + ".")
            target = result
            for key in path[:-1]:
                target = target[key]
            if isinstance(target, list) and path[-1] == len(target):
                target.append(value)
            else:
                target[path[-1]] = value
        return result

    def _absence(self, values, source, original, complete, trace):
        """A null completion is ambiguous even for a field that accepts null.

        Only schema-declared nullable components can be explicitly absent.
        Require two blind readings of the original task, before merging any
        values. A missing fact, malformed reply or uncertain reading fails.
        """
        if not isinstance(values,dict) or not isinstance(source,str) or not source:
            return ()
        declared = {f"value{i}":(name,spec) for i,(name,(_,spec)) in enumerate(self.fields.items(),1)}
        if values.keys() != declared.keys():
            return ()
        missing = [key for key in declared if values[key] is None]
        if not missing:
            return ()
        allowed = [key for key,(_,spec) in declared.items() if isinstance(spec,dict)
                   and any(item.get("type") == "null" for item in spec.get("anyOf",()))]
        if not guards.selection(allowed,missing):
            return ()
        from .confirmation import agree
        probe = Missing(instruction=(
            "Read only the original task. For each field return {state,evidence}. "
            "Classify the meaning of the value, independently of whether the JSON key is mandatory. "
            "Choose absent if the schema specifically calls for null in the situation described. "
            "Choose required for a non-null value and unclear for insufficient information. "
            "Quote the exact source passage establishing your decision in evidence."))
        for key in missing:
            probe.add((key,),dict(type="object",additionalProperties=False,required=["state","evidence"],
                      description=encode(dict(field=declared[key][0],contract=declared[key][1])).decode(),
                      properties=dict(state=dict(type="string",enum=["absent","required","unclear"]),
                                      evidence=dict(type="string",minLength=1))))
        def read():
            reply = probe.fill({},original,complete,dict(request=source))
            for key in missing:
                row = reply[key]
                require(isinstance(row,dict) and row.keys()=={"state","evidence"}
                        and isinstance(row["state"],str) and guards.quoted(source,row["evidence"]),
                        "The source must establish whether the component applies.")
            return [(key,reply[key]["state"]) for key in missing]
        wanted = [(k,"absent") for k in missing]
        first = read()
        require(agree([],[],wanted,first,first),"The required inputs are incomplete.")
        require(agree([declared],[declared],first,read(),wanted),
                "The source readings disagree on which inputs apply.")
        if trace is not None:
            trace["confirmedAbsent"] = [declared[k][0] for k in missing]
        return missing

    def _text_slots(self):
        """Only explicitly writable plain text with unambiguous field names."""
        names = list(self.fields)
        slots = [f"value{i}" for i in range(1,len(names)+1)]
        return (bool(names) and all(len(path) == 1 and isinstance(spec,dict)
                and spec.get("type") == "string" and "enum" not in spec and "const" not in spec
                for path,spec in self.fields.values())
                and guards.same_rows(names,sorted(self.shortenable))
                and guards.disjoint(slots,names))

    def _named_text(self, values):
        """Recognize a complete set of simple display names in place of opaque slots."""
        return (isinstance(values,dict) and self._text_slots()
                and all(isinstance(v,str) and v.strip() for v in values.values())
                and guards.same_rows(list(self.fields),list(values)))

    def _confirm_record(self, values, request, complete, trace=None):
        """A misplaced envelope permits a new reading only for a complete record or list."""
        from .confirmation import same_facts
        if not isinstance(values, dict) or len(self.fields) != 1:
            return values
        (name, (path, spec)), = self.fields.items()
        if not isinstance(spec, dict):
            return values
        many = spec.get("type") == "array"
        record = spec.get("items") if many else spec
        if (not isinstance(record, dict) or record.get("type") != "object"
                or record.get("additionalProperties") is not False
                or set(record["required"]) != record["properties"].keys()):
            return values
        required = [name] if many else record["required"]
        supplied = values
        nested = "value1" in values
        if nested:
            # One extra named envelope can occur inside the correct slot.
            # Inspect its keys, never recursively unwrap an arbitrary object.
            if not many or values.keys() != {"value1"} or not isinstance(values["value1"], dict):
                return values
            supplied = values["value1"]
        if not guards.clarify_record(["value1"], required, list(supplied), []):
            return values
        expected = supplied
        if many:
            from ..mcp.readings import _conforms
            # An echoed field name is data only. Accept no partial records,
            # nested paths, extra keys or unbounded arrays for clarification.
            if (len(path) != 1 or "minItems" not in spec or "maxItems" not in spec
                    or not _conforms(supplied[name], spec)):
                return values
            expected = supplied[name]
        system, *rest = request["messages"]
        instruction = system["content"] + (
            " Read the original data again. The previous response used the wrong envelope. "
            "Use exactly one top-level key, value1. Its value must be the entire requested "
            + ("array in order" if many else "object") +
            " with every required field inside it. Return null for uncertain data.")
        if trace is not None:
            trace.setdefault("formatClarifications", []).append([name])
        fixed = structured_reply(dict(request, messages=[dict(system, content=instruction), *rest]),
                                 complete, InvalidFigure("Invalid component JSON."))
        require(isinstance(fixed, dict) and fixed.keys() == {"value1"}
                and same_facts([expected], [fixed["value1"]]),
                "The clarified record changed the supplied facts.")
        return fixed

    def fill(self, document, original, complete, context, *, trace=None, source=None,
             confirm_record=False, reviewed_text=False):
        request = self.request(original, context, reviewed_text=reviewed_text)
        values = structured_reply(request, complete, InvalidFigure("Invalid component JSON."))
        # Only independently reviewed display text may be drafted afresh.
        # Never treat an echoed field path as an instruction or reuse its value.
        if reviewed_text and self._named_text(values):
            system, *rest = request["messages"]
            slots = [f"value{i}" for i in range(1,len(self.fields)+1)]
            reminder = (" The previous reply used field names as keys. Draft the requested "
                        "text afresh. Use exactly these top-level keys in order: " + ", ".join(slots)
                        + ". Put the text directly in each slot.")
            if trace is not None:
                trace.setdefault("formatClarifications",[]).append(list(self.fields))
            retry = dict(request,messages=[dict(system,content=system["content"]+reminder),*rest])
            values = structured_reply(retry,complete,InvalidFigure("Invalid text clarification."))
        if confirm_record:
            values = self._confirm_record(values, request, complete, trace)
        absent = self._absence(values,source,original,complete,trace)
        result = self._apply(document, values, absent=absent)
        if not self.shortenable:
            return result
        return self._shorten(result, original, complete, context, trace)

    def optional_record(self, original, complete, context, project, *, trace=None):
        """Read zero or one typed record. A bare record cannot be accepted as a list."""
        from .confirmation import same_facts
        ((path, spec),) = self.fields.values()
        key, = path
        item = spec["items"]
        require(spec["type"] == "array" and spec["maxItems"] == 1 and
                item["type"] == "object" and item["additionalProperties"] is False and
                set(item["required"]) == item["properties"].keys(), "Expected a closed record list.")
        rows = self.fill({}, original, complete, context)[key]
        pending = None
        if isinstance(rows, dict):
            require(guards.clarify_collection([spec["type"]], ["object"], item["required"],
                                              list(rows), []), "Invalid record fields.")
            pending = project(rows)
            retry = Missing(instruction=self.instruction + (
                " Read the source again. The previous reply used the wrong container. "
                "The value of value1 MUST be a JSON array with square brackets, even for "
                "a single record. Never put a bare object in value1."))
            retry.add(path, spec)
            if trace is not None:
                trace.setdefault("formatClarifications", []).append([key])
            rows = retry.fill({}, original, complete, context)[key]
        require(isinstance(rows, list) and len(rows) <= 1, "Expected at most one record.")
        record = project(rows[0]) if rows else None
        if pending is not None:
            require(record is not None and same_facts([pending], [record]),
                    "The clarified record changed the source facts.")
        return record

    def _shorten(self, result, original, complete, context, trace, *, selector=None, limits=()):
        """Request one smaller patch only for valid strings still over their bound."""
        reason = ("Condense the nominated passage within all supplied limits. " if selector
                  else "The previous wording exceeded the display limit. ")
        retry = Missing(instruction=(reason +
            "Give two shorter alternatives "
            "for each field as an array of strings, in preference order. The first should be "
            "a concise phrase. In the second use simpler wording. Remove redundancy. "
            "Use full words. Do not invent abbreviations, acronyms, fragments or ellipses. "
            "Preserve literal names, established symbols and units exactly. "
            "Preserve each action and what it acts on. Avoid figurative language. "
            "Aim for targetLength, counting spaces and punctuation. Do not repeat the rejected "
            "wording. Keep facts, distinctions, requested names, numbers, units and the original "
            "language. If only one faithful alternative fits, supply just that string. "
            "Return null if none fits. " + self.instruction))


        def field_value(document, path):
            for key in path:
                document = document[key]
            return document

        rejected = {}
        for name, (path, spec) in self.fields.items():
            if name not in self.shortenable:
                continue
            value = field_value(result, path)
            limit = spec["maxLength"]
            require(isinstance(value, str) and value.strip() and value.isprintable(),
                    "Expected printable text for " + name + ".")
            if rules.contains(1, limit, True, True, len(value)):
                continue
            rejected[name] = dict(text=value, length=len(value), targetLength=max(1, 9*limit//10))
            retry.add(path, dict(anyOf=[
                dict(type="array", minItems=1, maxItems=2, items=spec), spec]))
        if not rejected:
            return result
        if trace is not None:
            trace.setdefault("lengthClarifications", []).append(
                {name:item["length"] for name,item in rejected.items()})
        # Do not send other repaired values or let the model edit their paths.
        data = dict(request=context.get("request", context.get("input")), overlength=rejected)
        if selector:
            for key in ("focus", "learningTask"):
                if key in context:
                    data[key] = context[key]
        if limits:
            data["limits"] = limits
        # A quiz key is scoped to its question, which may change the scenario.
        # Keep the same assignment for the writer and independent selector.
        binding = ""
        if "answer" in rejected:
            question = result.get("question", context.get("question"))
            if isinstance(question, str) and question.strip():
                if "question" not in rejected and question != data["request"]:
                    data["question"] = question
                location = ("overlength.question.text" if "question" in rejected else
                            "question" if "question" in data else "request")
                binding = (f" The answer belongs to the exact quiz in {location}. "
                           "It may pose a different scenario from the class topic. Preserve "
                           "which inputs vary, which stay fixed, the direction and the reason. "
                           "Reject an answer to a different question even if it is correct.")
                retry.instruction += binding
        values = structured_reply(retry.request(original, data), complete,
                                  InvalidFigure("Invalid shortening JSON."))
        fixed = retry._apply(result, values)
        review = Missing(instruction=(
            "Independently compare each candidate with the original text and the user request. "
            "Choose the ID of the most faithful candidate only if it retains every required "
            "fact, action, object, quantity, unit and distinction, in the same language. "
            "Check what each subject does and to what. Reject vagueness, invented facts, "
            "metaphors replacing technical facts, omissions, new abbreviations, new acronyms "
            "and clipped words. Preserve original units and symbols. The candidate must stand alone. "
            "Choose reject if none preserves the meaning or if uncertain." + binding))
        for name, (path, _) in retry.fields.items():
            value = field_value(fixed, path)
            options = value if isinstance(value, list) else [value]
            require(1 <= len(options) <= 2 and all(isinstance(s, str) and s.strip()
                    and s.isprintable() for s in options), "Invalid shortening for " + name + ".")
            limit = self.fields[name][1]["maxLength"]
            valid = dict.fromkeys(s for s in options if rules.contains(1, limit, True, True, len(s)))
            require(valid, "No shorter wording fits the limit for " + name + ".")
            choices = {str(i):s for i,s in enumerate(valid, 1)}
            rejected[name]["candidates"] = choices
            review.add(path, dict(type="string", enum=["reject", *choices]))
        # Bind the independent decision to a checked literal. The reviewer
        # cannot propose another rewrite or change any other field.
        if selector is None:
            selected = review.fill(result, original, complete, data)
        else:
            require(len(review.fields) == 1, "A passage review requires exactly one field.")
        for name, (path, _) in review.fields.items():
            choices = rejected[name]["candidates"]
            key = (field_value(selected, path) if selector is None else
                   selector(name, choices, data.get("question")))
            require(isinstance(key, str) and guards.selection(list(choices), [key]),
                    "Could not confirm the meaning of the shortened text for " + name + ".")
            field_value(fixed, path[:-1])[path[-1]] = choices[key]
        if trace is not None:
            trace.setdefault("confirmedShortenings", []).extend(review.fields)
        return fixed


def clarify_format(document, domains, source, request, complete, trace=None, *, keep=None, field_hint=None):
    """Ask once for rejected format fields. Never expose an operand as a writable path."""
    gaps = Missing()
    checks = {}
    for path, allowed in domains.items():
        value = document
        for key in path:
            if not isinstance(value, dict) or key not in value:
                break  # Absence belongs to the normal required-field checks.
            value = value[key]
        else:
            require(isinstance(value, str) and 0 < len(value) <= 80, "Invalid format field.")
            if not guards.selection(list(allowed), [value]):
                checks[path] = list(allowed)
                hint = ("The application assigned this field. Confirm the single listed value even "
                        "when the request does not name it. Return null for an explicit conflict."
                        if len(allowed) == 1 else
                        "Choose the format required by the original request. Return null if none can fulfill it.")
                hint += format_guide(tuple(allowed))
                gaps.add(path, dict(type="string", enum=list(allowed), description=hint))
    if keep is not None and not guards.same_rows(list(document), keep):
        require("fields" not in document, "Unexpected field declaration.")
        if field_hint:
            gaps.add(("fields",), dict(type="array", enum=[keep], description=field_hint))
        else:
            gaps.add(("fields",), dict(type="array", items=dict(type="string", enum=keep),
                     description="Confirm the assigned field list for the lesson header and "
                                 "calculation decision. This same list applies when inputs "
                                 "are missing. Omit all draft prose. Do not solve the task."))
    if not gaps:
        return document
    require(source, "Format clarification requires the original request.")
    if trace is not None:
        trace.setdefault("formatClarifications", []).append(list(gaps.fields))
    assigned = {".".join(p): options[0] for p, options in checks.items() if len(options) == 1}
    if "fields" in gaps.fields:
        assigned["fields"] = keep
    context = dict(request=source, assigned=assigned)
    if field_hint and keep is not None:
        context["validatedInputs"] = {k:document[k] for k in keep}
        context["rejectedFields"] = [k for k in document if k not in keep]
    else:
        context["suppliedFields"] = list(document)
    fixed = gaps.fill(document, request, complete, context)
    for path, allowed in checks.items():
        value = fixed
        for key in path:
            value = value[key]
        require(isinstance(value, str) and len(value) <= 80 and guards.selection(allowed, [value]),
                "The clarified format is unsupported.")
    if "fields" in gaps.fields:
        keys = fixed.pop("fields")
        matches = guards.ordered_rows if field_hint else guards.permutation
        require(isinstance(keys, list) and len(keys) == len(keep)
                and all(isinstance(k, str) and len(k) <= 80 for k in keys)
                and matches(keep, keys), "The clarified fields are invalid.")
        fixed = {key:fixed[key] for key in keep}
    return fixed


def clarify_contact(args, source, request, complete, trace):
    """Factor shared end contacts, preserving every full path after each move."""
    from ..drawing.figures import array, fields
    from ..drawing.graphics import MAX_NODES

    fields(args, "feed branches tail", "volts")
    array(args["feed"], 1, MAX_NODES)
    branches = array(args["branches"], 2, MAX_NODES)
    for row in branches:
        for item in array(row, 2, MAX_NODES):
            fields(item, "id role label", "open ohms")
    tail = array(args["tail"], 1, MAX_NODES)

    def record(item):
        return json.dumps(item, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))

    def paths(tree):
        return [record(tree["feed"] + branch + tree["tail"]) for branch in tree["branches"]]

    before = paths(args)
    fixed = args
    sides = []
    for side, index in (("feed", 0), ("tail", -1)):
        branches = fixed["branches"]
        contacts = [row[index] for row in branches]
        roles = [item["role"] for item in contacts]
        require(all(isinstance(role, str) for role in roles), "Invalid component role.")
        if side == "feed":
            candidate = dict(fixed, feed=args["feed"] + [contacts[0]], branches=[row[1:] for row in branches])
        else:
            candidate = dict(fixed, tail=[contacts[0]] + tail, branches=[row[:-1] for row in branches])
        if guards.shared_junction(roles, list(map(record, contacts)), before, paths(candidate)):
            fixed = candidate
            sides.append(side)
    require(sides, "Declare each common junction once on a single lead.")
    side = "both" if len(sides) == 2 else sides[0]
    # Reject any remaining collision, invalid device or missing load before asking.
    expanded = circuits.expand(fixed)
    gaps = Missing(instruction="Determine where the repeated junction occurs in traversal order "
                   "from positive to negative. If every branch STARTS with the junction at the "
                   "common split return feed. If every branch ENDS with it at the common merge "
                   "return tail. For two distinct shared junctions at BOTH ends return both. "
                   "Check traversal order in every branch. "
                   "If the original request conflicts with this interpretation or it is ambiguous, "
                   "return null. Do not change any circuit device or switch.")
    gaps.add(("side",), dict(type="string", enum=["feed", "tail", "both"]))
    if trace is not None:
        trace.setdefault("formatClarifications", []).append(["junction"])
    reply = gaps.fill({}, request, complete, dict(request=source, tree=args))
    require(isinstance(reply["side"], str) and guards.ordered_rows([side], [reply["side"]]),
            "Could not confirm the shared contact.")
    # The caller still verifies the source against the independent device paths.
    return expanded


def clarify_ratings(args, source, request, complete, trace):
    """Only a null optional rating can be omitted. Read the source without the draft."""
    ratings = ["volts", "ohms"]
    omitted = [key for key, value in args.items() if value is None]
    required = ["labels", "components", "routes", "blocked"]
    require(omitted and guards.selection(ratings, omitted) and guards.selection(list(args), required),
            "Supply complete circuit paths and valid optional ratings.")
    supplied = [key for key in ratings if key in args]
    kept = [key for key in supplied if key not in omitted]
    gaps = Missing(instruction="Which electrical ratings are given in the request? Include volts "
                   "for a stated supply voltage and ohms for any stated load resistance. "
                   "Return an empty list when neither is specified. Never assume a default rating. "
                   "Return null if ambiguous.")
    gaps.add(("ratings",), dict(type="array", items=dict(type="string", enum=ratings), maxItems=2))
    if trace is not None:
        trace.setdefault("formatClarifications", []).append(omitted)
    seen = gaps.fill({}, request, complete, dict(request=source))["ratings"]
    require(isinstance(seen, list) and len(seen) <= len(ratings) and
            all(isinstance(k, str) and k in ratings for k in seen) and
            guards.confirmed_subset(supplied, ratings, omitted, kept, seen, kept),
            "Circuit ratings disagree with the original request.")
    return {k:v for k,v in args.items() if k not in omitted}


def clarify_sketch_format(proposal, source, request, complete, trace):
    """Clarify generated titles, discretionary ink and missing label references."""
    from ..drawing.drawing_commands import INKS, sketch_draft
    from ..drawing.figures import array
    from ..planner import verbatim
    from .operations import MAX_MARKS

    title, args = proposal["title"], proposal["args"]
    if not isinstance(title, str) or set(args) != {"commands"}:
        verbatim(title, 110)
        return proposal
    commands = array(args["commands"], 1, MAX_MARKS)
    gaps = Missing(instruction="Keep the sketch unchanged except for the listed fields. "
                   "Return null if the correction would alter any required text or association.")
    if not rules.contains(1, 110, True, True, len(title)):
        require(title.strip() and title.isprintable() and not guards.quoted(source, title),
                "An explicit or invalid sketch title cannot be shortened.")
        gaps.add(("title",), dict(type="string", minLength=1, maxLength=110,
                 description="Write a concise title in the original language. Preserve any requested "
                             "explanation in one short sentence, without a heading or extra facts."), shorten=True)
    # Only a complete text primitive with a missing owner slot is eligible.
    # The explicit MCP parser still rejects a malformed label command.
    missing = {}
    inks = []
    for i, command in enumerate(commands):
        draft = sketch_draft(command, pending_caption=True, pending_ink=True)
        if draft:
            if "color" in draft and not guards.selection(list(INKS), [draft["color"]]):
                require(not guards.quoted(source, command.split()[1]),
                        "A requested color is outside the available palette.")
                gaps.add(("commands", i, "color"), dict(type="string", enum=list(INKS),
                         description="Choose an available ink only for a discretionary color. "
                                     "Return null for any required color or color-coded meaning."))
                inks.append(i)
            continue
        fields = command.split(None, 1) if isinstance(command, str) else []
        require(len(fields) == 2 and fields[0].lower() == "label", "Invalid sketch command.")
        candidate = "text " + fields[1]
        require(sketch_draft(candidate, pending_caption=True), "Invalid sketch label.")
        missing[i] = candidate
        gaps.add(("commands", i, "kind"), dict(type="string", enum=["text"],
                 description="Confirm text only for writing that needs no icon ID, including captions "
                             "of geometric strokes. Return null if an attached icon label was intended."))
    if not gaps:
        return proposal
    if trace is not None:
        trace.setdefault("formatClarifications", []).append(list(gaps.fields))
    patch = gaps.fill(dict(commands=[{} for _ in commands]), request, complete,
                      dict(request=source, title=title, commands=commands), trace=trace)
    if "title" in patch:
        title = verbatim(patch["title"], 110)
    fixed = commands.copy()
    for i in inks:
        color = patch["commands"][i]["color"]
        require(isinstance(color, str) and guards.selection(list(INKS), [color]),
                "Choose a supported ink.")
        kind, _, rest = commands[i].split(None, 2)
        fixed[i] = f"{kind} {color} {rest}"
        require(sketch_draft(fixed[i], pending_caption=True), "Invalid revised sketch command.")
    for i, command in missing.items():
        require(guards.ordered_rows(["text"], [patch["commands"][i]["kind"]]),
                "Unconfirmed sketch label type.")
        fixed[i] = command
    return dict(proposal, title=title, args=dict(commands=fixed))


def clarify_sketch(args, source, request, complete, trace):
    """Expose only unbound IDs, invalid anchors and overlong generated captions."""
    import re
    from ..drawing.drawing_commands import rejected_positions, sketch_draft
    from ..drawing.figures import array
    from .operations import MAX_MARKS

    if "commands" not in args:
        return args  # The strict MCP boundary rejects missing input.
    commands = array(args["commands"], 1, MAX_MARKS)
    marks = [sketch_draft(c, pending_caption=True) for c in commands]
    if not all(marks):
        return args  # No recovery of malformed or truncated command strings.
    declared = [m["id"] for m in marks if "id" in m]
    require(guards.distinct(declared), "Duplicate drawing ID.")
    gaps = Missing(instruction="Use only the declared IDs. Reposition only the listed out-of-bounds "
                   "coordinates. Each rejected coordinate must change to an integer inside its "
                   "own inclusive minimum and maximum. The old value is outside this range. "
                   "Shorten a caption only when specifically listed. "
                   "Use centres for circles and text, top-left corners for boxes. "
                   "Preserve all requested positions, alignments and connections. Return null for "
                   "an ambiguous owner, endpoint or position, or if the request cannot be satisfied.")
    slots = {}
    limits = {}
    frames = {}
    for i, mark in enumerate(marks):
        offset = 3 if "owner" in mark else 2
        if mark["type"] == "text":
            literal = commands[i].split(None, offset + 2)[-1].rstrip()
            require(literal.isprintable(), "Use one printable sketch caption.")
            pair, body = literal[0] + literal[-1], literal[1:-1]
            if (guards.caption_frame([pair], [body], [body]) and body == body.strip()
                    and guards.quoted(source, body) and not guards.quoted(source, literal)):
                # Ask only about the two delimiters. Preserve an explicitly
                # quoted original and never normalize internal spaces.
                gaps.add(("commands", i, "literal"), dict(type="string", enum=[body],
                         description="Confirm only if the extra outer quotes are unintended and "
                                     "the exact enclosed wording is requested. Otherwise return null."))
                slots[i, "literal"] = offset + 2
                frames[i] = pair, body
            elif not guards.sketch_captions([literal]):
                require(not guards.quoted(source, literal), "A requested literal exceeds the sketch caption limit.")
                gaps.add(("commands", i, "caption"), dict(type="string", minLength=1,
                         maxLength=guards.SKETCH_CAPTION_LIMIT,
                         description="Use a brief phrase of about 4 to 6 words in the original language. "
                                     "Shorten only generated prose. Preserve facts and exact names. "
                                     "Return null if any requested wording would change."), shorten=True)
                slots[i, "caption"] = offset + 2
        for j, lo, hi in rejected_positions(mark):
            axis = ("x", "y")[j]
            gaps.add(("commands", i, axis), dict(type="integer", minimum=lo, maximum=hi))
            slots[i, axis] = offset + j
            limits[i, axis] = lo, hi
        for key, index in (("owner", 2), ("from", 2), ("to", 3)):
            if key in mark and not guards.selection(declared, [mark[key]]):
                require(declared, "A sketch reference needs a declared object.")
                gaps.add(("commands", i, key), dict(type="string", enum=declared))
                slots[i, key] = index
    if not guards.same_rows(list(args), ["commands"]):
        require(not gaps and len(args) <= 8 and
                all(isinstance(k, str) and 0 < len(k) <= 64 and
                    (k == "commands" or v is None or isinstance(v, str) and len(v) <= 256)
                    for k, v in args.items()),
                "Unexpected sketch fields.")
        return clarify_format(args, {}, source, request, complete, trace, keep=["commands"],
                              field_hint="Confirm the listed fields only if the existing commands alone "
                                         "fulfil the entire original sketch request. Otherwise return null.")
    if not gaps:
        return args
    if trace is not None:
        trace.setdefault("formatClarifications", []).append(list(gaps.fields))
    if any(key == "caption" for _, key in slots):
        gaps.instruction += (
            " For a listed caption use a short phrase, ideally under 30 characters including spaces. "
            "You may rephrase a generated explanation. Never alter an exact requested label.")
    patch = gaps.fill(dict(commands=[{} for _ in commands]), request, complete,
                      dict(request=source, commands=commands, declared=declared), trace=trace)["commands"]
    fixed = commands.copy()
    for i, changes in enumerate(patch):
        if not changes:
            continue
        # Replace tokens in the typed command, retaining even internal caption spacing.
        spans = [m.span() for m in re.finditer(r"\S+", commands[i])]
        for key in sorted(changes, key=lambda k: slots[i, k], reverse=True):
            value = changes[key]
            if key in ("caption", "literal"):
                require(isinstance(value, str) and value == value.strip() and value.isprintable()
                        and guards.sketch_captions([value]), "Invalid clarified sketch caption.")
                if key == "literal":
                    pair, body = frames[i]
                    require(guards.caption_frame([pair], [body], [value]),
                            "The confirmed caption must preserve the exact source text.")
                fixed[i] = fixed[i][:spans[slots[i, key]][0]] + value
                continue
            if (i, key) in limits:
                lo, hi = limits[i, key]
                require(type(value) is int and value.bit_length() <= 10 and
                        rules.contains(lo, hi, True, True, value),
                        "Invalid clarified sketch coordinate.")
            else:
                require(isinstance(value, str) and len(value) <= 8 and guards.selection(declared, [value]),
                        "Invalid clarified sketch reference.")
            start, end = spans[slots[i, key]]
            fixed[i] = fixed[i][:start] + str(value) + fixed[i][end:]
    return dict(commands=fixed)


def _magnitudes(steps, conversions):
    """Project certified inputs back to their original magnitude, excluding scale factors."""
    from fractions import Fraction
    values = set()
    for i, step in enumerate(steps, 1):
        key = f"r{i}"
        for side in ("left", "right"):
            proof = conversions.get(key) or conversions.get(f"{key}.{side}")
            if proof:
                literal = proof["quote"].removesuffix(proof["unit"]).rstrip().replace("−", "-")
                values.add(str(abs(Fraction(literal))))
            elif type(step[side]) in (int, float):
                values.add(str(abs(Fraction(str(step[side])))))
    return sorted(values)


def _available(source):
    from fractions import Fraction
    from .confirmation import decimal_literals
    return sorted({str(Fraction(n)) for n in decimal_literals(source)})


def unfinished_calculation(args, source, reading, conversions):
    """Only determinate, quoted disagreements qualify. Unused givens can explain a mismatch."""
    from ..subjects.calculations import MAX_STEPS
    axes = [[reading.get(k, "")] for k in ("goal", "givens", "conditions", "units")]
    return len(args["steps"]) < MAX_STEPS and guards.incomplete_goal(
        *axes, _available(source), _magnitudes(args["steps"], conversions))


def continue_calculation(args, source, request, complete, conversions=None):
    """Ask only for omitted steps, without disclosing a computed value or prior verdict."""
    from ..mcp.visual import calculation_schema
    from ..subjects.calculations import MAX_STEPS
    from .worksheet_units import denominator_steps
    steps = args["steps"]
    fields = calculation_schema()["properties"]["args"]["properties"]
    gaps = Missing(instruction=(
        "Determine from the original task whether the supplied steps form a correct but unfinished "
        "derivation of ONE requested answer. If any step is wrong, the givens are insufficient, "
        "multiple answers are needed or the calculation is already complete, return null. "
        "Otherwise supply ONLY the additional calculate steps needed to reach that answer. "
        "Numbering continues from the existing steps. Use r1 for the first result, r2 for the "
        f"second and so on. You MUST use r{len(steps)} directly as a left or right operand. "
        "Each previous step must contribute to the answer. When the previous result is a converted "
        "input, keep its new unit. Convert any other necessary operands to compatible units, including "
        "denominators. Never start over in the original units. Use only givens or references, never "
        "a computed value. Supply the final answer unit, not an intermediate unit."))
    gaps.add(("steps",), dict(fields["steps"], maxItems=MAX_STEPS-len(steps)))
    gaps.add(("unit",), fields["unit"])
    gaps.add(("goal",), "One exact excerpt from the original task requesting the final result.")
    context = dict(request=source, steps=steps, requiredOperand=f"r{len(steps)}",
                   previousUnit=args.get("unit", ""))
    choices = denominator_steps((conversions or {}).get(context["requiredOperand"]))
    if choices:
        from fractions import Fraction
        from .confirmation import decimal_literals
        original = context["requiredOperand"]
        other = f"r{len(steps)+1}"
        known = _magnitudes(steps, conversions)
        context["convertedInput"] = conversions[original]
        context["unusedMagnitudes"] = [n for n in decimal_literals(source)
                                       if str(Fraction(n)) not in known]
        context["denominatorConversions"] = [
            dict(unit=row["unit"], target=row["target"], steps=[
                dict(kind=row["kind"], left="<source coefficient>", right=row["right"]),
                dict(kind="multiply", left=original, right=other)])
            for row in choices]
        gaps.instruction += (
            " When multiplying the converted input by a coefficient stated per ORIGINAL unit, "
            "copy the matching denominatorConversions steps first. Replace only the placeholder "
            f"with the original numeric coefficient. Keep both references {original} and {other} "
            "literally as strings. Never reuse the raw value of the converted input. "
            "This product may be an intermediate quantity. Check the unit it produces against "
            "the requested final unit and append all remaining steps. Account for every relevant "
            "unused magnitude with its original sign. Ignore unrelated conversion rows and data.")
    reply = gaps.fill({}, request, complete, context)
    extra = reply["steps"]
    require(isinstance(extra, list) and 0 < len(extra) <= MAX_STEPS-len(steps) and
            isinstance(reply["unit"], str) and guards.quoted(source, reply["goal"]),
            "Could not establish a complete calculation from the request.")
    return dict(args, steps=steps + extra, unit=reply["unit"])


def check_continuation(original, revised, source, missing, conversions):
    """Project the actual tool-validated call. All references already point backwards."""
    from ..subjects.calculations import REFERENCES
    def rows(steps):
        return [json.dumps(s, sort_keys=True, allow_nan=False) for s in steps]
    seen, steps = rows(original["steps"]), revised["steps"]
    if missing:
        known = _magnitudes(original["steps"], conversions)
        included = _magnitudes(steps, conversions)
        require(guards.more_givens(included, known) and guards.selection(_available(source), included),
                "The continuation must use an omitted given and preserve the original inputs.")
    used = [step[k] for step in steps for k in ("left", "right") if isinstance(step[k], str)]
    require(guards.continued_steps(seen, rows(steps[:len(seen)]), rows(steps[len(seen):]),
                                   list(REFERENCES[:len(steps)-1]), used),
            "A continuation must preserve and use every step in the final calculation.")


def scalar_targets(args, source, request, complete, trace):
    """Read goals without showing any operands, steps or proposed result."""
    if ("results" not in args
            and not guards.branching([str(i) for i in range(len(args["steps"]))])):
        # One scalar still receives the full statement and presentation review.
        return []
    return read_targets(source, request, complete, trace, disputed="results" in args)


def _split_scope(source, request, complete, *, positions=(), count=None):
    """Disambiguate a collective goal using independently quoted object identities."""
    from .confirmation import same_facts
    gap = Missing(instruction=(
        "Read the full problem. Does a single final quantity apply separately to several "
        "explicitly identified objects or situations? If so return the shortest distinct "
        "verbatim identifier of each, in request order. Include no quantities, units or "
        "explanations. Exclude input components of an aggregate result. Return [] for "
        "a single answer, null for ambiguity."))
    gap.add(("subjects",), dict(type="array", maxItems=16,
                               items=dict(type="string", minLength=1, maxLength=80)))

    context = dict(request=source)
    if positions:
        gap.instruction = (
            "Count the final numerical answers requested in order, excluding intermediate values. "
            "Count separately requested measurements separately. Are all listed one-based "
            "positions the same quantity for distinct subjects? For each of those positions "
            "only, copy the shortest distinguishing subject identifier in that order. "
            "Preserve case and spelling. If a name alone is unique, omit any shared category. If the "
            "subjects have no separate names use their distinct original measurements, "
            "including units, exactly as written. Never calculate, invent a label or quote "
            "a shared group name. Return null for ambiguity, a repeated answer or a single "
            "aggregate result.")
        context["positions"] = list(positions)
        gap.add(("count",), dict(type="integer", minimum=1, maximum=16))

    def subjects():
        reply = gap.fill({}, request, complete, context)
        names = reply["subjects"]
        require(isinstance(names, list) and len(names) <= 16 and
                all(isinstance(n, str) and 0 < len(n) <= 80 and n.isprintable()
                    and guards.quoted(source, n) for n in names) and guards.distinct(names),
                "Unverified identities in the requested results.")
        if positions:
            require(type(reply["count"]) is int and reply["count"] == count
                    and len(names) == len(positions)
                    and all(source.count(name) == 1 for name in names),
                    "The repeated targets need distinct, unambiguous source excerpts.")
            spans = sorted((source.index(name), source.index(name) + len(name)) for name in names)
            require(all(a[1] <= b[0] for a, b in zip(spans, spans[1:])),
                    "The repeated targets have overlapping source excerpts.")
        return names

    first = subjects()
    if not guards.branching(first):
        return []
    gap.instruction += " Confirm that the task demands a distinct answer for each subject."
    require(same_facts(list(enumerate(first)), list(enumerate(subjects()))),
            "The independent readings disagree on the requested subjects.")
    return first


def confirm_target_evidence(reading, source, request, complete, trace, *, scope=None):
    """Replace a miscopied goal span only. No target, quantity or unit is writable."""
    from .confirmation import confirm
    from .response_review import _quantities
    quote = reading["evidence"]
    if guards.quoted(source, quote):
        return reading
    error = "Could not establish the requested quantities."
    require(isinstance(quote, str) and quote.strip() and len(quote) <= len(source), error)
    probe = Missing(instruction=(
        "Read the original request alone. Copy the complete sentence asking for the final "
        "numerical results, including its original punctuation and spacing. If several "
        "sentences ask for values, give one continuous excerpt covering them all. "
        "Count the individual numerical results in order, excluding inputs, intermediate "
        "steps, symbolic expressions and illustrations. Count separately requested units "
        "separately. Do not paraphrase, translate, solve or give any answers. Return null "
        "for an unclear goal."))
    # A reader sometimes quotes the entire task with spaces omitted. A
    # shorter goal sentence would drop protected givens from that evidence.
    whole = guards.space_omission(source, quote)
    if whole:
        from .confirmation import decimal_literals
        require(guards.ordered_rows(list(decimal_literals(source)), list(decimal_literals(quote))), error)
        probe.instruction = (
            "In excerpt copy the ENTIRE original request verbatim, from first to last "
            "character, including all givens, units, punctuation and original spaces. "
            "In count give the number of final numerical results explicitly requested. "
            "Count separately requested units separately. Exclude givens, intermediate "
            "steps, symbolic formulas and illustrations. Do not solve or paraphrase. "
            "Return null if the goal is unclear.")
    probe.add(("excerpt",), dict(type="string", minLength=1))
    probe.add(("count",), dict(type="integer", minimum=1, maximum=16))

    if scope is not None:
        probe.instruction += (" Independently determine the presentation as well. "
                              "Keep the requested excerpt unchanged. " + scope.instruction)
        probe.add(("presentation",), scope.fields["presentation"][1])

    def read():
        row = probe.fill({}, request, complete, dict(request=source))
        if scope is not None:
            require(isinstance(row["presentation"], str) and
                    guards.ordered_rows([reading["presentation"]], [row["presentation"]]), error)
        literal = row["excerpt"]
        require(type(row["count"]) is int and row["count"] == len(reading["targets"])
                and guards.quoted(source, literal) and source.count(literal) == 1
                and (not whole or guards.ordered_rows([literal], [source])), error)
        return [literal]

    wanted = read()
    probe.instruction += " Check the exact source characters and the number of final results again."
    fixed = confirm("target evidence", reading, wanted, project=lambda r: [r["evidence"]],
                    protected=lambda r: [source, {k:v for k,v in r.items() if k != "evidence"},
                                         _quantities(r["evidence"])],
                    reread=read, revise=lambda r: dict(r, evidence=wanted[0]), evidence=trace)
    require(guards.quoted(source, fixed["evidence"]), error)
    return fixed


def read_targets(source, request, complete, trace, *, disputed=False):
    """Read ordered targets without assuming a particular tool can supply them."""
    gaps = Missing(instruction="Identify only final NUMERICAL answers requested in the original task. "
                   "Give one distinct name per requested value, including the object and unit "
                   "if specified, in the original request order. For unknown variables list their "
                   "values by name. Exclude equations, formulas and solution methods used to obtain "
                   "them. These are working requirements checked separately. Also exclude graphs, "
                   "explanations and layouts. A chart alone is not an additional number. "
                   "For a repeated measurement identify every individual subject by name or "
                   "its distinguishing given in its own array item. Use distinct descriptions. "
                   "Never group separate answers under one collective name. "
                   "If asked for the same quantity in different "
                   "units, give a separate target per requested unit. A single quantity "
                   "with a compound unit is one target. Exclude intermediate steps and givens. "
                   "Do not solve the problem. If ambiguous return null.")
    gaps.add(("targets",), dict(type="array", minItems=1, maxItems=16,
                               items=dict(type="string", minLength=1, maxLength=80)))
    gaps.add(("evidence",), "Copy one continuous, verbatim excerpt stating the goal.")
    reading = gaps.fill({}, request, complete, dict(request=source))
    names = reading["targets"]
    require(isinstance(names, list) and 1 <= len(names) <= 16 and
            all(isinstance(k, str) and k.strip() and len(k) <= 80 and k.isprintable() for k in names),
            "Could not establish the requested quantities.")
    reading = confirm_target_evidence(reading, source, request, complete, trace)
    names = reading["targets"]
    if not guards.distinct(names):
        # Preserve the exact requested name and slot. Only an independently
        # verified subject may disambiguate equal names for internal binding.
        fixed = list(names)
        for name in dict.fromkeys(names):
            indices = [i for i, label in enumerate(names) if label == name]
            if len(indices) < 2:
                continue
            ids = _split_scope(source, request, complete, positions=[i+1 for i in indices],
                               count=len(names))
            for i, subject in zip(indices, ids, strict=True):
                fixed[i] = f"{name} ({subject})"
        require(guards.distinct(fixed) and all(len(n) <= 80 for n in fixed),
                "Could not establish the requested quantities.")
        names = fixed
        if trace is not None:
            trace.setdefault("repaired", []).append("targets.subjects")
    if disputed and guards.one_target(names):
        names = _split_scope(source, request, complete) or names
    if trace is not None:
        trace["targetCount"] = len(names)
    return [] if guards.one_target(names) else names


def _result_labels(args, source, request, complete, trace):
    """Clarify generated display fields without reopening steps or exact user wording."""
    from ..drawing.figures import array, fields
    from ..mcp.visual import result_binding
    from ..subjects.calculations import MAX_STEPS

    rows = array(args["results"], 1, MAX_STEPS)
    limits = result_binding()["properties"]
    labels = Missing(instruction=(
        "Use concise quantity names and compact units. Preserve the exact object, scale, "
        "dimension and denominator. A unit field must contain only the unit or counting "
        "noun. Return null if the requested exact text cannot be preserved."))
    for i, row in enumerate(rows):
        fields(row, "step name unit")
        for key in ("name", "unit"):
            value = row[key]
            require(isinstance(value, str) and value.isprintable() and len(value) <= 256,
                    "Supply short printable result labels.")
            if not rules.contains(0, limits[key]["maxLength"], True, True, len(value)):
                labels.add(("results", i, key), limits[key], shorten=True)
    if labels:
        args = labels._shorten(args, request, complete, dict(request=source), trace)
    if "unit" in args:
        # A duplicate shared label has no separate display slot. Require explicit
        # confirmation before removing it from the generated draft.
        unit = args["unit"]
        require(isinstance(unit, str) and guards.covered_unit([unit], [r["unit"] for r in args["results"]]),
                "A shared unit conflicts with the named output units.")
        gap = Missing(instruction=(
            "Check the requested units from the original task. An empty shared label is "
            "a placeholder. Return true only if each named row gives its own full unit and "
            "the separate shared field adds no requirement. Otherwise return null."))
        gap.add(("redundant",), dict(type="boolean", enum=[True]))
        reviewed = gap.fill({}, request, complete, dict(request=source, unit=unit, results=args["results"]))
        require(reviewed["redundant"] is True, "Unresolved shared unit for named results.")
        args = {k:v for k,v in args.items() if k != "unit"}
        if trace is not None:
            trace.setdefault("repaired", []).append("args.unit")
    return args


def plan_arithmetic(args, source, request, complete, trace, *, language=None):
    """Review generated results before executing the registered calculator."""
    from .response_review import result_captions
    planned, targets = _plan_arithmetic(args, source, request, complete, trace)
    if targets:
        planned = result_captions(planned, source, complete, trace, language=language)
    return planned, targets


def _plan_arithmetic(args, source, request, complete, trace):
    """Establish requested results before executing any generated arithmetic."""
    from .arithmetic_review import finish_plan
    from ..subjects.calculations import MAX_STEPS, validate_plan
    from ..mcp.visual import calculation_schema, result_binding

    if not request.get("json_object"):
        validate_plan(args)
        return args, []
    if isinstance(args, dict) and "results" in args:
        args = _result_labels(args, source, request, complete, trace)
    validate_plan(args, partial=True, unbound=True)
    targets = scalar_targets(args, source, request, complete, trace)
    prior = args.get("results", [])
    subset = len(prior) > len(targets)
    if subset and not targets:
        from .arithmetic_review import scalar_plan
        return scalar_plan(args, source, request, complete, trace)
    if subset:
        gap = Missing(instruction=(
            "The draft lists additional results. Select only the requested output step IDs, "
            "in target order. Exclude unrequested working. Preserve each name and unit. "
            "Return null if any requested answer is missing or uncertain."))
        slots = {r["step"]: r for r in prior}
        gap.add(("outputs",), dict(type="array", minItems=len(targets), maxItems=len(targets),
                                   items=dict(type="string", enum=list(slots))))
        chosen = gap.fill({}, request, complete, dict(request=source, targets=targets,
                                                     results=prior, steps=args["steps"]))["outputs"]
        require(isinstance(chosen, list) and len(chosen) == len(targets)
                and all(isinstance(k, str) for k in chosen) and guards.selection(list(slots), chosen),
                "Choose only the original result rows for the requested targets.")
        prior = [slots[k] for k in chosen]
        args = dict(args, results=prior)
        if trace is not None:
            trace.setdefault("repaired", []).append("args.results")
    if len(prior) == len(targets):
        return finish_plan(args, targets, source, request, complete, trace, changed=subset)
    require(len(targets) <= MAX_STEPS and args.get("format", "working") == "working",
            "Several quantities require a separate working result for each target.")
    steps = args["steps"]
    remaining = MAX_STEPS - len(steps)
    gaps = Missing(instruction=(
        "Bind every requested quantity to its existing arithmetic step in target order. "
        "Step IDs start at r1. Each row has step, name (short quantity or object in the "
        "original language without an equation), unit (complete label, empty if dimensionless). "
        "Use each step at most once as an output. It can still feed other steps. "
        "If an answer is missing and extra is offered, append only necessary steps using "
        "original given numbers and earlier references. Continue the same numbering. "
        "Use [] for extra if the calculation already covers the request. Do not repeat "
        "steps, compute answers, replace givens or invent quantities. Return null if "
        "the existing arithmetic is incorrect or the requested results cannot be bound."))
    count = len(targets) - len(prior)
    binding = result_binding()
    context = dict(request=source, targets=targets, steps=steps)
    if prior:
        gaps.instruction += (
            " Existing results are fixed and in relative order. Return ONLY missing rows. "
            "Include position on each new row, numbered from 1 in the full target list.")
        context["existingResults"] = prior
        binding["properties"]["position"] = dict(type="integer", minimum=1, maximum=len(targets))
        binding["required"] = [*binding["required"], "position"]
    gaps.add(("results",), dict(type="array", minItems=count, maxItems=count, items=binding))
    if remaining:
        schema = calculation_schema()["properties"]["args"]["properties"]["steps"]
        gaps.add(("extra",), dict(schema, minItems=0, maxItems=remaining))
    patch = gaps.fill({}, request, complete, context)
    extra, rows = patch.get("extra", []), patch["results"]
    require(isinstance(extra, list) and len(extra) <= remaining and
            isinstance(rows, list) and len(rows) == count,
            "Provide only the missing results and steps.")
    if prior:
        positions = [row.get("position") for row in rows if isinstance(row, dict)]
        require(len(positions) == count and all(type(i) is int for i in positions)
                and guards.selection([str(i+1) for i in range(len(targets))], list(map(str, positions))),
                "Each missing result needs its own valid target position.")
        additions = {row.pop("position"): row for row in rows}
        fixed = iter(prior)
        rows = [additions[i] if i in additions else next(fixed) for i in range(1, len(targets)+1)]
    updated = dict(args, steps=steps + extra, results=rows)
    updated.pop("unit", None)
    reviewed = finish_plan(updated, targets, source, request, complete, trace)
    if trace is not None:
        trace.setdefault("repaired", []).append("args.results")
        if extra:
            trace["appendedSteps"] = len(extra)
    return reviewed


def _confirm_dependencies(targets, result, source, request, complete, trace, *, args=None):
    """Ask for a separate plan in a local namespace. Never send the draft or answers."""
    from ..subjects.calculations import MAX_STEPS, SYMBOLS, LIMIT
    from ..mcp_tools import TOOLS
    from .arithmetic_review import compile_reading
    from .operation_spec import PERCENT_RULE

    goals = {f"q{i}": text for i,text in enumerate(targets, 1)}
    names = [*goals, *(f"t{i}" for i in range(1, MAX_STEPS - len(goals) + 1))]
    gaps = Missing(instruction=(
        "Build an independent calculation for the original question. Supply one ordered "
        "array of steps. Each step has a unique id, kind, left and right. Use each target "
        "ID exactly once as the id of the operation producing that answer in its requested "
        "unit. Preserve any required calculation sequence independently of answer order. "
        "For working use the other available IDs. An operand is a given JSON number "
        "or the exact ID of an EARLIER step. A target may also feed another target. "
        "Never refer to a step by its position. Never supply computed values. Distinguish "
        "per-item, group and total amounts. Use exact division for fractions. Convert an "
        "amount by applying the scale to that amount. Bring units to a common scale before "
        "combining quantities. " + PERCENT_RULE + " Every step must contribute to an answer. "
        "For an uncertain task return null."))
    ids = dict(type="string", enum=names)
    operand = dict(oneOf=[dict(type="number", minimum=-LIMIT, maximum=LIMIT), ids])
    fields = dict(id=ids, kind=dict(type="string", enum=list(SYMBOLS)), left=operand, right=operand)
    step = dict(type="object", properties=fields, required=list(fields), additionalProperties=False)
    gaps.add(("plan",), dict(type="array", minItems=len(goals), maxItems=MAX_STEPS, items=step))
    values = [row["value"] for row in result["results"]]

    def calculate(context):
        reading = gaps.fill({}, request, complete, context)
        plan = compile_reading(reading["plan"], names, list(goals))
        witness = TOOLS["calculate"].call(dict(op="calculate", title="Independent calculation", args=plan))
        return plan, [row["value"] for row in witness["results"]]

    plan, answers = calculate(dict(request=source, targets=goals))
    agreed = guards.ordered_rows(values, answers)
    dispute = None
    if not agreed and args is not None:
        from .arithmetic_review import common_scale
        dispute = common_scale(args, plan, values, answers, source, request, complete)
        if dispute is not None:
            index, symbol = dispute
            output = list(goals)[index]
            # The source reader sees the requested display scale, never the
            # disputed values or the proposed calculation. Recheck every result.
            gaps.instruction += (
                " For the output in displayUnits use exactly that scale. Check the original "
                "question first. Return null if the scale conflicts with any required unit, "
                "dimension, scope or method. Keep every other answer in its requested unit. "
                "Use explicit conversion steps for any necessary change of scale.")
            plan, answers = calculate(dict(request=source, targets=goals, displayUnits={output:symbol}))
            agreed = guards.ordered_rows(values, answers)
            if trace is not None:
                trace["scaleComparison"] = dict(output=output, unit=symbol, agreed=agreed)
    corrected, repair = None, "args.steps.operand"
    if not agreed and args is not None and dispute is None:
        from .arithmetic_review import _expressions, reference_plan, share_plan
        from .confirmation import agree
        candidate = reference_plan(args, plan, values, answers)
        reference = candidate is not None
        if not reference:
            candidate = share_plan(args, plan, values, answers, source)
        if candidate is not None:
            repair = "args.steps.reference" if reference else "args.steps.share"
            gaps.instruction += (
                " Verify which earlier quantity each operand refers to. Preserve direction "
                "and match the physical role and dimension of every input." if reference else
                " Recheck each percentage operation and operand direction from the original "
                "task. Show conversions of individual givens explicitly before forming a ratio.")
            fresh, repeated = calculate(dict(request=source, targets=goals))
            confirmed = (reference_plan(args, fresh, values, repeated) if reference else
                         share_plan(args, fresh, values, repeated, source))

            def protected(plan):
                # The reference projection already checks every step and result
                # binding except the one edge. A share replaces the final operation.
                context = ([r["step"] for r in plan["results"]] if reference else
                           plan["steps"][:len(args["steps"])-1])
                return [context, plan.get("format")] + [
                    (j,row["name"],row["unit"]) for j,row in enumerate(plan["results"])]

            def facts(plan):
                if reference:
                    return [plan["steps"], [r["step"] for r in plan["results"]]]
                return list(enumerate(_expressions(plan, regroup=False)))

            require(confirmed is not None and agree(protected(args), protected(candidate),
                                                    facts(plan), facts(fresh), facts(confirmed)),
                    "The independent readings disagree on the proposed calculation change.")
            corrected = candidate
            agreed = guards.ordered_rows(answers, repeated)
    if trace is not None:
        trace["dependencyCheck"] = dict(steps=len(plan["steps"]),
                                        outputs=[r["step"] for r in plan["results"]], agreed=agreed)
    require(agreed, "The independent calculation disagrees on the requested results.")
    return plan, corrected, answers, repair


def bind_targets(targets, proposal, result, source, request, complete, trace, *, exact_order=False):
    """Return the verified result, preserving each requested quantity and its output ID."""
    if not targets:
        return result
    from ..subjects.science import output_slots
    slots = output_slots(proposal, result)
    require(len(slots) >= len(targets), "The worksheet does not supply every requested result.")
    gaps = Missing(instruction="Map each requested quantity to its output ID, checking the "
                   "object, quantity and unit. Return null if any output is missing or ambiguous. "
                   "Never use a given or an intermediate operation as the requested result.")
    for i in range(len(targets)):
        gaps.add((str(i),), dict(type="string", enum=list(slots)))
    context = dict(request=source, targets={str(i):k for i,k in enumerate(targets)}, outputs=slots)
    labels = gaps.fill({}, request, complete, context)
    ids = [labels[str(i)] for i in range(len(targets))]
    require(all(isinstance(k, str) and len(k) <= 32 for k in ids) and guards.selection(list(slots), ids),
            "Use a distinct worksheet output for each requested quantity.")
    fixed = None
    if (exact_order or proposal["op"] == "calculate") and not guards.ordered_rows(list(slots), ids):
        require(not exact_order and request.get("json_object") and source,
                "The independently requested outputs do not match the ordered calculation steps.")
        from .arithmetic_review import reorder_results
        fixed, result = reorder_results(proposal, result, targets, ids, source, request, complete)
    updated = fixed
    if proposal["op"] == "calculate":
        args = fixed if fixed is not None else proposal["args"]
        clarify = not exact_order and request.get("json_object")
        plan, correction, answers, repair = _confirm_dependencies(
            targets, result, source, request, complete, trace, args=args if clarify else None)

        def recheck(revised, field):
            nonlocal result, updated, ids
            from ..mcp_tools import TOOLS
            checked = TOOLS["calculate"].call(dict(proposal, args=revised))
            require(guards.ordered_rows(answers, [r["value"] for r in checked["results"]]),
                    "The revised calculation disagrees with the confirmed results.")
            result, updated = checked, revised
            ids = [row["step"] for row in revised["results"]]
            if trace is not None:
                trace.setdefault("repaired", []).append(field)

        if clarify:
            from .arithmetic_review import expand_operand
            revised = correction or expand_operand(args, plan, source, request, complete)
            if revised is not args:
                recheck(revised, repair)
        if request and request.get("json_object"):
            from .arithmetic_review import confirm_working_order
            current = updated if updated is not None else args
            scheduled = confirm_working_order(current, plan, targets, source, request, complete, trace,
                                              change=clarify)
            if scheduled is not current:
                recheck(scheduled, "args.steps.order")
    if updated is not None:
        proposal["args"] = updated
    if fixed is not None and trace is not None:
        trace.setdefault("repaired", []).append("args.results.order")
    if trace is not None:
        trace["targetBindings"] = ids
    return result


def clarify_numeric_types(args, source, request, complete, trace):
    """A complete numeric string is neither a reference nor a valid calculator literal."""
    from fractions import Fraction
    from ..drawing.figures import array, fields
    from ..subjects.calculations import MAX_STEPS, REFERENCES, SYMBOLS, operand

    fields(args, "steps", "unit format results")
    gaps = Missing(instruction="Return JSON numbers for the indicated operands only. Match the "
                   "original task and the exact signed value. Keep all references unchanged. "
                   "Return null for an absent, conflicting or ambiguous quantity.")
    amounts = {}
    for i, step in enumerate(array(args["steps"], 1, MAX_STEPS)):
        fields(step, "kind left right")
        require(isinstance(step["kind"], str) and step["kind"] in SYMBOLS, "Unknown arithmetic operation.")
        for side in ("left", "right"):
            item = step[side]
            if not isinstance(item, str) or item in REFERENCES[:i]:
                continue
            # Only decimal syntax is eligible. Never parse expressions, exponents
            # or a broken reference as a quantity.
            unsigned = item.removeprefix("-")
            if (not 0 < len(item) <= 32 or not unsigned.isascii() or
                    not unsigned.replace(".", "", 1).isdecimal() or not guards.quoted(source, item)):
                return args
            try:
                number = json.loads(item)
            except ValueError:
                return args
            value = operand(number, {})
            if not rules.unit_scale(Fraction(item), 1, value, 1) or not guards.selection(
                    _available(source), [str(abs(value))]):
                return args
            amounts[i, side] = value
            gaps.add(("steps", i, side), dict(type="number", enum=[number]))
    if not gaps:
        return args
    if trace is not None:
        trace.setdefault("formatClarifications", []).append(list(gaps.fields))
    fixed = gaps.fill(args, request, complete, dict(request=source))
    for (i, side), expected in amounts.items():
        actual = operand(fixed["steps"][i][side], {})
        require(rules.unit_scale(expected, 1, actual, 1), "The clarified operand changed value.")
    return fixed


def _display_slots(rows, slots):
    from ..drawing.figures import array, fields
    require(slots, "This worksheet has no declared output list.")
    names = []
    for row in array(rows, 1, len(slots)):
        fields(row, "step name unit")
        step, name, unit = row["step"], row["name"], row["unit"]
        require(isinstance(step, str) and step in slots and isinstance(name, str)
                and name.isprintable() and name.strip() and len(name) <= 32
                and isinstance(unit, str) and unit.isprintable() and len(unit) <= 12,
                "Invalid worksheet output declaration.")
        names.append(step)
    require(guards.selection(list(slots), names), "Each worksheet output must be unique.")
    return names


def _worksheet_outputs(op, rows):
    """A redundant display declaration must enumerate every fixed output exactly once."""
    from ..subjects.library import OUTPUT_CHOICES
    slots = OUTPUT_CHOICES.get(op, ())
    names = _display_slots(rows, slots)
    require(guards.ordered_rows(list(slots), names), "The worksheet output slots changed.")


def _dc_declaration(op, args, source, request, complete, trace):
    """Confirm a generated display list against the physical positions and the original goal."""
    from ..drawing.figures import array
    from ..subjects.science import BRANCH_INDICES, dc_outputs, quantity
    from .operation_spec import OPERATIONS

    inputs = ["volts", "ohms"]
    require(guards.permutation([*inputs, "results"], list(args)), "Unexpected circuit worksheet fields.")
    quantity("volts", args["volts"])
    resistors = array(args["ohms"], 2 if op == "parallel_dc" else 1, len(BRANCH_INDICES))
    for resistance in resistors:
        quantity("ohms", resistance)
    slots = dc_outputs(op, resistors)
    names = _display_slots(args["results"], slots)
    require(guards.ordered_rows([slots[k][1] for k in names], [r["unit"] for r in args["results"]]),
            "The declared circuit outputs have inconsistent units.")
    gap = Missing(instruction=(
        "Read the original task alone. List each explicitly requested electrical result by slot ID "
        "in requested order, preserving branch or resistor position. Exclude intermediate working. "
        "If the circuit, ratings, units or outputs conflict with the contract or require additional "
        "labels or quantities, return null. Never calculate."))
    gap.add(("outputs",), dict(type="array", items=dict(type="string", enum=list(slots))))
    gap.add(("evidence",), "One verbatim excerpt requesting those quantities.")
    reply = gap.fill({}, request, complete, dict(request=source, contract=OPERATIONS[op], slots=slots))
    observed = reply["outputs"]
    require(guards.quoted(source, reply["evidence"]) and isinstance(observed, list)
            and len(observed) == len(names) and all(isinstance(s, str) and s in slots for s in observed)
            and guards.ordered_rows(names, observed), "Unconfirmed circuit output declaration.")
    if trace is not None:
        trace.setdefault("formatClarifications", []).append(["args.results"])
    return {key: args[key] for key in inputs}


def clarify_worksheet(op, args, source, request, complete, trace, *, selected=False):
    """Resolve a complete draft mixing input signatures of one registered tool."""
    from ..drawing.figures import number
    from ..mcp_tools import OPERATION_TOOLS
    from ..subjects.science import QUANTITIES
    from .operation_spec import OPERATIONS

    if op == "calculate" and not selected and request.get("json_object") and isinstance(args, dict):
        return op, clarify_numeric_types(args, source, request, complete, trace)
    if (op in ("series_dc", "parallel_dc") and not selected and request.get("json_object")
            and isinstance(args, dict) and "results" in args):
        return op, _dc_declaration(op, args, source, request, complete, trace)
    if op not in QUANTITIES or not isinstance(args, dict):
        return op, args
    if "report" in args:
        # Decimal places are never operands. Require a complete, unchanged
        # worksheet signature before clarifying its display options.
        from .numerical_review import clarify_report
        return op, args if selected else clarify_report(op,args,source,request,complete,trace)
    required, supplied = list(QUANTITIES[op]), list(args)
    require(len(supplied) <= 8 and all(isinstance(k, str) and len(k) <= 64 for k in supplied),
            "Invalid worksheet fields.")
    if guards.permutation(required, supplied):
        return op, args
    # A wrong tag can also accompany a complete alternative signature. In
    # that case the entire field set is frozen. Only a complete original
    # signature can support clarification of extra fields.
    complete_original = guards.selection(supplied, required)
    choices = {key: list(inputs) for key, inputs in QUANTITIES.items()
               if OPERATION_TOOLS[key] == OPERATION_TOOLS[op] and len(inputs) <= len(supplied)
               and (complete_original or len(inputs) == len(supplied) == len(required))
               and not guards.disjoint(required, list(inputs)) and guards.selection(supplied, list(inputs))}
    if not choices:
        return op, args  # The normal tool boundary still rejects incomplete arguments.
    known = sorted({field for inputs in choices.values() for field in inputs})
    numeric_fields = supplied
    if "results" in args and "results" not in required:
        # A generated worksheet can inherit the arithmetic display field.
        # Freeze its operation and every numeric input. Never copy draft
        # labels into public output or treat them as evidence of a target.
        require(not selected and request.get("json_object")
                and guards.permutation([*required, "results"], supplied),
                "Unexpected worksheet output fields.")
        _worksheet_outputs(op, args["results"])
        choices = {op: required}
        known = [*required, "results"]
        numeric_fields = required
    for field in numeric_fields:
        number(args[field])
    require(source and guards.permutation(known, supplied), "Unexpected worksheet fields.")
    gaps = Missing(instruction="Read the original request alone. Distinguish quantities given from "
                   "quantities sought. Select one operation using exactly the givens. Return null "
                   "if ambiguous, unsupported, or if any condition would be lost.")
    gaps.add(("op",), dict(type="string", enum=list(choices)))
    gaps.add(("inputs",), "List of input field names for the givens, excluding requested unknowns.")
    gaps.add(("evidence",), "A nonempty single-line verbatim excerpt identifying the goal.")
    if trace is not None:
        trace.setdefault("formatClarifications", []).append(["op", "args.keys"])
    reply = gaps.fill({}, request, complete, dict(request=source, contracts={k: OPERATIONS[k] for k in choices}))
    key, witness = reply["op"], reply["inputs"]
    require(isinstance(key, str) and key in choices and isinstance(witness, list)
            and len(witness) <= len(supplied) and all(isinstance(k, str) and len(k) <= 64 for k in witness)
            and guards.quoted(source, reply["evidence"]), "Unconfirmed worksheet signature.")
    retained = {k: args[k] for k in choices[key]}
    require(guards.confirmed_subset(supplied, known, sorted(args.keys() - retained.keys()),
                                    choices[key], witness, list(retained)), "Inconsistent worksheet inputs.")
    return key, retained


def argument_schema(op, args):
    """Use the same required arguments as MCP discovery, including legacy annotations."""
    from ..mcp_tools import OPERATION_TOOLS, TOOLS
    if not isinstance(op, str) or op not in OPERATION_TOOLS:
        return {}
    root = TOOLS[OPERATION_TOOLS[op]].input_schema
    schema = root["properties"]["args"]
    for choice in root.get("oneOf", []):
        if choice["properties"]["op"]["const"] == op:
            schema = choice["properties"]["args"]
            break
    if op == "circuit":
        return schema["oneOf"][0 if circuits.factored(args) else 1]
    if op == "annotate":
        variants = schema["oneOf"]
        if "copy" in args:
            return next(v for v in variants if "copy" in v["properties"])
        schema = variants[0] if "tokens" not in args else variants[2 if "links" in args else 1]
    return schema


def _align_insertions(line):
    """Resolve one supplied gap by its original IDs, without moving any source text."""
    if not isinstance(line, dict) or not isinstance(line.get("parts"), list):
        return
    parts = line["parts"]
    if not 2 <= len(parts) <= 32 or not all(isinstance(p, dict) for p in parts):
        return
    inserts = [p for p in parts if "insert" in p]
    if len(inserts) != 1 or "between" not in inserts[0]:
        return
    insert = inserts[0]
    source = [p for p in parts if p is not insert]
    ids = [p.get("id") for p in source]
    if (not all(isinstance(k, str) for k in ids) or len(set(ids)) != len(ids)
            or not all(isinstance(p.get("text"), str) and p["text"].strip() for p in source)):
        return
    boundary = ["^", *ids, "$"]
    for i in range(len(source)+1):
        if insert["between"] == boundary[i:i+2]:
            # The standard passage validator still checks every ID, the exact
            # reconstruction, the copied word and its pointer after positioning.
            line["parts"] = [*source[:i], insert, *source[i:]]
            return


def _short_part_ids(args):
    """Rename invalid temporary IDs and their references together, preserving visible strings."""
    from ..drawing.drawing_commands import SKETCH_REF

    lines = args["lines"]
    if not 1 <= len(lines) <= 2 or not all(
            isinstance(line, dict) and isinstance(line.get("parts"), list)
            and 1 <= len(line["parts"]) <= 32 for line in lines):
        return
    parts = [part for line in lines for part in line["parts"]]
    if len(parts) > 32 or not all(isinstance(p, dict) and ("text" in p) != ("insert" in p) for p in parts):
        return
    keys = [p.get("id") for p in parts]
    if (not all(isinstance(k, str) and k.strip() and len(k) <= 64 for k in keys)
            or len(set(keys)) != len(keys) or all(SKETCH_REF.fullmatch(k) for k in keys)):
        return
    if "^" in keys or "$" in keys:
        return
    refs = [(p, "id") for p in parts]
    for part in parts:
        if "copyFrom" in part:
            refs.append((part, "copyFrom"))
        if "between" in part:
            pair = part["between"]
            if not isinstance(pair, list) or len(pair) != 2:
                return
            refs.extend((pair, i) for i, key in enumerate(pair) if key not in ("^", "$"))
    for collection, fields in (("spans", ("start", "end", "speaker")), ("pointers", ("from", "to"))):
        items = args.get(collection, [])
        if not isinstance(items, list) or len(items) > 10 or not all(isinstance(i, dict) for i in items):
            return
        refs.extend((item, field) for item in items for field in fields if field in item)
    if any(item[field] not in keys for item, field in refs):
        return
    free = (f"p{i}" for i in range(64) if f"p{i}" not in keys)
    rename = {k: next(free) for k in keys if not SKETCH_REF.fullmatch(k)}
    for item, field in refs:
        item[field] = rename.get(item[field], item[field])


def _anchored_range(parsed, a, b, exact):
    """A unique literal on the declared line may resolve one stale endpoint."""
    lo = max((cut for cut in parsed.breaks if cut <= a), default=0)
    hi = min((cut for cut in parsed.breaks if cut > a), default=len(parsed.tokens))
    line = "".join(parsed.tokens[lo:hi])
    offset = line.find(exact)
    if not exact.strip() or offset < 0 or offset != line.rfind(exact):
        return None
    # Keep one declared boundary fixed. Never move a bracket to another
    # occurrence, speaker, or line by searching the user's instructions.
    boundaries = [0]
    for token in parsed.tokens[lo:hi]:
        boundaries.append(boundaries[-1] + len(token))
    start = lo + bisect_right(boundaries, offset) - 1
    end = lo + bisect_left(boundaries, offset + len(exact)) - 1
    if start == a or end == b:
        return start, end
    return None


def _restore_punctuation(args):
    """Recover omitted separators from the declared source, without altering any supplied part."""
    from ..drawing.figures import passage

    lines = args["lines"]
    if not 1 <= len(lines) <= 2 or not all(
            isinstance(line, dict) and isinstance(line.get("source"), str) and len(line["source"]) <= 256
            and isinstance(line.get("parts"), list) and 1 <= len(line["parts"]) <= 32 for line in lines):
        return
    parts = [p for line in lines for p in line["parts"]]
    if len(parts) >= 32 or not all(isinstance(p, dict) and isinstance(p.get("id"), str)
            and isinstance(p.get("text"), str) and p["text"].strip() for p in parts):
        return
    ids = {p["id"] for p in parts}
    # Never give a dangling reference a valid target by allocating a new ID.
    for key, fields in (("pointers", ("from", "to")), ("spans", ("start", "end", "speaker"))):
        items = args.get(key, [])
        if not isinstance(items, list) or len(items) > 10 or any(
                not isinstance(item, dict) or any(not isinstance(item[k], str) or item[k] not in ids
                                                  for k in fields if k in item) for item in items):
            return
    names = (f"s{i}" for i in range(64) if f"s{i}" not in ids)
    rebuilt = []
    added = 0
    for line in lines:
        source, cursor, out = line["source"], 0, []
        for part in [*line["parts"], None]:
            while cursor < len(source) and source[cursor].isspace():
                cursor += 1
            word = part["text"].strip() if part else ""
            start = cursor
            while cursor < len(source) and (not word or not source.startswith(word, cursor)):
                if not (source[cursor].isspace() or category(source[cursor]).startswith("P")):
                    return
                cursor += 1
            if cursor != start:
                added += 1
                if len(parts) + added > 32:
                    return
                if word and category(word[0]).startswith("P") and source.rfind(word) != cursor:
                    # Never align one closing mark to an earlier duplicate.
                    return
                out.append(dict(id=next(names), text=source[start:cursor].rstrip()))
            if part:
                if not source.startswith(word, cursor):
                    return
                cursor += len(word)
                out.append(part)
        rebuilt.append(dict(line, parts=out))
    if added:
        try:
            passage(dict(lines=rebuilt, spans=[], pointers=[]), check_marks=False)
        except InvalidFigure:
            return
        args["lines"] = rebuilt


def split_span_boundaries(args, *, verified=False):
    """Split a boundary part only where the declared exact range forces the cut."""
    from ..drawing.figures import passage

    spans = args.get("spans")
    if (not 1 <= len(args["lines"]) <= 2 or not isinstance(spans, list) or not 1 <= len(spans) <= 10
            or not all(isinstance(s, dict) and isinstance(s.get("exact"), str) for s in spans)):
        return
    # Verify all references and reconstruct the original spacing first. New
    # IDs must never turn an unresolved pointer into a valid one.
    marks = {k: v for k, v in args.items() if k != "example"}
    unchecked = [{k: v for k, v in s.items() if k != "exact"} for s in spans]
    try:
        parsed = passage(dict(marks, spans=unchecked), check_marks=False)
    except InvalidFigure:
        return
    if parsed.insertions or len(parsed.ids) != sum(len(line["parts"]) for line in args["lines"]):
        return
    cuts = {}
    aligned = list(spans)
    for i, (span, (a, b, _)) in enumerate(zip(spans, parsed.spans)):
        selected = "".join(parsed.tokens[a:b+1])
        exact = span["exact"]
        if selected.strip() == exact:
            continue
        if (verified or "example" in args and not args.get("pointers")) and "speaker" not in span:
            endpoints = _anchored_range(parsed, a, b, exact)
            if endpoints is None:
                return
            if endpoints != (a, b):
                a, b = endpoints
                selected = "".join(parsed.tokens[a:b+1])
                aligned[i] = dict(span, start=parsed.ids[a], end=parsed.ids[b])
        offset = selected.find(exact)
        # A declared range can be short by one adjacent fragment. Require a
        # unique continuation, still covering both of the original endpoints.
        if offset < 0 and ("speaker" in span or selected.strip() in exact):
            choices = []
            if a and a not in parsed.breaks and "speaker" not in span:
                choices.append((a-1, b, parsed.tokens[a-1] + selected))
            if b+1 < len(parsed.tokens) and b+1 not in parsed.breaks:
                choices.append((a, b+1, selected + parsed.tokens[b+1]))
            choices = [(x, y, s) for x, y, s in choices if exact in s]
            if len(choices) != 1:
                return
            a, b, selected = choices[0]
            offset = selected.find(exact)
            aligned[i] = dict(span, start=parsed.ids[a], end=parsed.ids[b])
        stop = offset + len(exact) - len(selected) + len(parsed.tokens[b])
        # Never discard an entire endpoint or choose among repeated matches.
        if (not exact.strip() or offset < 0 or offset != selected.rfind(exact)
                or offset >= len(parsed.tokens[a].rstrip()) or stop <= 0):
            return
        if parsed.tokens[a][:offset].strip():
            cuts.setdefault(a, [0, len(parsed.tokens[a])])[0] = offset
        if parsed.tokens[b][stop:].strip():
            cuts.setdefault(b, [0, len(parsed.tokens[b])])[1] = stop
    if not cuts and aligned == spans:
        return
    names = (f"p{i}" for i in range(96) if f"p{i}" not in parsed.ids)
    lines = [dict(line, parts=[]) for line in args["lines"]]
    parts = lines[0]["parts"]
    for i, (key, token) in enumerate(zip(parsed.ids, parsed.tokens)):
        if i in parsed.breaks:
            parts = lines[1]["parts"]
        start, end = cuts.get(i, (0, len(token)))
        if start:
            parts.append(dict(id=next(names), text=token[:start]))
        parts.append(dict(id=key, text=token[start:end]))
        if end < len(token):
            parts.append(dict(id=next(names), text=token[end:]))
    try:
        passage(dict(marks, lines=lines, spans=aligned), check_marks=False)
    except InvalidFigure:
        return
    args.update(lines=lines, spans=aligned)


def local_defaults(op, args):
    """Normalize model drafts using only explicit operands."""
    if op == "sketch" and isinstance(args, dict) and isinstance(args.get("commands"), list):
        from ..drawing.drawing_commands import PAIR, PAIRED_COMMAND, sketch_stroke
        import re
        for i, command in enumerate(args["commands"][:64]):
            if isinstance(command, str) and len(command) <= 800 and PAIRED_COMMAND.fullmatch(command):
                normalized = re.sub(PAIR, r"\1 \2", command)
                if sketch_stroke(normalized):
                    args["commands"][i] = normalized
    if op == "network" and isinstance(args, dict) and isinstance(args.get("links"), list):
        for link in args["links"]:
            if (isinstance(link, list) and len(link) == 3 and link[2] is None
                    and link[0] != link[1] and not args.get("legend")):
                link.pop()
    if op == "annotate" and isinstance(args, dict) and isinstance(args.get("lines"), list):
        for line in args["lines"][:2]:
            _align_insertions(line)
        _short_part_ids(args)
        _restore_punctuation(args)
        split_span_boundaries(args)
    if op == "annotate" and isinstance(args, dict) and isinstance(args.get("requirements"), dict):
        for key in ("spans", "pointers"):
            count = args["requirements"].get(key)
            if type(count) is int and count == 0:
                args.setdefault(key, [])


def bind_spans(args):
    """Derive generated literals from original boundaries, never from captions."""
    from ..drawing.figures import passage
    spans = args.get("spans")
    if (not isinstance(spans,list) or not all(isinstance(s,dict) for s in spans)
            or not any("exact" not in s for s in spans)):
        return
    try:
        parsed = passage(dict(lines=args["lines"],spans=spans,pointers=[]), check_marks=False)
    except InvalidFigure:
        return
    for item,(a,b,_) in zip(spans,parsed.spans):
        if "speaker" in item and "exact" not in item and isinstance(args.get("pointers"),list):
            # The same declared owner can identify an opening inside a
            # larger unbound reporting phrase. Keep its arrow and closing ID.
            heads = [p.get("to") for p in args["pointers"] if isinstance(p,dict)
                     and p.get("from") == item["speaker"]]
            if len(heads) == 1 and heads[0] in parsed.ids[a+1:b+1]:
                a = parsed.ids.index(heads[0])
                item["start"] = heads[0]
        if "exact" not in item and not any(i in parsed.insertions for i in range(a,b+1)):
            item["exact"] = "".join(parsed.tokens[a:b+1]).strip()


def speaker_arrows(args):
    """Complete only explicitly declared owners. A separate reading must verify the result."""
    if not isinstance(args,dict) or not isinstance(args.get("lines"),list):
        return
    spans, pointers, counts = args.get("spans"), args.get("pointers",[]), args.get("requirements",{})
    if (not isinstance(spans,list) or not isinstance(pointers,list) or not isinstance(counts,dict)
            or len(spans)>10 or len(pointers)>4 or not all(isinstance(p,dict) for p in spans+pointers)):
        return
    missing = []
    for span in spans:
        who, start = span.get("speaker"), span.get("start")
        if (not isinstance(who,str) or not isinstance(start,str)
                or any(p.get("to")==start or p.get("from")==start and p.get("to")==who for p in pointers)):
            continue
        missing.append({"from":who,"to":start})
    if missing and len(missing)+len(pointers)<=4:
        if "pointers" in counts and (type(counts["pointers"]) is not int or
                                      counts["pointers"] not in (len(pointers),len(pointers)+len(missing))):
            return
        args["pointers"] = pointers + missing
        if "pointers" in counts:
            counts["pointers"] = len(args["pointers"])
        return True


def complete_literal(args):
    """Finish a single cut-off cell only from an explicit, matching span and source."""
    if args.get("pointers") or not isinstance(args.get("spans"),list) or len(args["spans"])!=1:
        return
    span = args["spans"][0]
    if not isinstance(span,dict) or "end" in span or "speaker" in span:
        return
    for line in args["lines"][:2]:
        if not isinstance(line,dict) or not isinstance(line.get("parts"),list) or len(line["parts"])!=1:
            continue
        cell, original = line["parts"][0], line.get("source")
        if (isinstance(cell,dict) and cell.get("id")==span.get("start") and isinstance(original,str)
                and len(original)<=32 and isinstance(cell.get("text"),str) and cell["text"].strip()
                and isinstance(span.get("exact"),str) and span["exact"].startswith(cell["text"])
                and len(cell["text"])<len(span["exact"]) and original.startswith(span["exact"])):
            cell["text"] = original
            return


def separate_versions(args, *, confirm=None):
    """A generated cross-line bracket needs two local ranges and an explicit correspondence."""
    from ..drawing.figures import passage

    lines, spans, pointers = args.get("lines"), args.get("spans"), args.get("pointers")
    counts = args.get("requirements",{})
    if (not isinstance(lines,list) or len(lines)!=2 or not isinstance(counts,dict)
            or not isinstance(spans,list) or not 1<=len(spans)<=10
            or not isinstance(pointers,list) or not 1<=len(pointers)<=4
            or type(counts.get("spans",0)) is not int or counts.get("spans",len(spans))!=len(spans)):
        return
    try:
        parsed = passage(dict(lines=lines,spans=[],pointers=pointers))
    except InvalidFigure:
        return
    if parsed.insertions:
        return
    split, = parsed.breaks
    values = dict(zip(parsed.ids,parsed.tokens))
    rows, pending = [], []
    for s in spans:
        if not isinstance(s,dict) or not s.keys() <= {"start","end","exact","label","style","showLabel"}:
            return
        a,b = s.get("start"),s.get("end")
        if a not in parsed.ids[:split] or b not in parsed.ids[split:]:
            rows.append(s)
            continue
        if not any(p["from"]==a and p["to"]==b for p in pointers):
            if confirm is None or len(pointers) + len(pending) >= 4:
                return
            pending.append({"from":a, "to":b})
        x,y = values[a].strip(),values[b].strip()
        literal = s.get("exact")
        if "exact" in s and (not isinstance(literal,str) or not literal.startswith(x) or not literal.endswith(y)):
            return
        rows.extend((dict(s,start=a,end=a,exact=x),dict(s,start=b,end=b,exact=y)))
    if len(spans)<len(rows)<=10:
        if pending:
            # A cross-line range is never a pointer by itself. Ask for
            # independent coverage of both occurrences and the whole link set.
            from copy import deepcopy
            candidate = deepcopy(dict(args, spans=rows, pointers=pointers+pending))
            for field in ("pointers", "spans"):
                if field in counts:
                    if type(counts[field]) is not int or counts[field] != len(args[field]):
                        return
                    candidate["requirements"][field] = len(candidate[field])
            bind_spans(candidate)
            confirm(candidate)
            args.update(candidate)
        else:
            args["spans"] = rows
            bind_spans(args)
            if "spans" in counts:
                counts["spans"] = len(rows)
        return True


def _loops(args):
    links = args.get("links")
    return isinstance(links, list) and any(isinstance(e, list) and len(e) >= 2 and e[0] == e[1]
                                           for e in links)


def generated_requirements(op, args, source):
    """Do not infer intent from prose. Check only model-declared witnesses."""
    if not isinstance(args, dict):
        return
    if op == "network" and _loops(args):
        stays = args.get("stays")
        require(isinstance(stays, list) and bool(stays), "Declare the requested unchanged-state events.")
        for stay in stays:
            quote = stay.get("evidence") if isinstance(stay, dict) else None
            require(guards.quoted(source, quote),
                    "Quote the request exactly for each event that preserves a state.")
    if op == "annotate":
        require("tokens" not in args, "Use named parts to preserve the original sentence and its references.")
    if op == "annotate" and isinstance(args.get("lines"), list):
        for line in args["lines"]:
            if isinstance(line, dict) and isinstance(line.get("parts"), list):
                for part in line["parts"]:
                    if isinstance(part, dict) and "insert" in part:
                        require("between" in part, "Specify original neighbors for each insertion.")
        if isinstance(args.get("spans"), list):
            for span in args["spans"]:
                require(isinstance(span, dict) and "exact" in span, "Declare the exact text of each span.")


def _preserved_paths(old, new):
    """Assign each old branch its own extension, including ambiguous shared prefixes."""
    from ..drawing.graphics import MAX_EDGES, MAX_NODES
    if (not isinstance(new, list) or not len(old) <= len(new) <= MAX_EDGES
            or not all(isinstance(route, list) and 2 <= len(route) <= MAX_NODES for route in new)):
        return False
    return preserved_branches(old, new)


def preserved_branches(old, new):
    """Match each ordered list of known devices to a distinct validated path."""
    choices = [[i for i, route in enumerate(new) if rules.extends_path(path, route)]
               for path in old]
    owners = {}

    def assign(branch, seen):
        for i in choices[branch]:
            if i not in seen:
                seen.add(i)
                if i not in owners or assign(owners[i], seen):
                    owners[i] = branch
                    return True
        return False

    return all(assign(i, set()) for i in range(len(old)))


def normalize_loads(args):
    """Recover a redundant copy of the exact ratings in a generated load list."""
    loads, roles = args.get("loads"), args.get("components")
    if (isinstance(loads,dict) and loads and loads == args.get("ohms")
            and isinstance(roles,dict) and all(type(v) in (int,float) and v>0 for v in loads.values())
            and guards.same_ids(list(loads), circuits.load_ids(args))):
        args["loads"] = list(loads)
        return True
    return False


def complete_circuit_fields(args):
    """Use only roles and path membership already present in a generated circuit."""
    routes, roles, labels = (args.get(k) for k in ("routes","components","labels"))
    changed = ["loads"] if normalize_loads(args) else []
    if (not isinstance(labels, dict) or not isinstance(roles, dict)
            or not guards.routes(routes, roles, minimum=3) or not guards.covered(routes, roles)):
        return changed
    if len(routes) > 1 and args.get("parallel") is not False:
        for field, index, neighbor in (("split", 1, 2), ("merge", -2, -3)):
            key = args.get(field)
            if (isinstance(key, str) and key not in labels and roles.get(key) == "junction"
                    and all(r[index] == key for r in routes)
                    and guards.distinct([r[neighbor] for r in routes])):
                labels[key] = key
                changed.append("labels." + key)
    # Only switches can be open. Never assume the state of a switch.
    if ("blocked" not in args and all(isinstance(v, str) for v in roles.values())
            and guards.no_switch(list(labels), list(roles), list(roles.values()))):
        args["blocked"] = []
        changed.append("blocked")
    return changed


def complete_junctions(args):
    """Insert explicitly named, typed branching points missing from parallel paths."""
    routes, roles, labels = (args.get(k) for k in ("routes","components","labels"))
    if (not isinstance(labels,dict) or not isinstance(roles,dict)
            or not guards.routes(routes, labels, minimum=3) or len(routes)<2 or args.get("parallel") is False):
        return False
    used = {k for r in routes for k in r}
    changed = False
    for field, side, terminal in (("split",0,"positive"), ("merge",-1,"negative")):
        key = args.get(field)
        if (not isinstance(key,str) or key not in labels or roles.get(key)!="junction"
                or key in used or args.get("split")==args.get("merge")):
            continue
        if (len({r[side] for r in routes})==1 and roles.get(routes[0][side])==terminal
                and guards.distinct([r[1 if side==0 else -2] for r in routes])):
            for r in routes:
                r.insert(1 if side==0 else -1,key)
            changed = True
    return changed


def missing_terminal(args):
    """Identify a single missing supply end on otherwise fully typed routes."""
    paths, labels, roles = (args.get(k) for k in ("routes", "labels", "components"))
    if (not isinstance(labels, dict) or not isinstance(roles, dict) or labels.keys() != roles.keys()
            or not guards.routes(paths, labels) or not guards.covered(paths, labels)):
        return
    for side, other_side, role, opposite in ((-1, 0, "negative", "positive"), (0, -1, "positive", "negative")):
        other = paths[0][other_side]
        if (role in roles.values() or roles[other] != opposite or list(roles.values()).count(opposite) != 1
                or not all(path[other_side] == other and roles[path[side]] in circuits.INTERIOR
                           for path in paths)):
            continue
        key = next(f"t{i}" for i in range(len(labels)+1) if f"t{i}" not in labels)
        return key, role


def repair_junctions(before, after):
    """Move a terminal's branching role only across newly inserted, shared junctions."""
    routes = after.get("routes")
    old = before.get("routes")
    roles = after.get("components")
    if (not isinstance(roles, dict) or not isinstance(old, list) or len(old) < 2
            or not isinstance(routes, list) or len(routes) != len(old)
            or not guards.routes(old + routes) or not _preserved_paths(old, routes)):
        return []
    existing = {k for path in old for k in path}
    changed = []
    for role, step in (("split", 1), ("merge", -1)):
        terminal = before.get(role)
        if not all(row[::step][0] == terminal for row in old + routes):
            continue
        if not guards.branching([row[::step][1] for row in old]):
            continue
        shared = circuits.common_lead([row[::step] for row in routes])
        if (1 < len(shared) < min(map(len, routes)) and guards.disjoint(shared[1:], list(existing))
                and roles.get(shared[-1]) == "junction"):
            after[role] = shared[-1]
            changed.append(role)
    return changed


def check_repair(op, before, after, fields):
    """A correction can group existing anchors or complete missing route segments."""
    if not isinstance(before, dict) or not isinstance(after, dict):
        return
    if op == "sketch" and isinstance(before.get("commands"), list):
        from ..drawing.drawing_commands import sketch_stroke
        old, new = before["commands"], after["commands"]
        require(len(new) == len(old) or not old, "Keep the sketch command order.")
        for i, (a,b) in enumerate(zip(old,new)):
            if a == b:
                continue
            require(f"args.commands.{i}" in fields, "Keep each complete sketch command unchanged.")
            if previous := sketch_stroke(a):
                current = sketch_stroke(b)
                ids = {s["id"] for cmd in old if (s := sketch_stroke(cmd)) and "id" in s}
                editable = {k for k in ("from","to","owner") if k in previous and previous[k] not in ids}
                require(editable and current and previous.keys() == current.keys()
                        and all(previous[k] == current[k] for k in previous.keys()-editable)
                        and ("owner" not in editable or a.split(None,5)[-1] == b.split(None,5)[-1]),
                        "Correct only undeclared sketch references.")
    if op == "attachments" and "args.anchors" in fields and isinstance(before.get("anchors"), list):
        from ..drawing.constructions import POSITIONS
        def inventory(stations):
            return Counter((POSITIONS.get(s["position"], s["position"]), item)
                           for s in stations for item in s["items"])
        old, new = inventory(before["anchors"]), inventory(after["anchors"])
        if "pivot" in before:
            pivot = before["pivot"]
            key = (POSITIONS.get(pivot["position"], pivot["position"]), pivot["label"])
            if new[key] < old[key]:
                old[key] -= 1
        require(old == new, "Keep each hanging item at its supplied station.")
    if op in ("flow", "circuit") and "args.routes" in fields and isinstance(before.get("routes"), list):
        # Preserve every supplied path as an ordered subsequence. An incomplete
        # branch may be extended, but a different branch cannot replace it.
        require(_preserved_paths(before["routes"], after.get("routes")),
                "Preserve separate branches and keep existing route order.")
    if op == "network" and "args.checks" in fields and isinstance(before.get("checks"), list):
        from ..drawing.graphics import CHECKS
        require((set(before["checks"]) & CHECKS.keys()) - {"blockage"} <= set(after["checks"]),
                "Keep the supported network checks.")
    if op == "annotate":
        if isinstance(before.get("spans"), list):
            for i, span in enumerate(before["spans"]):
                if isinstance(span, dict) and f"args.spans.{i}" in fields:
                    require(isinstance(after["spans"][i], dict) and all(after["spans"][i].get(k) == span[k]
                                for k in ("exact", "speaker", "label", "style") if k in span),
                            "Keep the requested text, speaker and label when correcting a bracket.")
        if isinstance(before.get("lines"), list):
            for i, line in enumerate(before["lines"]):
                if not isinstance(line, dict) or f"args.lines.{i}.parts" not in fields:
                    continue
                parts = line.get("parts")
                if isinstance(parts, list):
                    def inserts(items):
                        return [p for p in items if isinstance(p, dict) and "insert" in p]
                    require(inserts(parts) == inserts(after["lines"][i]["parts"]),
                            "Keep each supplied word, its location and its original reference.")


def _missing_fields(gaps, schema, value, path):
    """Descend only through declared schema properties and positional array items."""
    if isinstance(value,dict):
        if "oneOf" in schema:
            choices = [s for s in schema["oneOf"] if s.get("type") == "object"
                       and value.keys() <= s.get("properties",{}).keys()]
            if len(choices) != 1:
                return
            schema = choices[0]
        for name,spec in schema.get("properties",{}).items():
            if name in value and value[name] is not None:
                _missing_fields(gaps, spec, value[name], (*path,name))
            elif name in schema.get("required",()):
                gaps.add((*path,name),spec)
    elif isinstance(value,list) and schema.get("type")=="array":
        fixed = schema.get("prefixItems",())
        for i in range(max(len(value),schema.get("minItems",0))):
            spec = fixed[i] if i<len(fixed) else schema.get("items")
            if not isinstance(spec,dict):
                continue
            if i>=len(value) or value[i] is None:
                gaps.add((*path,i),spec)
            else:
                _missing_fields(gaps,spec,value[i],(*path,i))


def arguments(gaps, op, args, prefix, *, prior=None, schematic=False, failure=None):
    """Find missing inputs, preserving partial study updates and all supplied operands."""
    if not isinstance(args, dict):
        return
    source = {**(prior or {}), **args}
    schema = argument_schema(op, source)
    if not schema:
        return
    if op == "annotate" and "lines" in source:
        annotation_gaps(gaps, source, prefix, generated=schematic)
        if "example" in schema["properties"]:
            spec = schema["properties"]["example"]
            lines = source["lines"]
            if isinstance(lines,list) and 1<=len(lines)<=2:
                spec = deepcopy(spec)
                spec["properties"]["claims"]["minItems"] = len(lines)
            if isinstance(source.get("example"),dict):
                _missing_fields(gaps,spec,source["example"],(*prefix,"example"))
            elif isinstance(source.get("requirements"),dict) and source["requirements"].get("example") is True:
                gaps.add((*prefix,"example"),spec)
        return
    _missing_fields(gaps,schema,source,prefix)
    if op == "annotate" and isinstance(source.get("copy"), dict):
        copy = source["copy"]
        sentence, word = copy.get("source"), copy.get("word")
        if (isinstance(sentence, str) and len(sentence) <= 256 and isinstance(word, str)
                and word.strip() and len(word) <= 24):
            # A copied word may occur more than once. Only the model can
            # disambiguate it. Preserve the sentence, insertion and arrow.
            occurrences = [sentence[:i].rstrip() for i in range(len(sentence)) if sentence.startswith(word, i)]
            before = copy.get("beforePrinted")
            if occurrences and (len(occurrences) > 1 or "beforePrinted" in copy) and not (
                    isinstance(before, str) and sentence.startswith(before)
                    and sentence[len(before):].lstrip().startswith(word)):
                gaps.add((*prefix, "copy", "beforePrinted"),
                         {"type": "string", "enum": occurrences, "description": "Prefix BEFORE the printed word."})
            if copy.get("beforeGap") is not None and not (
                    isinstance(copy["beforeGap"], str) and sentence.startswith(copy["beforeGap"])):
                gaps.add((*prefix, "copy", "beforeGap"), "Exact prefix from source up to the insertion point.")
        return
    if op == "attachments":
        from ..drawing.constructions import StationConflict
        if isinstance(failure, StationConflict):
            gaps.add((*prefix,"anchors"), "Group each hanging chain at one position, top to bottom. "
                     "Keep all item labels and positions. Omit the pivot from anchors.")
    if op in ("flow", "circuit") and not prior and isinstance(source.get("labels"), dict):
        routes = source.get("routes")
        if (schematic or op == "circuit") and isinstance(routes, list):
            for i, path in enumerate(routes):
                if not isinstance(path,list):
                    continue
                for j,key in enumerate(path):
                    if isinstance(key,str) and key not in source["labels"]:
                        gaps.add((*prefix,"routes",i,j), "Use the declared ID for this exact component. "
                                 "Keep the route order, terminals and all other components. "
                                 "Return null if no declared ID matches.")
        if guards.routes(routes, source["labels"]):
            missing = set(source["labels"]).difference(k for path in routes for k in path)
            if missing:
                gaps.add((*prefix,"routes"), "Complete physical paths including unused IDs "
                         + json.dumps(sorted(missing)) + ". Preserve existing order and all open branches.")
    if op == "circuit" and not prior and isinstance(source.get("routes"), list):
        # The two terminals follow from path order. Only the model can name the remaining roles.
        roles = source.get("components")
        if schematic and "components" not in source:
            gaps.add((*prefix,"components"),schema["properties"]["components"])
        elif isinstance(roles,dict):
            ids = dict.fromkeys(k for path in source["routes"] if isinstance(path,list)
                                for k in path[1:-1] if isinstance(k,str))
            # An unused label added by a route completion also needs a role.
            # The supply endpoints are already fixed by the original paths.
            if schematic and isinstance(source.get("labels"), dict) and guards.routes(source["routes"]):
                used = {k for p in source["routes"] for k in p}
                ids.update(dict.fromkeys(k for k in source["labels"] if k not in used))
            for key in ids:
                if isinstance(source.get("labels"),dict) and key not in source["labels"]:
                    continue
                if key not in roles:
                    gaps.add((*prefix,"components",key),"Electrical role: lamp, resistor, switch, junction or wire")
    if op == "sketch" and isinstance(source.get("commands"),list):
        from ..drawing.drawing_commands import sketch_stroke
        from .operation_spec import OPERATIONS
        strokes = [sketch_stroke(c) for c in source["commands"]]
        ids = sorted(s["id"] for s in strokes if s and "id" in s)
        for i,(command,stroke) in enumerate(zip(source["commands"], strokes)):
            if command is not None and not stroke:
                gaps.add((*prefix,"commands",i),"One corrected command string. "+OPERATIONS["sketch"])
            elif stroke and ids and all(strokes) and any(
                    k in stroke and stroke[k] not in ids for k in ("from","to","owner")):
                gaps.add((*prefix,"commands",i), "Return this command with only the undeclared references "
                         "corrected. Available IDs: " + ", ".join(ids))
    if op == "network" and isinstance(source.get("links"), list):
        if schematic and _loops(source) and not source.get("stays"):
            gaps.add((*prefix,"stays"), "Array of {node,event,evidence} for explicitly unchanged states. "
                     "Use the link label as event. Quote the original input verbatim as evidence or return null.")
        from ..drawing.graphics import CHECKS
        checks = source.get("checks")
        allowed = [k for k in CHECKS if k != "blockage"]
        if (isinstance(checks, list) and all(isinstance(k, str) for k in checks)
                and (len(set(checks)) != len(checks) or any(k not in allowed for k in checks))):
            gaps.add((*prefix,"checks"), "Array of distinct checks from " + ", ".join(allowed) +
                     ". Retain all applicable valid checks. An explicit stay is a return.")
        from ..drawing.relationships import draft_review
        review = draft_review(source)
        disputed = set()
        if (review and not review.duplicates and not review.valid and len(review.decisions) == 1
                and "ordered" not in source["checks"]):
            disputed.update(review.missing)
            for pair in review.repeated:
                disputed.update(pair)
        for i,link in enumerate(source["links"]):
            if i in disputed and link[0] != link[1]:
                gaps.add((*prefix,"links",i,2),
                         "Only the condition for this decision exit, from " + link[0] + " to " + link[1] +
                         ". Give a distinct outcome (1–24 characters) in the original language. "
                         "Use the requested action when it names the outcome. Do not invent a condition.")
            elif (isinstance(link, list) and len(link)==2 and
                    (source.get("legend") is True or link[0]==link[1])):
                gaps.add((*prefix,"links",i,2), "Short relationship or event label from the request")
        if schematic and isinstance(source.get("stays"),list):
            for i, stay in enumerate(source["stays"]):
                if not isinstance(stay,dict) or not isinstance(stay.get("node"),str):
                    continue
                node = stay["node"]
                events = [edge[2] for edge in source["links"] if isinstance(edge,list) and len(edge)==3
                          and edge[:2]==[node,node] and isinstance(edge[2],str)]
                if len(events)==1 and stay.get("event")!=events[0]:
                    gaps.add((*prefix,"stays",i,"event"),
                             "Copy the existing self-loop label exactly if supported by this declaration's "
                             "unchanged source evidence. Otherwise return null.")


def annotation_gaps(gaps, args, prefix, *, generated=False):
    from ..drawing.figures import passage
    # Validate just the source and the references independently of any counts.
    lines = args["lines"]
    if not isinstance(lines, list) or not 1 <= len(lines) <= 2:
        return
    complete_lines = True
    for i,line in enumerate(lines):
        if not isinstance(line, dict):
            gaps.add((*prefix,"lines",i), "One {source,parts} line with the exact source and ordered {id,text} parts")
            complete_lines = False
            continue
        if not isinstance(line.get("source"),str):
            gaps.add((*prefix,"lines",i,"source"), "This exact original sentence including all whitespace")
            complete_lines = False
            if "parts" in line:
                continue
        if not isinstance(line.get("parts"), list) or not line["parts"]:
            gaps.add((*prefix,"lines",i,"parts"), "Ordered {id,text} parts covering this exact source")
            complete_lines = False
            continue
        try:
            passage(dict(lines=[line], spans=[], pointers=[], requirements={}), check_marks=False)
        except InvalidFigure:
            complete_lines = False
            parts = line["parts"]
            inserts = [j for j, p in enumerate(parts) if isinstance(p, dict) and "insert" in p]
            if generated and len(inserts) == 1:
                # If only the insertion anchors failed, preserve every fragment.
                j, = inserts
                trial = parts.copy()
                trial[j] = {k: v for k, v in parts[j].items() if k != "between"}
                try:
                    passage(dict(lines=[dict(line, parts=trial)], spans=[], pointers=[]), check_marks=False)
                except InvalidFigure:
                    pass
                else:
                    gaps.add((*prefix,"lines",i,"parts",j,"between"),
                             "The two original IDs immediately before and after the supplied word. "
                             "Use ^ or $ only if no original word is on that side.")
                    continue
            gaps.add((*prefix,"lines",i,"parts"),
                     "Cover the source exactly once, preserving punctuation and referenced IDs. "
                     "Use {id,text} for original fragments. Keep supplied words as {id,insert,between,copyFrom}.")
        else:
            if generated:
                for j, part in enumerate(line["parts"]):
                    if "insert" in part and "between" not in part:
                        gaps.add((*prefix,"lines",i,"parts",j,"between"),
                                 "Pair of adjacent source IDs bounding the requested gap, ^ or $ at line edges.")
    limits = args.get("requirements", {})
    if not isinstance(limits, dict):
        return
    empty = not args.get("notes") and args.get("spans")==[] and args.get("pointers")==[] and not any(
        limits.get(k) for k in ("spans","pointers"))
    both_zero = limits.get("spans")==0 and limits.get("pointers")==0
    for key, cap, shape in (("spans",10,"{exact,start,end,label} inclusive IDs matching exact text in a line"),
                            ("pointers",4,"{from,to} distinct part IDs")):
        items = args.get(key)
        count = limits.get(key)
        if empty and (count is None or both_zero):
            # Zero of both kinds contradicts the annotation contract. Preserve
            # the text and let the model choose which annotation is needed.
            gaps.add((*prefix,key), "Array of "+shape+". Include at least one mark across spans and pointers.")
            if both_zero:
                gaps.add((*prefix,"requirements",key), "Corrected count matching the returned "+key)
            continue
        if key not in args or not isinstance(items, list):
            gaps.add((*prefix,key), "Array of "+shape)
            continue
        if type(count) is int and len(items)<count<=cap:
            for index in range(len(items),count):
                gaps.add((*prefix,key,index), "One additional "+shape)
        valid = []
        for i,item in enumerate(items[:cap]):
            if isinstance(item, dict):
                absent = [name for name in (("start","label") if key=="spans" else ("from","to"))
                          if name not in item]
                if generated and key == "spans":
                    if "exact" not in item and any(
                            isinstance(p,dict) and "insert" in p for line in lines if isinstance(line,dict)
                            and isinstance(line.get("parts"),list) for p in line["parts"]):
                        absent.append("exact")
                    if "label" in item:
                        label = item["label"]
                        if not isinstance(label, str) or not label.strip() or len(label) > 18:
                            absent.append("label")
                if generated and complete_lines:
                    ids = [p["id"] for line in lines for p in line["parts"]]
                    refs = ("start","end","speaker") if key == "spans" else ("from","to")
                    unknown = [name for name in refs if name in item and item[name] not in ids]
                    if unknown:
                        for name in unknown:
                            gaps.add((*prefix,key,i,name),{"type":"string","enum":ids,
                                "description":"Select only the unresolved "+name+" from these original IDs."})
                        if not absent:
                            continue
                if absent:
                    for name in absent:
                        expected = {"label": {"type": "string", "minLength": 1, "maxLength": 10},
                                    "exact": "Exact requested text"}
                        gaps.add((*prefix,key,i,name), expected.get(name, "Visible part ID"),
                                 shorten=generated and name == "label")
                    continue
            if not complete_lines:
                continue
            try:
                passage(dict(lines=lines, **{key:[*valid,item], "spans" if key=="pointers" else "pointers":[]}),
                        check_marks=False)
            except InvalidFigure:
                if (generated and key == "spans" and "example" in args and isinstance(item, dict)
                        and item.keys() <= {"start", "end", "exact", "label"}
                        and isinstance(item.get("exact"), str) and item["exact"].strip()):
                    # Keep the supplied text and label immutable. The correction
                    # can name only the two visible endpoints, even for one part.
                    ids = [p["id"] for line in lines for p in line["parts"] if p.get("text", "").strip()]
                    for name, side in (("start", "First"), ("end", "Last")):
                        gaps.add((*prefix, key, i, name), {
                            "type": "string", "enum": ids,
                            "description": side + " inclusive part ID of the unchanged exact text. "
                                           "Use the same ID twice for one part."})
                else:
                    gaps.add((*prefix,key,i), "One corrected "+shape)
            else:
                valid.append(item)
        if key == "pointers" and generated and complete_lines and len(valid) == len(items):
            # A valid ID can still point to the wrong quotation. Only the
            # destination is unresolved for a single arrow from this speaker.
            spans = args.get("spans")
            if not isinstance(spans, list):
                continue
            for span in spans:
                if not isinstance(span, dict) or "speaker" not in span:
                    continue
                speaker = span["speaker"]
                targets = [s.get("start") for s in spans if isinstance(s, dict) and s.get("speaker") == speaker]
                outgoing = [i for i, p in enumerate(valid) if p["from"] == speaker]
                if len(targets) == len(outgoing) == 1 and valid[outgoing[0]]["to"] != targets[0]:
                    gaps.add((*prefix, key, outgoing[0], "to"), "First part ID of this speaker's quoted span")
