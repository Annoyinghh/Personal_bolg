import re
import json
import os

md_path = r"E:\薛梓炫知识库\午餐决策器\docs\04-Issue清单.md"
base_token = "Laefb20BWaSjOcsTOLCcHbCWnZf"
table_id = "tblPh3aZnJQ75I2t"

if not os.path.exists(md_path):
    print(f"Error: markdown file not found at {md_path}")
    exit(1)

with open(md_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

current_milestone = None
rows = []

fields = ["任务标题", "任务ID", "状态", "负责人", "里程碑", "对应功能", "验收标准"]

for line in lines:
    line = line.strip()
    if not line:
        continue
    
    # Identify milestone
    if line.startswith("## Milestone M1"):
        current_milestone = "M1 (后端核心+MVP)"
        continue
    elif line.startswith("## Milestone M2"):
        current_milestone = "M2 (小程序完整+变现)"
        continue
    elif line.startswith("## Milestone M3"):
        current_milestone = "M3 (App+推送+上线)"
        continue
    elif line.startswith("## 跨里程碑共用"):
        current_milestone = "M1 (后端核心+MVP)"
        continue
    
    # Parse table rows
    # Example: | 1 | [infra] Spring Boot 脚手架 + CI + 统一响应/异常 | A | — | hello 接口 + GitHub Actions 绿 |
    if line.startswith("|") and not line.startswith("|-") and "标题" not in line:
        parts = [p.strip() for p in line.split("|")][1:-1]
        if len(parts) >= 5:
            try:
                task_id = int(parts[0])
            except ValueError:
                continue # header separator or invalid row
            
            title = parts[1]
            assignee_raw = parts[2]
            feature = parts[3]
            acceptance = parts[4]
            
            # Map assignee
            if assignee_raw == "A":
                assignee = "开发者 A"
            elif assignee_raw == "B":
                assignee = "开发者 B"
            else:
                # Bitable select field is single-select. A+B is mapped to "开发者 A" for simplicity, or we could add "开发者 A" as primary.
                assignee = "开发者 A"
            
            # Clean up markdown links like [[../PRD]] in text fields
            title = re.sub(r'\[\[(.*?)\]\]', r'\1', title)
            feature = re.sub(r'\[\[(.*?)\]\]', r'\1', feature)
            acceptance = re.sub(r'\[\[(.*?)\]\]', r'\1', acceptance)
            
            status = "待做"
            
            rows.append([title, task_id, status, assignee, current_milestone, feature, acceptance])

# Create the payload JSON
payload = {
    "fields": fields,
    "rows": rows
}

# Write payload to file
payload_path = r"E:\PycharmProjects\records.json"
with open(payload_path, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

print(f"Successfully parsed {len(rows)} tasks. Saved payload to {payload_path}")
