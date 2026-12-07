"""Plot exported CST data and write the report's quantitative tables."""

import json
from pathlib import Path
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy.constants import c, physical_constants
from scipy.special import jnp_zeros, jn_zeros

ROOT = Path(__file__).resolve().parents[1]
ETA = physical_constants['characteristic impedance of vacuum'][0]
FIG = ROOT / 'figures'
plt.rcParams.update({'font.family': ['SimSun', 'DejaVu Sans'], 'font.size': 10,
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'figure.dpi': 140, 'savefig.dpi': 180})


def load_curves(key):
    base = ROOT / 'results' / key
    items = json.loads((base / 'manifest.json').read_text(encoding='utf-8'))
    curves = {}
    for item in items:
        a = np.loadtxt(base / item['file'], delimiter=',', skiprows=1, ndmin=2)
        curves[item['path']] = (a[:, 0], a[:, 1]+1j*a[:, 2])
    return curves


def curve(curves, token):
    return next(v for k, v in curves.items() if token in k)


def field_data(path):
    header = '\n'.join(path.read_text(encoding='utf-8', errors='replace').splitlines()[:2])
    columns = re.findall(r'\b[EH][xyz](?:Re|Im)\b', header)
    if len(columns) != 6:
        raise ValueError(f'Unexpected CST field header: {header}')
    a = np.loadtxt(path, skiprows=2)
    components = {name: a[:, 3+i] for i, name in enumerate(columns)}
    prefix = columns[0][0]
    values = np.column_stack([components[f'{prefix}{axis}Re'] +
                              1j*components[f'{prefix}{axis}Im'] for axis in 'xyz'])
    return a[:, :3], values


def cross_section(key, info):
    coords, ef = field_data(ROOT / 'results' / key / 'e_volume.txt')
    hc, hf = field_data(ROOT / 'results' / key / 'h_volume.txt')
    if not np.allclose(coords, hc):
        raise ValueError('E/H sampling grids differ')
    mid = info['model']['parameters']['L']/2
    z = np.unique(coords[:, 2])
    z = z[np.argmin(abs(z-mid))]
    take = np.isclose(coords[:, 2], z)
    xy, ef, hf = coords[take, :2], ef[take], hf[take]
    x, y = np.unique(xy[:, 0]), np.unique(xy[:, 1])
    xx, yy = np.meshgrid(x, y)
    order = np.lexsort((xy[:, 0], xy[:, 1]))
    e = ef[order].reshape(len(y), len(x), 3)
    h = hf[order].reshape(len(y), len(x), 3)
    valid = np.ones(xx.shape, dtype=bool)
    p = info['model']['parameters']
    if key == 'circle':
        valid &= xx**2+yy**2 < p['R']**2
    if key == 'coax':
        valid &= (xx**2+yy**2 > p['ri']**2) & (xx**2+yy**2 < p['ro']**2)
    norms = [np.sqrt(np.sum(abs(v)**2, axis=2)) for v in [e, h]]
    emax, hmax = [np.max(n[valid]) for n in norms]
    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.2), constrained_layout=True)
    phase = np.angle(e[..., :2].reshape(-1)[np.argmax(abs(e[..., :2]))])
    for ax, data, title, cmap in zip(axes.flat,
            [norms[0]/emax, norms[1]/hmax, abs(e[..., 2])/emax, abs(h[..., 2])/hmax],
            [r'$\frac{|E|}{\max|E|}$', r'$\frac{|H|}{\max|H|}$',
             r'$\frac{|E_z|}{\max|E|}$', r'$\frac{|H_z|}{\max|H|}$'],
            ['viridis','viridis','magma','magma']):
        shown = np.where(valid, data, np.nan)
        plot = ax.pcolormesh(xx, yy, shown, shading='auto', cmap=cmap, vmin=0, vmax=1)
        fig.colorbar(plot, ax=ax, fraction=.045, pad=.025)
        ax.set(title=title, xlabel='x (mm)', ylabel='y (mm)', aspect='equal')
    for ax, v in zip(axes[0], [e, h]):
        real = (v*np.exp(-1j*phase)).real
        step = 3
        u, v2 = [np.where(valid, real[..., j], np.nan)[::step, ::step] for j in (0,1)]
        ax.quiver(xx[::step, ::step], yy[::step, ::step], u, v2,
                  color='white', alpha=.85, width=.004, pivot='mid')
    model_name = {'rect': '矩形波导', 'circle': '圆形波导', 'coax': '同轴线'}[key]
    fig.suptitle(f'{model_name}中截面场分布（z = {z:g} mm）')
    fig.savefig(FIG / f'{key}_cross_section.png')
    plt.close(fig)
    ratios = [float(np.sqrt(np.sum(abs(v[..., 2][valid])**2)/
                            np.sum(abs(v[valid])**2))) for v in [e, h]]
    return dict(ez_l2_ratio=ratios[0], hz_l2_ratio=ratios[1]), (xx, yy, e, h, valid)


