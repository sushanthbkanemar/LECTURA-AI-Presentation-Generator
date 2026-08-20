from graphviz import Digraph
from graphviz.backend.execute import ExecutableNotFound
import os
import os
os.environ["PATH"] += os.pathsep + r"C:\Program Files\Graphviz\bin"
# allow external configuration of the dot binary path
if "GRAPHVIZ_DOT" in os.environ:
    Digraph._engine = os.environ["GRAPHVIZ_DOT"]

def generate_diagram(topic):

    dot = Digraph()

    dot.node("A", "Input")
    dot.node("B", topic)
    dot.node("C", "Output")

    dot.edges(["AB", "BC"])

    path = "generated_ppts/diagram"

    # ensure output directory exists
    os.makedirs(os.path.dirname(path), exist_ok=True)

    try:
        dot.render(path, format="png", cleanup=True)
    except ExecutableNotFound:
        raise RuntimeError(
            "Graphviz 'dot' executable not found. Install Graphviz and add to PATH "
            "(or set GRAPHVIZ_DOT env var to its full path). "
            "See https://graphviz.org/download/ for downloads."
        )

    return path + ".png"