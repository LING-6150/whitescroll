"""Acyclic logic diagrams. Only primary inputs may supply bit values."""
from dataclasses import dataclass

from ..drawing import graphics
from ..drawing.figures import array, fields, require
from ..lean import guards, runtime
from ..planner import verbatim

LAYOUTS = ("horizontal", "vertical")


@dataclass
class Diagram:
    inputs: dict
    gates: dict
    outputs: dict
    order: list

    def facts(self, names=None):
        """Keep every wire, including the identity of a shared intermediate signal."""
        if names is None:
            names = {k:k for k in (*self.inputs, *self.gates)}
        return [self.inputs,
                {names[k]: (kind, sorted(names[s] for s in sources))
                 for k, (kind, sources) in self.gates.items()},
                {port:names[key] for port,key in self.outputs.items()}]

    def align(self, other):
        """Bind only local gate IDs. The shared confirmation guard compares all facts."""
        names = {k:k for k in self.inputs}
        if self.inputs.keys() != other.inputs.keys() or len(self.gates) != len(other.gates):
            return None
        # User-visible output names anchor otherwise interchangeable gates.
        anchored = [(other.outputs.get(port), key) for port,key in self.outputs.items()]

        def bind(index):
            if index == len(other.order):
                return other.facts(names)
            key = other.order[index]
            kind, sources = other.gates[key]
            required = {names[s] for s in sources}
            for target,(op, incoming) in self.gates.items():
                if target in names.values() or op != kind or set(incoming) != required:
                    continue
                if any((key == a) != (target == b) for a,b in anchored):
                    continue
                names[key] = target
                result = bind(index + 1)
                if result is not None:
                    return result
                del names[key]
            return None
        return bind(0)

    def render(self, title, layout):
        levels = self.inputs.copy()
        labels = {k:k for k in levels}
        edges = []
        show = any(v is not None for v in levels.values())

        def wire(a, b):
            edge = dict(source=a, target=b)
            if show:
                edge["label"] = "?" if levels[a] is None else str(int(levels[a]))
            edges.append(edge)

        for key in self.order:
            kind, sources = self.gates[key]
            labels[key] = kind.upper()
            levels[key] = runtime.signal(kind, [levels[s] for s in sources])
            for s in sources:
                wire(s, key)
        # An output name may also be the ID of its driver. Keep the sink
        # separate so the last wire has a direction and a visible value.
        for name, source in self.outputs.items():
            key = name
            if key in labels:
                key = next(f"out{i}" for i in range(len(labels)+1) if f"out{i}" not in labels)
            labels[key] = name
            wire(source, key)
        nodes = [dict(id=k, label=v) for k,v in labels.items()]
        return graphics.render(dict(title=title, nodes=nodes, edges=edges, layout=layout))


def parse(args):
    fields(args, "inputs gates outputs layout")
    require(args["layout"] in LAYOUTS, "Choose horizontal or vertical signal flow.")
    limit = graphics.MAX_NODES
    inputs, gates, outputs = {}, {}, {}
    for item in array(args["inputs"], 1, limit):
        fields(item, "name value")
        key, value = verbatim(item["name"], 32), item["value"]
        require(key not in inputs and (value is None or type(value) is int and value in (0,1)),
                "Give each input once, with value 0, 1 or null.")
        inputs[key] = None if value is None else bool(value)
    edges = []
    for gate in array(args["gates"], 1, limit):
        fields(gate, "id kind sources")
        key, kind = verbatim(gate["id"], 32), gate["kind"]
        sources = [verbatim(v, 32) for v in array(gate["sources"], 1, limit)]
        require(key not in gates and key not in inputs, "Each gate needs its own signal ID.")
        require(kind in runtime.GATES and guards.distinct(sources),
                "Choose a supported gate and distinct input wires.")
        runtime.check_arity(kind, len(sources))
        gates[key] = kind, sources
        edges.extend(dict(source=k, target=key) for k in sources)
    for output in array(args["outputs"], 1, limit):
        fields(output, "name source")
        key = verbatim(output["name"], 32)
        require(key not in outputs and key not in inputs, "Give each output its own port name.")
        outputs[key] = verbatim(output["source"], 32)
    ids = [*inputs, *gates]
    require(len(ids)+len(outputs) <= limit and len(edges)+len(outputs) <= graphics.MAX_EDGES,
            "Too many logic ports, gates or wires for one diagram.")
    used = [e["source"] for e in edges] + list(outputs.values())
    require(guards.same_ids(ids, used), "Every signal must be declared and lead to an output.")
    reach = runtime.closure(ids, [(e["source"], e["target"]) for e in edges])
    require(not any(a == b for a,b in reach), "Combinational logic cannot have feedback.")
    ranks = graphics.layers([dict(id=k) for k in ids], edges)
    return Diagram(inputs, gates, outputs, [k for row in ranks for k in row if k in gates])
