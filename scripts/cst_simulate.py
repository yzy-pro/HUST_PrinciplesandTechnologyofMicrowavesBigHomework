"""Build and solve the three required CST 2026 time-domain experiments."""

import argparse
import json
from pathlib import Path
import sys
import time
import shutil

INSTALL = Path(r"D:\Program Files\CST Studio Suite 2026")
sys.path.insert(0, str(INSTALL / "AMD64/python_cst_libraries"))
import cst.interface

ROOT = Path(__file__).resolve().parents[1]
MODELS = {
    "rect": dict(name="Rect_TE10_TD", parameters=dict(a=22.86, b=10.16, L=60),
                 band=(8, 12), frequency=10, modes=1),
    "circle": dict(name="Circle_TE11_TD", parameters=dict(R=10, L=40),
                   band=(9.5, 10.5), frequency=10, modes=2),
    "coax": dict(name="Coax_TEM_TD", parameters=dict(ri=1, ro=2.3, L=30),
                 band=(1, 5), frequency=3, modes=1),
}


def build(project, key, spec):
    m = project.model3d
    lines = ['With Units', '.Geometry "mm"', '.Frequency "GHz"', '.Time "ns"', 'End With']
    lines += [f'StoreParameter "{name}", "{value}"' for name, value in spec['parameters'].items()]
    lines += ['ChangeSolverType "HF Time Domain"', 'With Background', '.Reset', '.Type "pec"',
              '.XminSpace "0"', '.XmaxSpace "0"', '.YminSpace "0"', '.YmaxSpace "0"',
              '.ZminSpace "0"', '.ZmaxSpace "0"', 'End With', 'With Boundary',
              '.Xmin "electric"', '.Xmax "electric"', '.Ymin "electric"', '.Ymax "electric"',
              '.Zmin "electric"', '.Zmax "electric"', 'End With', 'Component.New "guide"']
    if key == 'rect':
        lines += ['With Brick', '.Reset', '.Name "vacuum"', '.Component "guide"',
                  '.Material "Vacuum"', '.Xrange "0", "a"', '.Yrange "0", "b"',
                  '.Zrange "0", "L"', '.Create', 'End With']
        xr, yr = ('0', 'a'), ('0', 'b')
    else:
        radius, inner = ('R', '0') if key == 'circle' else ('ro', 'ri')
        lines += ['With Cylinder', '.Reset', '.Name "vacuum"', '.Component "guide"',
                  '.Material "Vacuum"', '.Axis "z"', f'.OuterRadius "{radius}"',
                  f'.InnerRadius "{inner}"', '.Xcenter "0"', '.Ycenter "0"',
                  '.Zrange "0", "L"', '.Segments "0"', '.Create', 'End With']
        xr = yr = (f'-{radius}', radius)
        if key == 'coax':
            lines += ['With Cylinder', '.Reset', '.Name "inner_conductor"',
                      '.Component "guide"', '.Material "PEC"', '.Axis "z"',
                      '.OuterRadius "ri"', '.InnerRadius "0"', '.Xcenter "0"',
                      '.Ycenter "0"', '.Zrange "0", "L"', '.Segments "0"', '.Create', 'End With']
    for n, orientation, z in [(1, 'zmin', '0'), (2, 'zmax', 'L')]:
        lines += ['With Port', '.Reset', f'.PortNumber "{n}"',
                  f'.NumberOfModes "{spec["modes"]}"', '.Coordinates "Free"',
                  f'.Orientation "{orientation}"', '.PortOnBound "True"',
                  f'.Xrange "{xr[0]}", "{xr[1]}"', f'.Yrange "{yr[0]}", "{yr[1]}"',
                  f'.Zrange "{z}", "{z}"', '.ReferencePlaneDistance "0"']
        if key == 'coax':
            lines += ['.PortImpedanceAndCalibration "True"',
                      f'.AddModeLineByPoint "1", "ri", "0", "{z}", "ro", "0", "{z}", "False"',
                      '.AddModeLine "1", "1", "1", "1"']
        lines += ['.Create', 'End With']
    f = spec['frequency']
    for label, field in [('e', 'Efield'), ('h', 'Hfield')]:
        lines += ['With Monitor', '.Reset', f'.Name "{label}-field (f={f})"',
                  '.Domain "Frequency"', f'.FieldType "{field}"', f'.Frequency "{f}"',
                  '.UseSubvolume "False"', '.Create', 'End With']
    lo, hi = spec['band']
    box_steps = 240 if key == 'coax' else 30
    lines += [f'Solver.FrequencyRange "{lo}", "{hi}"', 'Mesh.MeshType "PBA"',
              'With MeshSettings', '.SetMeshType "Hex"',
              '.Set "StepsPerWaveNear", "30"', f'.Set "StepsPerBoxNear", "{box_steps}"', 'End With',
              'With Solver', '.StimulationPort "1"', '.StimulationMode "1"',
              '.SteadyStateLimit "-40"', '.CalculateModesOnly "False"',
              '.AutoNormImpedance "False"', 'End With']
    macro = '\n'.join(lines)
    (ROOT / 'simulations' / f'{spec["name"]}_history.bas').write_text(macro, encoding='utf-8')
    m.add_to_history('Required experiment model and solver settings', macro)


