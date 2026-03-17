# Store Data Cleaning Skill

本项目用于门店数据的清理与标准化处理。

## 目录结构

```
skillstore-data-clean-skill/ 
 ├─ README.md 
 ├─ SKILL.md                    # 这个Skill怎么用（给你自己/未来复用） 
 ├─ requirements.txt 
 ├─ Makefile                    # 一键运行命令（可选但推荐） 
 ├─ .env.example                # 可选（路径配置） 
 │ 
 ├─ config/ 
 │  ├─ schema_master.yaml       # 标准字段定义（最终你要的列） 
 │  ├─ column_alias.yaml        # 各种表头别名映射（曝光量=曝光/展现） 
 │  ├─ store_alias.yaml         # 门店名称映射（同一门店不同写法） 
 │  ├─ product_alias.yaml       # 产品名称映射（可选） 
 │  ├─ rules.yaml               # 清洗规则（去汇总、去空行、异常阈值等） 
 │  └─ templates/ 
 │     ├─ exposure_template.yaml 
 │     └─ sales_template.yaml 
 │ 
 ├─ data/ 
 │  ├─ raw/                     # 原始文件（你拖进来） 
 │  ├─ staging/                 # 中间结果（标准化前） 
 │  ├─ cleaned/                 # 清洗后结果（投喂我用） 
 │  ├─ reports/                 # 清洗日志、质检报告 
 │  └─ archive/                 # 已处理原始文件归档（可选） 
 │ 
 ├─ scripts/ 
 │  ├─ profile_workbook.py      # 扫描表结构（先看有几张sheet/表头） 
 │  ├─ clean_exposure.py        # 曝光数据清洗 
 │  ├─ clean_sales.py           # 销售数据清洗 
 │  ├─ merge_outputs.py         # 合并多文件/多门店 
 │  ├─ validate_outputs.py      # 质检规则校验 
 │  └─ export_handoff.py        # 生成“给ChatGPT分析包” 
 │ 
 ├─ prompts/                    # 你给Trae的固定提示词（生成/修改代码时用） 
 │  ├─ build_cleaner_prompt.md 
 │  ├─ fix_parser_prompt.md 
 │  └─ add_new_column_prompt.md 
 │ 
 └─ examples/ 
    ├─ sample_raw.xlsx 
    └─ sample_cleaned.csv
```

## 快速开始

1.  安装依赖:
    ```bash
    pip install -r requirements.txt
    ```

2.  准备数据:
    将原始 Excel 文件放入 `data/raw/` 目录。

3.  运行清洗脚本:
    (待补充具体命令)
