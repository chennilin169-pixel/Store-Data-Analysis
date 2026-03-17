# Skill: 会员发卷处理

## 功能说明
处理raw目录下包含"云大"关键字的会员发卷表格，清理数据后保存到cleaned目录。

## 处理逻辑
1. 查找 `data/raw/` 目录下所有包含"云大"关键字的 `.xlsx` 文件
2. 读取Excel文件（不设置表头）
3. 去掉表头行（第1行）
4. 去掉空行
5. 删除第0列（姓名列）
6. 删除第2列（数量列）
7. 只保留第1列（会员号/手机号）
8. 重命名列为"会员号/手机号"
9. 保存到 `data/cleaned/` 目录，文件名前缀加 `cleaned_`

## 输入文件
- 位置: `data/raw/`
- 文件名包含: "云大"
- 文件格式: `.xlsx`

## 输出文件
- 位置: `data/cleaned/`
- 文件名前缀: `cleaned_`
- 格式: `.xlsx`

## 输出字段
| 字段名 | 说明 |
|:---|:---|
| 会员号/手机号 | 会员号或手机号码 |

## 使用方法

### 命令行
```bash
python scripts/process_member_coupon.py
```

### Makefile
```bash
make member-coupon
```

## 依赖
- pandas
- openpyxl (用于Excel读写)