def solve(key, refine=False):
    spec = MODELS[key]
    out = ROOT / 'simulations'
    out.mkdir(exist_ok=True)
    (ROOT / 'results' / key).mkdir(parents=True, exist_ok=True)
    d = cst.interface.DesignEnvironment.connect_to_any_or_new()
    d.set_quiet_mode(False)
    if refine:
        p = d.open_project(str(out / f'{spec["name"]}.cst'))
        p.activate()
        coarse = ROOT / 'results' / key / 'coarse_solver_info.json'
        if not coarse.exists():
            shutil.copy2(ROOT / 'results' / key / 'solver_info.json', coarse)
        print('REFINE', key, flush=True)
        box_steps = 240 if key == 'coax' else 30
        with d.quiet_mode_enabled():
            p.model3d.add_to_history('Refine wavelength and model size mesh limits',
                'With MeshSettings\n.SetMeshType "Hex"\n.Set "StepsPerWaveNear", "30"\n'
                f'.Set "StepsPerBoxNear", "{box_steps}"\nEnd With\n'
                'Solver.StimulationPort "1"\nSolver.StimulationMode "1"')
    else:
        p = d.new_mws()
        print('BUILD', key, flush=True)
        build(p, key, spec)
    p.save(str(out / f'{spec["name"]}.cst'))
    m = p.model3d
    m.Rebuild()
    m.Plot.RestoreView('Perspective')
    m.Plot.ZoomToStructure()
    m.Plot.ExportImage(str(ROOT / 'figures' / f'{key}_model.png'), 1600, 1000)
    print('SOLVE', key, flush=True)
    start = time.monotonic()
    try:
        if m.Solver.Start() != 1:
            raise RuntimeError(f'CST solver failed: {p.get_messages()}')
    finally:
        p.save()
        (ROOT / 'results' / key / 'messages.json').write_text(
            json.dumps(p.get_messages(), ensure_ascii=False, indent=2, default=str), encoding='utf-8')
    info = dict(model=spec, elapsed_seconds=time.monotonic()-start,
                mesh_cells=m.Mesh.GetNumberOfMeshCells(), ports=[])
    for n in (1, 2):
        for mode in range(1, spec['modes']+1):
            row = dict(port=n, mode=mode)
            for field, method in [('type','GetModeType'), ('frequency_ghz','GetFrequency'),
                                  ('cutoff_ghz','GetFcutoff'), ('beta','GetBeta'),
                                  ('wave_impedance_ohm','GetWaveImpedance'),
                                  ('line_impedance_ohm','GetLineImpedance')]:
                row[field] = getattr(m.Port, method)(n, mode)
            info['ports'].append(row)
    (ROOT / 'results' / key / 'solver_info.json').write_text(
        json.dumps(info, ensure_ascii=False, indent=2, default=str), encoding='utf-8')
    tree = m.get_tree_items()
    (ROOT / 'results' / key / 'tree.json').write_text(json.dumps(tree, indent=2), encoding='utf-8')
    print('DONE', key, json.dumps(info, default=str), flush=True)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser()
    parser.add_argument('model', choices=[*MODELS, 'all'])
    parser.add_argument('--refine', action='store_true', help='Refine and rerun existing projects')
    args = parser.parse_args()
    for model in MODELS if args.model == 'all' else [args.model]:
        solve(model, args.refine)
