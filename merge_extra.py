#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Merge extra-i18n.json + extra regex rules into zh-cn-i18n.js (idempotent)."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
JS = os.path.join(HERE, "zh-cn-i18n.js")
EXTRA = os.path.join(HERE, "extra-i18n.json")

extra = json.load(open(EXTRA, encoding="utf-8"))
print("extra entries:", len(extra))

s = open(JS, encoding="utf-8").read()

def replace_block(text, start_marker, end_marker, body):
    """Replace everything between markers (exclusive) with body."""
    pat = re.compile(re.escape(start_marker) + r".*?" + re.escape(end_marker), re.S)
    if pat.search(text):
        return pat.sub(lambda _: start_marker + "\n" + body + "\n  " + end_marker, text, count=1)
    return text + "\n"  # unreachable when anchors exist

def ensure_block(text, anchor, start_marker, end_marker, body):
    if start_marker in text:
        return replace_block(text, start_marker, end_marker, body)
    assert anchor in text, "anchor not found: " + anchor
    return text.replace(anchor, start_marker + "\n" + body + "\n  " + end_marker + "\n\n" + anchor, 1)

dict_lines = ["  // __EXTRA_DICT_START__"]
for k, v in extra.items():
    dict_lines.append("    " + json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False) + ",")
dict_lines.append("  // __EXTRA_DICT_END__")
s = ensure_block(s, "  // 小写索引用于大小写不敏感匹配",
                 "  // __EXTRA_DICT_START__", "  // __EXTRA_DICT_END__",
                 "\n".join(dict_lines[1:-1]))

RULES = r'''  const EXTRA_REGEX_RULES = [
    [/^Actions for (.+)$/, (m, a) => (lookupExact(a) || a) + " 操作"],
    [/^Edit shortcut for (.+)$/, (m, a) => "编辑「" + (lookupExact(a) || a) + "」快捷键"],
    [/^Change (.+) filter operator, currently (.+)$/, (m, a, b) => "更改「" + (lookupExact(a) || a) + "」筛选运算符，当前为「" + (lookupExact(b) || b) + "」"],
    [/^Change (.+) filter value, currently (.+)$/, (m, a, b) => "更改「" + (lookupExact(a) || a) + "」筛选值，当前为「" + (lookupExact(b) || b) + "」"],
    [/^Remove (.+) filter$/, (m, a) => "移除「" + (lookupExact(a) || a) + "」筛选"],
    [/^Disable (.+)$/, (m, a) => "禁用 " + (lookupExact(a) || a)],
    [/^Enable (.+)$/, (m, a) => "启用 " + (lookupExact(a) || a)],
    [/^Reorder (.+)$/, (m, a) => "调整「" + (lookupExact(a) || a) + "」顺序"],
    [/^(.+) actions$/, (m, a) => "「" + (lookupExact(a) || a) + "」操作"],
    [/^Threads from (.+), (Desktop app|Slack)$/, (m, a, b) => "来自 " + (lookupExact(a) || a) + " 的会话（" + (b === "Slack" ? "Slack" : "桌面应用") + "）"],
    [/^(Mentioned you|Failed|Pull request merged|Review finished), (Desktop app|Slack)$/, (m, a, b) => (lookupExact(a) || a) + "（" + (b === "Slack" ? "Slack" : "桌面应用") + "）"],
    [/^Sort by (.+), ascending$/, (m, a) => "按 " + (lookupExact(a) || a) + " 升序排序"],
    [/^Sort by (.+), descending$/, (m, a) => "按 " + (lookupExact(a) || a) + " 降序排序"],
    [/^Jump to message: (.+)$/, "跳转到消息：$1"],
    [/^Model: (.+)$/, "模型：$1"],
    [/^Thread usage, (.+)$/, (m, a) => "会话用量：" + a.replace(/tokens/i, "Token")],
    [/^Machine, (.+), worktree$/, "机器：$1，工作树"],
    [/^Paired device · (.+)$/, "已配对设备 · $1"],
    [/^(\d+) hidden folders?$/, "$1 个隐藏文件夹"],
    [/^([\d.]+) (GB|MB|KB) of ([\d.]+) (GB|MB|KB)( used)?$/, (m, a, u, b, u2, used) => a + " " + u + " / " + b + " " + u2 + (used ? " 已用" : "")],
    [/^(\d+) of (\d+)$/, "第 $1 步，共 $2 步"],
    [/^(\d+) more to unlock$/, "再完成 $1 次即可解锁"],
    [/^(\d+(?:\.\d+)?)% read from cache$/, "缓存命中率 $1%"],
    [/^([+-]?[\d.]+)(h|m|s)? vs last period$/, (m, n, u) => "与上一周期相比 " + n + (u || "")],
    [/^(\d+) touches in 365 days$/, "365 天内 $1 次访问"],
    [/^(.+) \| Capy$/, (m, a) => (lookupExact(a.trim()) || a.trim()) + " | Capy"],
    [/^(.+)'s workspace$/, "$1 的工作区"],
    [/^Agent hours by weekday and hour, (.+), arrow keys move between cells$/, "按星期与小时统计的 Agent 时长（$1，方向键在单元格间移动）"],
    [/^Reviews run on pull requests (.+) authors when the repository and filters allow$/, "当仓库与筛选条件允许时，对 $1 创建的拉取请求运行审查"],
    [/^(\d+) (people|person|active members?|skills?|tools?|messages?|touches|credits?)$/, (m, n, u) => {
      const U = {people:"人",person:"人","active member":"位活跃成员","active members":"位活跃成员",skill:"个技能",skills:"个技能",tool:"个工具",tools:"个工具",message:"条消息",messages:"条消息",touch:"次访问",touches:"次访问",credit:"赠金",credits:"赠金"};
      return n + " " + (U[u] || u);
    }],
    [/^(?:Worked|Working|Thought) for (.+)$/, (m, d) => (lookupExact(m[0].split(" ")[0]) || m[0].split(" ")[0]) + " " + d],
  ];'''
