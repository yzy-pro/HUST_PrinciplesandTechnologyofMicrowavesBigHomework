"""Export native CST plots and numerical results for the experiment report."""

import json
from pathlib import Path
import re
import sys

from cst_simulate import ROOT, MODELS
import cst.interface
import cst.results
import numpy as np


def export(key):
    spec = MODELS[key]
    out = ROOT / 'results' / key
    d = cst.interface.DesignEnvironment.connect_to_any_or_new()
    d.set_quiet_mode(False)
    p = d.open_project(str(ROOT / 'simulations' / f'{spec["name"]}.cst'))
    p.activate()
    m = p.model3d
    tree = m.get_tree_items()
    reader = cst.results.ProjectFile(p.filename(), allow_interactive=True).get_3d()
    manifest = []
    for path in reader.get_tree_items():
        if not any(token in path for token in ['S-Parameters', 'Wave Impedance', 'Line Impedance',
                                               'Cutoff Frequency', '\\Gamma\\', '\\Balance\\',
                                               'Reference Impedance', '\\Energy\\']):
            continue
        item = reader.get_result_item(path)
        x, y = np.asarray(item.get_xdata()), np.asarray(item.get_ydata(), dtype=complex)
        if x.size == 0:
            continue  # Scalar port values are already recorded in solver_info.json.
        name = re.sub(r'[^a-zA-Z0-9_.-]', '_', path)+'.csv'
        np.savetxt(out / name, np.column_stack([x, y.real, y.imag]), delimiter=',',
                   header='x,real,imag', comments='')
        manifest.append(dict(path=path, file=name, xlabel=item.xlabel, ylabel=item.ylabel))
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2, default=str), encoding='utf-8')

    fields = [(f'port_{label}{mode}', f'2D/3D Results\\Port Modes\\Port1\\{label}{mode}')
              for mode in range(1, spec['modes']+1) for label in ['e', 'h']]
    fields += [(f'{label}_volume', next(path for path in tree
                    if path.startswith(f'2D/3D Results\\{label.upper()}-Field\\')))
               for label in ['e', 'h']]
    for name, path in fields:
        print('EXPORT', key, name, flush=True)
        if not m.SelectTreeItem(path):
            raise RuntimeError(f'Cannot select {path}')
        a = m.ASCIIExport
        a.Reset()
        a.FileName(str(out / f'{name}.txt'))
        a.Mode('FixedNumber')
        a.StepX(41)
        a.StepY(41)
        a.StepZ(1 if name.startswith('port_') else 41)
        a.ExportCoordinatesInMeter(False)
        a.Execute()
        par = spec['parameters']
        if key == 'rect':
            xmin, xmax, ymin, ymax = 0, par['a'], 0, par['b']
        else:
            radius = par['R'] if key == 'circle' else par['ro']
            xmin, xmax, ymin, ymax = -radius, radius, -radius, radius
        zmax = 0.1 if name.startswith('port_') else par['L']
        dx, dy = xmax-xmin, ymax-ymin
        xmin, xmax = xmin-.2*dx, xmax+.5*dx
        ymin, ymax = ymin-.25*dy, ymax+.25*dy
        image_path = str(ROOT / 'figures' / f'{key}_{name}_cst.png')
        view = 'Front' if name.startswith('port_') else 'Perspective'
        p.schematic.execute_vba_code(f'''Sub Main()
SelectTreeItem "{path}"
Plot.Wireframe True
Plot.ShowTextbox False
Plot.RestoreView "{view}"
Plot.ZoomToRegion {xmin}, {ymin}, 0, {xmax}, {ymax}, {zmax}
Plot.Update
Plot2D3D.ExportImage "{image_path}", 1600, 1100
End Sub''')
    p.save()
    history = m._GetHistory()['list']
    macro = 'Sub Main()\n' + '\n'.join(
        "' " + block['name'] + '\n' + block['contents']
        for block in history if not block['exclude']) + '\nEnd Sub\n'
    (ROOT / 'simulations' / f'{spec["name"]}_history.bas').write_text(macro, encoding='utf-8')
    print('EXPORTED', key, flush=True)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for key in sys.argv[1:] or MODELS:
        export(key)
