# 微波理论与技术仿真实验

依据 `requirements/CST2026_微波理论与技术_波导仿真实验指导.pdf`，完成矩形波导、圆形波导和同轴传输线三个基础模型。

## 交付文件

- `report.pdf`：实验报告阅读版。
- `report.tex`：中文 LaTeX 报告原稿，定量结果通过 `results/` 下的 `.tex` 文件引入。
- `simulations/Rect_TE10_TD.cst`、`Circle_TE11_TD.cst`、`Coax_TEM_TD.cst`：CST 2026 工程；保留各工程的同名数据文件夹。
- `figures/`：CST 原生模型、模式与三维场图，以及根据实际求解数据绘制的截面图和曲线。
- `results/{rect,circle,coax}/`：端口参数、复数 S 参数 CSV、复数场 TXT、求解消息及初始网格对比记录。
- `results/validation.json`：各频带功率守恒与纵向场分量统计。

## 重现仿真与后处理

需要已安装并授权的 CST Studio Suite 2026。以下命令从仓库根目录执行，使用 CST 自带 Python：

```powershell
& 'D:\Program Files\CST Studio Suite 2026\Python\python.exe' scripts/cst_simulate.py all
& 'D:\Program Files\CST Studio Suite 2026\Python\python.exe' scripts/cst_export.py rect circle coax
& 'D:\Program Files\CST Studio Suite 2026\Python\python.exe' scripts/render_results.py
```

首条命令适用于新建工程，会重新求解；已有交付工程的查看与报告编译不需要重新运行。`--refine` 用于对已有工程更新网格并复算。脚本中的安装路径可在搬迁环境后修改。

运行记录与结果适用范围见[独立说明](agent-runs/declaration/declaration20261118-001。txt)。

## 编译报告

安装支持中文的 XeLaTeX 后运行两遍：

```powershell
xelatex -interaction=nonstopmode -halt-on-error report.tex
xelatex -interaction=nonstopmode -halt-on-error report.tex
```

当前 VS Code 工作区已在 `.vscode/settings.json` 中配置 Tectonic（XeTeX 引擎）为默认编译工具，根文件为 `report.tex`。当前机器已将 Tectonic 0.17.0 放在用户 PATH 中的 `%USERPROFILE%\.local\bin\tectonic.exe`，也可在项目根目录运行：

```powershell
$env:FONTCONFIG_FILE = "$PWD/.vscode/fonts.conf"
tectonic --synctex --keep-logs report.tex
```

Tectonic 会自动执行所需轮次以解析交叉引用，无需手动运行两遍。报告使用 Windows 宋体、黑体和楷体。

在 VS Code 中先点击 `report.tex` 标签页，再按 `Ctrl+Alt+B` 编译；按 `Ctrl+Alt+V` 打开 PDF 预览。手动选择编译配方时使用 `Tectonic (XeTeX)`。LaTeX Workshop 不接受从输出日志等非 LaTeX 标签页发起的普通编译命令；若提示找不到根文件，切回 `report.tex` 后重新编译。