rules_body = "\n".join(RULES.splitlines()[1:-1])
s = ensure_block(s, "  // 安全动态短语规则（仅匹配完整 UI 句子）",
                 "  // __EXTRA_RULES_START__", "  // __EXTRA_RULES_END__",
                 "  const EXTRA_REGEX_RULES = [\n" + rules_body + "\n  ];")

# Use EXTRA_REGEX_RULES before REGEX_RULES
old = "      for (let i = 0; i < REGEX_RULES.length; i++) {\n        const rule = REGEX_RULES[i];"
new = ("      for (let i = 0; i < EXTRA_REGEX_RULES.length; i++) {\n"
       "        const rule = EXTRA_REGEX_RULES[i];\n"
       "        if (rule[0].test(trimmed)) {\n"
       "          const rep = rule[1];\n"
       "          hit = trimmed.replace(rule[0], rep);\n"
       "          break;\n"
       "        }\n"
       "      }\n"
       "      if (hit === undefined) for (let i = 0; i < REGEX_RULES.length; i++) {\n"
       "        const rule = REGEX_RULES[i];")
if old in s:
    s = s.replace(old, new, 1)
elif "EXTRA_REGEX_RULES.length; i++)" not in s:
    raise RuntimeError("REGEX loop anchor not found")

s = s.replace("if (!trimmed || trimmed.length > 100) return raw;", "if (!trimmed || trimmed.length > 500) return raw;")

CSS = r'''  try {
    const st = document.createElement("style");
    st.setAttribute("data-capy-zh", "1");
    st.textContent = '[data-slot="clock-reveal"] [data-c="s"]::before{content:"秒"!important}'
      + '[data-slot="clock-reveal"] [data-c="m"]::before{content:"分"!important}'
      + '[data-slot="clock-reveal"] [data-c="h"]::before{content:"时"!important}'
      + '[data-slot="clock-reveal"] [data-c="d"]::before{content:"天"!important}'
      + '[data-slot="clock-reveal"] [data-c=" "]::before{content:" "!important}';
    (document.head || document.documentElement).appendChild(st);
  } catch (_) {}'''
s = ensure_block(s, "  function start() {\n",
                 "  // __EXTRA_CSS_START__", "  // __EXTRA_CSS_END__", CSS)

s = s.replace('version: "2.2"', 'version: "2.3"').replace("本地化脚本 v2.2", "本地化脚本 v2.3")

open(JS, "w", encoding="utf-8", newline="\n").write(s)
print("written", JS, "bytes:", len(s.encode("utf-8")))
