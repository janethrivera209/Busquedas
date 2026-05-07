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
    results = {}
    error = None
    if request.method == 'POST':
        # which algorithms to run (checkboxes default to 'on')
        run_dfs_rec = request.form.get('run_dfs_rec') is not None
        run_dfs = request.form.get('run_dfs') is not None
        run_heur = request.form.get('run_heur') is not None

        # single pair of inputs for puzzle searches
        inicio_raw = request.form.get('puzzle_start_all', '')
        destino_raw = request.form.get('puzzle_goal_all', '')
        try:
            inicio = [int(x.strip()) for x in inicio_raw.split(',') if x.strip()!='']
            destino = [int(x.strip()) for x in destino_raw.split(',') if x.strip()!='']
        except Exception:
            inicio = []
            destino = []

        try:
            # DFS recursivo (archivo Puzzle_Lineal_BFS_rec.py)
            if run_dfs_rec:
                mod_rec = load_module(os.path.join(ROOT, 'Puzzle_Lineal_BFS_rec.py'), 'puzzle_rec_mod')
                from arbol import Nodo
                nodo_inicial = Nodo(inicio)
                visitados = []
                nodo_sol = mod_rec.buscar_solucion_DFS_rec(nodo_inicial, destino, visitados)
                if nodo_sol is None:
                    results['dfs_rec'] = None
                else:
                    results['dfs_rec'] = format_path_from_nodo(nodo_sol, initial=inicio)

            # DFS (archivo Puzzle_Lineal_DFS.py)
            if run_dfs:
                mod = load_module(os.path.join(ROOT, 'Puzzle_Lineal_DFS.py'), 'puzzle_dfs_mod')
                nodo_sol = mod.buscar_solucion_DFS(inicio, destino)
                if nodo_sol is None:
                    results['dfs'] = None
                else:
                    results['dfs'] = format_path_from_nodo(nodo_sol, initial=inicio)

            # Heurística (archivo Puzzle_heuristica.py)
            if run_heur:
                mod_h = load_module(os.path.join(ROOT, 'Puzzle_heuristica.py'), 'puzzle_heur_mod')
                from arbol import Nodo
                nodo_inicial_h = Nodo(inicio)
                visitados_h = []
                nodo_sol_h = mod_h.buscar_solucion_heuristica(nodo_inicial_h, destino, visitados_h)
                if nodo_sol_h is None:
                    results['heur'] = None
                else:
                    results['heur'] = format_path_from_nodo(nodo_sol_h, initial=inicio)

        except Exception as e:
            error = str(e)

    return render_template('index.html', results=results, error=error)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5603'))
    app.run(host='0.0.0.0', port=port, debug=True)