def plot_sparameters(key, info, curves):
    sc = {k.rsplit('\\',1)[-1]: v for k,v in curves.items() if 'S-Parameters' in k}
    f = next(iter(sc.values()))[0]
    reflected = [y for k,(x,y) in sc.items() if k.startswith('S1')]
    transmitted = [y for k,(x,y) in sc.items() if k.startswith('S2')]
    pr = np.sum([abs(y)**2 for y in reflected], axis=0)
    pt = np.sum([abs(y)**2 for y in transmitted], axis=0)
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.7), constrained_layout=True)
    for name, (x,y) in sc.items():
        ax = axes[0,0] if name.startswith('S1') else axes[0,1]
        ax.plot(x, 20*np.log10(np.maximum(abs(y), 1e-15)), label=name)
    for ax, title in zip(axes[0], ['反射通道', '透射通道']):
        ax.set(xlabel='频率（GHz）', ylabel='幅度（dB）', title=title)
        ax.legend(fontsize=8)
    axes[1,0].plot(f, pr, label=r'$P_R$')
    axes[1,0].plot(f, pt, label=r'$P_T$')
    axes[1,0].plot(f, pr+pt, '--', label=r'$P_R+P_T$')
    axes[1,0].set(xlabel='频率（GHz）', ylabel='占入射功率的比例', title='反射与透射功率')
    axes[1,0].legend()
    p = info['model']['parameters']
    fc = c/(2*p['a']*.001) if key == 'rect' else jnp_zeros(1,1)[0]*c/(2*np.pi*p['R']*.001) if key == 'circle' else 0
    beta = 2*np.pi*f*1e9/c*np.sqrt(1-(fc/(f*1e9))**2)
    main = transmitted[np.argmax([np.mean(abs(t)**2) for t in transmitted])]
    phase = np.unwrap(np.angle(main))
    theory = -beta*p['L']*.001
    theory += 2*np.pi*round((phase[len(f)//2]-theory[len(f)//2])/(2*np.pi))
    if key == 'circle':
        axes[1,1].plot(f, (pr+pt-1)*100)
        axes[1,1].set(xlabel='频率（GHz）', ylabel='功率偏差（%）', title='功率和相对入射功率的偏差')
    else:
        axes[1,1].plot(f, phase*180/np.pi, label='仿真（连续相位）')
        axes[1,1].plot(f, theory*180/np.pi, '--', label='理论')
        axes[1,1].set(xlabel='频率（GHz）', ylabel='透射相位（°）', title='两端口之间的透射相位')
        axes[1,1].legend()
    for ax in axes.flat:
        ax.grid(alpha=.23)
    fig.savefig(FIG / f'{key}_sparameters.png')
    plt.close(fig)
    i = int(np.argmin(abs(f-info['model']['frequency'])))
    return dict(max_power_residual=float(np.max(abs(pr+pt-1))),
                max_reflected_power=float(np.max(pr)),
                max_reflection_db=float(10*np.log10(np.max(pr))),
                min_transmitted_power=float(np.min(pt)),
                center_transmitted_power=float(pt[i]), center_reflected_power=float(pr[i]),
                center_transmission_channels=[float(abs(t[i])**2) for t in transmitted],
                center_reflection_channels=[float(abs(t[i])**2) for t in reflected],
                center_phase_error_deg=float((phase[i]-theory[i])*180/np.pi),
                samples=len(f))


def coax_profile(curves, data):
    fig, axes = plt.subplots(1,3,figsize=(11,3.4), constrained_layout=True)
    for ax, token, target in zip(axes[:2], ['Line Impedance','Wave Impedance'],
                                 [ETA/(2*np.pi)*np.log(2.3), ETA]):
        entries = [(k,v) for k,v in curves.items() if f'\\{token}\\' in k]
        for port, (_, (_, impedance)) in enumerate(entries, start=1):
            ax.plot(port, impedance.real.item(), 'o', color='tab:blue', label='CST' if port == 1 else None)
        ax.axhline(target, color='black', linestyle='--', label='理论')
        ax.set(xticks=[1, 2], xticklabels=['端口 1', '端口 2'], ylabel='阻抗（Ω）',
               title={'Line Impedance': '线路阻抗', 'Wave Impedance': '波阻抗'}[token],
               xlim=(0.5, 2.5), ylim=(round(target, 2)-0.02, round(target, 2)+0.02))
        ax.ticklabel_format(axis='y', style='plain', useOffset=False)
        ax.legend(fontsize=8)
    xx,yy,e,h,valid = data
    r = np.sqrt(xx**2+yy**2)
    bins = np.linspace(1.1,2.2,13)
    norms = [np.sqrt(np.sum(abs(v)**2,axis=2)) for v in [e,h]]
    for n,label in zip(norms,['CST |E|','CST |H|']):
        vals=np.array([np.mean(n[valid & (abs(r-b)<.045)]) for b in bins])
        vals /= np.nanmax(vals)
        axes[2].plot(bins,vals,'o-',markersize=3,label=label)
    axes[2].plot(bins,bins[0]/bins,'--',color='black',label=r'$\frac{1}{r}$')
    axes[2].set(xlabel='半径（mm）',ylabel='归一化幅值',title='空气环内的径向场分布')
    axes[2].legend(fontsize=8)
    for ax in axes:
        ax.grid(alpha=.23)
    fig.savefig(FIG / 'coax_impedance_profile.png')
    plt.close(fig)


def latex_number(x):
    if x == 0 or abs(x) >= 0.01:
        return f'{x:.3g}'
    mantissa, exponent = f'{x:.2e}'.split('e')
    return rf'{mantissa}\times10^{{{int(exponent)}}}'


def circle_channels(curves, frequency):
    rows = [r'\begin{table}[H]', r'  \centering\small',
            r'  \caption{圆形波导在 $10\GHz$ 的四个散射通道（端口 1、模式 1 入射）}\label{tab:circlechannels}',
            r'  \begin{tabular}{llrr}', r'    \toprule',
            r'    传播方向 & 接收模式 & 幅度（dB） & 占入射功率的比例\\', r'    \midrule']
    for port, direction in [(1, '反射'), (2, '透射')]:
        for mode in (1, 2):
            frequencies, values = curve(curves, rf'\S{port}({mode}),1(1)')
            sample, = np.flatnonzero(np.isclose(frequencies, frequency, rtol=0, atol=1e-6))
            power = abs(values[sample])**2
            db = 10*np.log10(power)
            amplitude = latex_number(db) if abs(db) < 0.01 else f'{db:.1f}'
            fraction = f'{power:.6f}' if power > 0.99 else latex_number(power)
            rows.append(rf'    {direction}（端口 {port}） & 模式 {mode} & \({amplitude}\) & \({fraction}\)\\')
    rows.extend([r'    \bottomrule', r'  \end{tabular}', r'\end{table}'])
    return '\n'.join(rows)


def render():
    allinfo, stats = {}, {}
    for key in ['rect','circle','coax']:
        base=ROOT/'results'/key
        info=json.loads((base/'solver_info.json').read_text(encoding='utf-8'))
        allinfo[key]=info
        curves=load_curves(key)
        stats[key]=plot_sparameters(key,info,curves)
        ratios,data=cross_section(key,info)
        stats[key].update(ratios)
        if key=='coax':
            coax_profile(curves,data)
        p=info['ports'][0]
        s=stats[key]
        e_ratio = latex_number(s['ez_l2_ratio'])
        h_ratio = latex_number(s['hz_l2_ratio'])
        residual = latex_number(s['max_power_residual'])
        reflection = latex_number(s['max_reflected_power'])
        if key == 'rect':
            text = (rf"端口基模的截止频率为 \({p['cutoff_ghz']:.4f}\GHz\)。在 \(10\GHz\) 处，"
                    rf"传播常数为 \({p['beta']:.2f}\,\mathrm{{rad\,m^{{-1}}}}\)，波阻抗为 \({p['wave_impedance_ohm']:.2f}\ohm\)。"
                    rf"中截面的 \(q_E={e_ratio}\)，而 \(q_H={h_ratio}\)，磁场中有明显的纵向分量。"
                    "\n" rf"全频带内，反射功率最高仅占入射功率的 \({reflection}\)，透射功率最低为入射功率的 "
                    rf"\({100*s['min_transmitted_power']:.2f}\%\)。功率和相对 1 的最大偏差为 \({residual}\)。")
        elif key == 'circle':
            split_khz = abs(info['ports'][1]['cutoff_ghz'] - p['cutoff_ghz'])*1e6
            text = (circle_channels(curves, info['model']['frequency']) + "\n"
                    rf"两个极化的截止频率都约为 \({p['cutoff_ghz']:.4f}\GHz\)，两者仅相差 \({split_khz:.1f}\,\mathrm{{kHz}}\)。"
                    rf"在端口 1 的模式 1 激励下，中截面上 \(q_E={e_ratio}\)，\(q_H={h_ratio}\)。"
                    "\n" rf"在 \(10\GHz\) 处，大部分功率从端口 2 的模式 1 输出。计入模式 2 后，总透射功率为入射功率的 "
                    rf"\({100*s['center_transmitted_power']:.5f}\%\)。整个频带上，反射功率的最大占比为 \({reflection}\)，"
                    rf"功率守恒的最大残差 \(\max|P_R+P_T-1|\) 为 \({residual}\)。")
        else:
            text = (rf"端口求解器给出的 TEM 截止频率为零。在 \(3\GHz\) 处，中截面的 \(q_E={e_ratio}\)、\(q_H={h_ratio}\)，"
                    rf"电场和磁场都几乎完全落在横截面内。此时线路阻抗为 \({p['line_impedance_ohm']:.3f}\ohm\)，"
                    rf"波阻抗为 \({p['wave_impedance_ohm']:.2f}\ohm\)，分别对应端口电压与电流之比、局部横向电场与磁场之比。"
                    "\n" rf"在整个扫频范围内，反射功率最多占入射功率的 \({reflection}\)，"
                    rf"透射功率的最低值约为入射功率的 \({100*s['min_transmitted_power']:.4f}\%\)。"
                    rf"功率和相对 1 的最大偏差为 \({residual}\)。")
        (base/'quantitative.tex').write_text(text+'\n',encoding='utf-8')
    (ROOT/'results'/'metrics.tex').write_text('% Quantitative results are included per model.\n',encoding='utf-8')
    (ROOT/'results'/'validation.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')

    theory={
      'rect_fc':c/(2*.02286)/1e9,
      'circle_fc':jnp_zeros(1,1)[0]*c/(2*np.pi*.01)/1e9,
      'coax_z':ETA/(2*np.pi)*np.log(2.3)}
    r,q,t=[allinfo[k]['ports'][0] for k in ['rect','circle','coax']]
    records=[('矩形截止频率','GHz',theory['rect_fc'],r['cutoff_ghz']),
             ('矩形传播常数',r'$\mathrm{rad\,m^{-1}}$',2*np.pi*10e9/c*np.sqrt(1-(theory['rect_fc']/10)**2),r['beta']),
             ('矩形波阻抗',r'$\Omega$',ETA/np.sqrt(1-(theory['rect_fc']/10)**2),r['wave_impedance_ohm']),
             ('圆形模式1截止','GHz',theory['circle_fc'],q['cutoff_ghz']),
             ('圆形模式2截止','GHz',theory['circle_fc'],allinfo['circle']['ports'][1]['cutoff_ghz']),
             ('圆形传播常数',r'$\mathrm{rad\,m^{-1}}$',2*np.pi*10e9/c*np.sqrt(1-(theory['circle_fc']/10)**2),q['beta']),
             ('圆形波阻抗',r'$\Omega$',ETA/np.sqrt(1-(theory['circle_fc']/10)**2),q['wave_impedance_ohm']),
             ('同轴线路阻抗',r'$\Omega$',theory['coax_z'],t['line_impedance_ohm']),
             ('同轴波阻抗',r'$\Omega$',ETA,t['wave_impedance_ohm']),
             ('同轴传播常数',r'$\mathrm{rad\,m^{-1}}$',2*np.pi*3e9/c,t['beta'])]
    text=r'\begin{table}[H]\centering\small'+'\n'
    text+=r'\caption{理论与最终 CST 端口参数的比较}\label{tab:summary}'+'\n'
    text+=r'\begin{tabular}{llrrr}\toprule 比较量 & 单位 & 理论值 & CST 值 & 相对偏差 $\delta$（\%）\\\midrule'+'\n'
    for label,unit,expected,actual in records:
        decimals = 4 if unit == 'GHz' else 3 if label == '同轴线路阻抗' else 2
        error = 100*(actual/expected-1)
        deviation = rf'\({error:+.3f}\)' if abs(error) >= 0.001 else r'\(\lvert\delta\rvert<0.001\)'
        text += f'{label} & {unit} & {expected:.{decimals}f} & {actual:.{decimals}f} & {deviation}' + r'\\' + '\n'
    text+=r'\bottomrule\end{tabular}\end{table}'+'\n'
    (ROOT/'results'/'summary_table.tex').write_text(text,encoding='utf-8')

    text=r'\begin{table}[H]\centering\small'+'\n'
    text+=r'\caption{两级网格下的主要端口参数}\label{tab:mesh}'+'\n'
    text+=r'\begin{tabular}{lrrrr}\toprule 结构 & 初始单元数 & 最终单元数 & 初始参数 & 最终参数\\\midrule'+'\n'
    for key,label,metric in [('rect','矩形 $f_c$（GHz）','cutoff_ghz'),
                            ('circle','圆形 $f_c$（GHz）','cutoff_ghz'),
                            ('coax',r'同轴 $Z_0$（$\Omega$）','line_impedance_ohm')]:
        fine=allinfo[key]
        coarse=json.loads((ROOT/'results'/key/'coarse_solver_info.json').read_text(encoding='utf-8'))
        cells = [format(level['mesh_cells'], ',').replace(',', r'\,') for level in (coarse, fine)]
        decimals = 3 if key == 'coax' else 4
        text += (rf"{label} & \({cells[0]}\) & \({cells[1]}\) & {coarse['ports'][0][metric]:.{decimals}f}"
                 rf" & {fine['ports'][0][metric]:.{decimals}f}\\" + '\n')
    text+=r'\bottomrule\end{tabular}\end{table}'+'\n'
    (ROOT/'results'/'convergence_table.tex').write_text(text,encoding='utf-8')
    for key in allinfo:
        messages=json.loads((ROOT/'results'/key/'messages.json').read_text(encoding='utf-8'))
        errors=[m['text'] for m in messages if m['type']=='ERROR']
        if errors:
            raise RuntimeError(f'Final solver messages contain errors: {key}: {errors}')
        if not any('Steady state energy criterion met' in m['text'] for m in messages):
            raise RuntimeError(f'Missing convergence confirmation: {key}')
    print(json.dumps(stats,indent=2))


if __name__=='__main__':
    render()
