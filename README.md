# Discrete Curvature Graph Explorer

Draw a graph, change a single edge and see how the geometry of its neighbourhood changes. Compare **Ollivier–Ricci curvature on edges** with **Bakry–Émery curvature on vertices** in the same interactive editor.

[Quick start](#quick-start) · [First experiment](#first-experiment) · [Controls](#controls) · [Mathematics](#mathematics) · [API](#api)

![Ollivier–Ricci curvature of two triangles. The bridge has curvature −0.333 and the triangle edges have positive curvature.](docs/edges.svg)

Two triangles share a single bridge. At half idleness, the outer edges have curvature **3/4**, while the bridge has curvature **−1/3**. Switch to Bakry–Émery and the two endpoints of the bridge stand out.

![Bakry–Émery curvature on the same graph. The bridge endpoints have curvature −0.732 and the four outer vertices have curvature 2.219.](docs/vertices.svg)

*Both diagrams show the Barbell preset. Values are rounded to three decimals. Colours indicate sign. The editor also scales colour intensity by the largest absolute value in each calculation.*

## Quick start

Use Python 3.10 or newer. The browser loads Cytoscape.js from jsDelivr, so the first page load needs internet access.

```bash
git clone https://github.com/ibaa-13/olliver-ricci.git
cd olliver-ricci
python -m venv .venv
```

Activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS and Linux. Then run

```bash
python -m pip install -r requirements.txt
python main.py
```

Open [localhost:5000](http://127.0.0.1:5000). Set the `PORT` environment variable to change the port.

## First experiment

1. Select **Barbell** under **Known graphs**. Loading a preset replaces the current graph.
2. Keep **Ollivier-Ricci** and set idleness to **0.5**. Click **Calculate** or press **R**.
3. Click the method title, choose **Bakry–Émery** and calculate again. Compare vertices 3 and 4 with the outer vertices.
4. Double-click the bridge, press **Delete** and recalculate. Both components are now triangles. Every vertex has curvature **2.5**.

Try these checks with the other presets. Each entry applies to every edge or vertex in its graph.

| Preset | Ollivier–Ricci (α = 0.5) | Bakry–Émery |
|---|---:|---:|
| Cycle C₆ | 0 | 0 |
| Complete K₄ | 2/3 | 3 |

## Controls

| Action | Gesture |
|---|---|
| Add a vertex | Click empty space |
| Connect vertices | Drag from one unselected vertex to another |
| Select a vertex or edge | Double-click it |
| Select multiple elements | Drag a box on the canvas. Hold Ctrl or Shift to extend the selection |
| Move a vertex | Select it, then drag |
| Clear or remove the selection | Esc to clear, Delete or Backspace to remove |
| Recalculate | **R** outside a text field, or **Calculate** |
| Recenter the drawing | **Fit graph** |
| Save or restore a graph | Expand **Graph JSON**. Copy the text to save it, or paste and click **Import JSON** |

The editor supports simple, undirected, unweighted graphs with up to **200 vertices and 1,000 edges**. Moving a vertex only changes its position. After editing the topology, calculate again. JSON exports include positions, method settings and any computed values.

## Mathematics

### Ollivier–Ricci

A lazy random walk leaves mass $\alpha$ at each vertex $x$ and distributes the remaining mass uniformly among its neighbours. For an edge $xy$,

$$
\kappa_\alpha(x,y) = 1 - \frac{W_1(m_x^\alpha,m_y^\alpha)}{d(x,y)}.
$$

The [transport solver](curvatures/ollivier.py) uses shortest-path distances as costs and SciPy HiGHS to find the minimum transport cost. Here $d(x,y)=1$. On the barbell graph, moving mass across the bridge costs more than one unit because each endpoint has neighbours in a different triangle.

### Bakry–Émery

The [vertex solver](curvatures/bakry_emery.py) uses the unnormalised Laplacian $\Delta f(x)=\sum_{y\sim x}(f(y)-f(x))$. It finds the largest $K$ satisfying $\Gamma_2(f)(x)\ge K\Gamma(f)(x)$ for every function $f$. Eliminating the second neighbourhood by a Schur complement reduces the calculation to a smallest-eigenvalue problem. Isolated vertices have no finite optimal bound and are omitted from the values and colour scale.

## API

`GET /api/curvatures` lists methods, parameters and availability. Send a graph to `POST /api/curvature` using the following JSON body.

```json
{
  "curvature": "ollivier",
  "parameters": {"alpha": 0.5},
  "nodes": [{"id": "a"}, {"id": "b"}],
  "edges": [{"id": "ab", "source": "a", "target": "b"}]
}
```

The returned `values` array contains `{"id": "ab", "value": 1.0}`. For vertex results, use `"curvature": "bakry-emery"` and empty parameters. The editor's saved JSON nests method settings under `curvature`, while the API accepts a method ID and separate parameters.

## Development

Run the numerical and API tests from the repository root.

```bash
python -m unittest discover -s tests -v
```

To add a method, copy [the template](curvatures/new_curvature_template.py), implement `compute` and register it in [the catalogue](curvatures/registry.py). Choose `edges`, `nodes` or `graph` as the result target. The [editor](static/app.js) builds its method menu and numeric controls from that catalogue.
