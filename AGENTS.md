# Repository Guidelines

## Project Structure & Module Organization

This workspace contains a Chinese microwave simulation lab report using CST Studio Suite 2026.

- `report.tex`: LaTeX report entry point; currently a placeholder.
- `author.md`: author details used for the report cover. Preserve these details unless instructed otherwise.
- `requirements/CST2026_微波理论与技术_波导仿真实验指导.pdf`: authoritative experiment instructions.
- `figures/`: reserved for exported model views, port modes, field plots, and S-parameter curves.

There are no application modules, automated tests, or build scripts.

## Build, Test, and Development Commands

After populating `report.tex`, install a TeX distribution supporting XeLaTeX and Chinese typesetting. From the repository root, run:

```powershell
xelatex -interaction=nonstopmode -halt-on-error report.tex
xelatex -interaction=nonstopmode -halt-on-error report.tex
```

The first pass builds `report.pdf`; the second resolves cross-references. These are recommended commands, not an existing configured build pipeline. Keep auxiliary files such as `.aux`, `.log`, and `.out` out of contributions.

CST installation and licensing are separate prerequisites for generating simulation results. Save independent projects as `Rect_TE10_TD.cst`, `Circle_TE11_TD.cst`, and `Coax_TEM_TD.cst`.

## Writing Style & Naming Conventions

Use UTF-8 and Chinese report prose. Indent LaTeX environments with two spaces; use semantic sections, equation environments, captions, and labels rather than manual numbering. Prefer relative figure paths and descriptive filenames such as `rect_e_field_10ghz.png`. Use label prefixes `fig:`, `tab:`, and `eq:`. No formatter or linter is configured.

## Validation Guidelines

Validation is manual; no testing framework or coverage target exists. Compile the report and inspect the PDF for missing figures, unresolved references, font problems, and layout overflow.

Check dimensions, frequency bands, port modes, and solver settings against the experiment PDF. Distinguish theoretical predictions from CST measurements. Never invent simulation outputs or present illustrative plots as solver results. Check power using linear squared S-parameter magnitudes, summing both circular-waveguide output polarizations.

## Commit & Pull Request Guidelines

No Git metadata is present, so existing commit conventions cannot be established. If version control is added, use concise imperative subjects such as `docs: explain coaxial impedance comparison`. Describe changed report sections, validation performed, and remaining simulation work in pull requests. Include rendered pages for layout changes and link relevant issues when available. Avoid duplicating student identifiers in review text.

1. 项目结构
    任务核心要求：requirements\CST2026_微波理论与技术_波导仿真实验指导.pdf
    交付报告原稿：report.tex
    仿真软件结果图存放目录：figures

2. 相关工具
    仿真软件安装路径：D:\Program Files\CST Studio Suite 2026

3. 其他要求
主对话保持简洁，优先呈现实际成果、关键结论及需要用户决策的事项。
冗余解释、重复提醒、非必要免责声明、无关的备选方案等内容，优先直接省略；确实具有保留价值的补充说明，可以按标准文件允许的范围保存为独立 TXT 文件。
可采用分流处理的内容说明：
- 冗余文本： 重复解释、非必要免责声明、泛泛的提醒、无关备选方案等，优先直接省略；确有记录价值时再保存。
- 防御性编程建议： 对当前验收标准不要求、并非必要安全边界的额外校验、异常处理、回退机制、兼容层、重试机制等，原则上不直接实现；有实际参考价值时，仅记录建议及适用条件。
- 过度工程化建议： 非必要的架构重构、抽象层、设计模式、配置系统、工具脚本、未来扩展功能等，不得因为模型认为“更完善”就自行加入当前实现；确有价值时记录为后续可选方案。
- 纯假设性建议： 缺乏具体使用场景、触发条件或实际收益的方案直接省略，不为记录而额外展开推理。
专用存放目录： ./agent-runs/declaration/ 命名格式：declarationYYYYMMDD-NNN。txt，如 declaration20261118-001。txt。
同日流水号递增，不覆盖历史文件；没有值得记录的内容时不创建文件。
重要风险、实际错误、任务失败、权限问题、未验证结果和会影响用户决策的信息，必须保留在主对话中，不得转移或隐藏。
报告中不要写防御性内容；有保留价值的防御性说明写入上述专用目录中的独立 TXT 文档。

完成任务后推送到github远程
