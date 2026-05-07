from flask import Flask, render_template, request, redirect, url_for
import importlib.util
import os
import sys

app = Flask(__name__, template_folder='templates')
ROOT = os.path.dirname(os.path.dirname(__file__))


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    # ensure repo root in sys.path so modules can import arbol
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    spec.loader.exec_module(mod)
    return mod


def format_path_from_nodo(nodo, initial=None):
    if nodo is None:
        return None
    path = []
    cur = nodo
    # if nodo has get_padre, traverse
    try:
        while cur.get_padre() is not None:
            path.append(cur.get_datos())
            cur = cur.get_padre()
        if initial is not None:
            path.append(initial)
        else:
            path.append(cur.get_datos())
    except Exception:
        # fallback: try to handle if nodo is simple list
        return nodo
    path.reverse()
    return path


@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    error = None
    if request.method == 'POST':
        kind = request.form.get('kind')
        try:
            if kind == 'carretera':
                # load module
                mod = load_module(os.path.join(ROOT, 'carretera_UCS.py'), 'carretera_mod')
                conex = getattr(mod, 'conexiones', {})
                inicio = request.form.get('car_start', '').strip()
                destino = request.form.get('car_goal', '').strip()
                if not inicio or not destino:
                    raise ValueError('Ingresa ciudad inicial y ciudad destino')
                nodo_sol = mod.buscar_solucion_UCS(conex, inicio, destino)
                if nodo_sol is None:
                    error = 'No se encontró solución'
                else:
                    path = format_path_from_nodo(nodo_sol, initial=inicio)
                    # try to get total cost and append as final line formatted
                    try:
                        costo = nodo_sol.get_costo()
                        path = list(path) if not isinstance(path, list) else path
                        path.append(f"Costo total: {costo:,} KM")
                    except Exception:
                        pass
                    result = path

            elif kind == 'puzzle_dfs':
                mod = load_module(os.path.join(ROOT, 'Puzzle_Lineal_DFS.py'), 'puzzle_dfs_mod')
                inicio_raw = request.form.get('puzzle_start', '')
                destino_raw = request.form.get('puzzle_goal', '')
                inicio = [int(x.strip()) for x in inicio_raw.split(',') if x.strip()!='']
                destino = [int(x.strip()) for x in destino_raw.split(',') if x.strip()!='']
                nodo_sol = mod.buscar_solucion_DFS(inicio, destino)
                if nodo_sol is None:
                    error = 'No se encontró solución'
                else:
                    path = format_path_from_nodo(nodo_sol, initial=inicio)
                    result = path

            elif kind == 'puzzle_heur':
                mod = load_module(os.path.join(ROOT, 'Puzzle_heuristica.py'), 'puzzle_heur_mod')
                from arbol import Nodo
                inicio_raw = request.form.get('puzzle_start_h', '')
                destino_raw = request.form.get('puzzle_goal_h', '')
                inicio = [int(x.strip()) for x in inicio_raw.split(',') if x.strip()!='']
                destino = [int(x.strip()) for x in destino_raw.split(',') if x.strip()!='']
                nodo_inicial = Nodo(inicio)
                visitados = []
                nodo_sol = mod.buscar_solucion_heuristica(nodo_inicial, destino, visitados)
                if nodo_sol is None:
                    error = 'No se encontró solución'
                else:
                    path = format_path_from_nodo(nodo_sol, initial=inicio)
                    result = path
            else:
                error = 'Tipo de búsqueda no válido'
        except Exception as e:
            error = str(e)

    return render_template('index.html', result=result, error=error)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5603'))
    app.run(host='0.0.0.0', port=port, debug=True)
