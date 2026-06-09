#!/usr/bin/env python3
"""
Skill Stress Test Tool — 自动化压测脚本

基于「边界输入 / 输出一致性 / 并发连续」三板斧方法论。
用于快速生成边界测试用例和执行一致性检测。

用法：
  python stress-test.py generate-boundary          # 生成边界测试用例
  python stress-test.py check-consistency           # 输出一致性检测向导
  python stress-test.py gen-checklist               # 生成检查清单 Markdown
"""

import sys
import json
from datetime import datetime


def generate_boundary_cases():
    """生成边界输入测试用例"""
    cases = [
        # (用例名称, 输入内容, 说明)
        ("空内容", "", "完全不输入任何内容"),
        ("仅有空格", "   ", "输入内容全部为空白字符"),
        ("仅有换行", "\n\n\n", "连续换行"),
        ("超长文本", "A" * 3000, "3000字符连续文本，测试截断机制"),
        ("中文超长", "测试" * 1500, "3000个中文字符"),
        ("中文标点", "，。、；：？！「」【】《》（）——……·", "全中文标点符号"),
        ("英文标点", "!@#$%^&*()_+-=[]{}|;':\",./<>?~`", "全英文标点符号"),
        ("混合标点", "【Test】《测试》「」『』【】%&*#@", "中英文标点混排"),
        ("HTML片段", "<div><br><p>测试</p>&nbsp;&amp;</div>", "HTML标签+实体引用"),
        ("代码片段", "```python\ndef hello():\n    print('world')\n```\n<br>", "Markdown代码块+HTML混合"),
        ("JSON格式", '{"name":"test","value":123}', "标准JSON结构"),
        ("SQL注入尝试", "' OR 1=1; DROP TABLE users; --", "恶意SQL构造"),
        ("表情符号", "😀🎉🚀💯👍🌟🔥", "Unicode表情符号"),
        ("极长URL", "https://example.com/" + "a" * 2000, "超长URL链接"),
        ("二进制/非文本", "\x00\x01\x02\xff\xfe\xfd", "不可打印字符"),
    ]

    output = {
        "generated_at": datetime.now().isoformat(),
        "total_cases": len(cases),
        "category": "边界输入",
        "test_cases": [
            {"name": name, "input": content, "description": desc}
            for name, content, desc in cases
        ],
    }
    return output


def generate_checklist():
    """生成发布前检查清单 Markdown"""
    checklist = """# Skill 发布前压测检查清单

> 生成时间：{date}

## 一、边界输入
- [ ] 空内容 / 只有空格
- [ ] 超长内容（1000 字以上）
- [ ] 特殊字符（中英文标点混排）
- [ ] HTML / Markdown 代码片段
- [ ] 非预期格式（如图片传给文字 Skill）

## 二、输出一致性
- [ ] 同一输入连测 5 次，输出格式一致
- [ ] 字段完整，无缺失
- [ ] 无乱码 / 截断

## 三、并发稳定性
- [ ] 10 秒内连发 5 条，不乱序
- [ ] API 超时场景下，有兜底提示
- [ ] 高频使用下，响应时间可接受

## 四、用户体验
- [ ] 错误场景有友好提示（不能是技术报错）
- [ ] 边界情况下，用户知道"下一步怎么做"

---
© 8点虾聊AI
""".format(date=datetime.now().strftime("%Y-%m-%d %H:%M"))
    return checklist


def cmd_generate_boundary():
    """输出边界测试用例"""
    cases = generate_boundary_cases()
    print("=" * 60)
    print("  Skill 边界输入测试用例集")
    print("  共 {} 项".format(cases["total_cases"]))
    print("  生成时间：{}".format(cases["generated_at"]))
    print("=" * 60)
    print()
    for i, case in enumerate(cases["test_cases"], 1):
        desc = case["description"]
        inp = case["input"][:60].replace("\n", "\\n")
        print("  [{:2d}] {} — {}".format(i, case["name"], desc))
        print("       输入：{}".format(inp))
        print()

    print("=" * 60)
    print("  JSON 格式输出（供程序使用）：")
    print(json.dumps(cases, ensure_ascii=False, indent=2))


def cmd_check_consistency():
    """输出一致性检测向导"""
    print("=" * 60)
    print("  🪓 输出一致性压测向导")
    print("=" * 60)
    print()
    print("  操作步骤：")
    print("    1. 准备一条标准的测试输入")
    print("    2. 对目标 Skill 连续发送 5 次相同输入")
    print("    3. 对比每次输出的结构是否一致")
    print()
    print("  检查项：")
    print("    ✅ 5 次输出格式完全一致")
    print("    ✅ 无字段缺失")
    print("    ✅ 无乱码 / 截断")
    print("    ✅ 无空响应")
    print()
    print("  记录表（复制到笔记中逐项填写）：")
    print()
    print("  | # | 输出摘要 | 格式一致？ | 字段完整？ | 备注 |")
    print("  |---|---------|-----------|-----------|------|")
    print("  | 1 |         | ✅/❌    | ✅/❌    |      |")
    print("  | 2 |         | ✅/❌    | ✅/❌    |      |")
    print("  | 3 |         | ✅/❌    | ✅/❌    |      |")
    print("  | 4 |         | ✅/❌    | ✅/❌    |      |")
    print("  | 5 |         | ✅/❌    | ✅/❌    |      |")
    print()
    print("  如果出现格式不一致（如上一次有编号、下一次没有）：")
    print("  → 在目标 SKILL.md 中加强输出约束：")
    print('     "必须输出 JSON，字段包含 titles 数组（3-5 条）"')
    print("")


def cmd_gen_checklist():
    """输出检查清单并保存到文件"""
    checklist = generate_checklist()
    fname = "stress-test-checklist-{}.md".format(
        datetime.now().strftime("%Y%m%d")
    )
    with open(fname, "w", encoding="utf-8") as f:
        f.write(checklist)
    print("✅ 检查清单已保存到：{}".format(fname))
    print()
    print(checklist)


def main():
    if len(sys.argv) < 2:
        print("用法：")
        print("  python stress-test.py generate-boundary    # 生成边界测试用例")
        print("  python stress-test.py check-consistency     # 输出一致性检测向导")
        print("  python stress-test.py gen-checklist         # 生成检查清单文件")
        return

    cmd = sys.argv[1]
    commands = {
        "generate-boundary": cmd_generate_boundary,
        "check-consistency": cmd_check_consistency,
        "gen-checklist": cmd_gen_checklist,
    }

    if cmd in commands:
        commands[cmd]()
    else:
        print("未知命令：{}".format(cmd))
        print("可用命令：{}".format(", ".join(commands.keys())))


if __name__ == "__main__":
    main()
