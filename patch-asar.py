#!/usr/bin/env python3
"""Reversible Chinese localization patch for Capy Desktop Electron main process (app.asar).

Only translates whitelisted `label:` / `title:` string literals inside /out/main/main.js.
Updates asar header offsets/sizes accordingly. Original archive is saved as app.asar.bak.

Usage:
    python patch-asar.py [--capy-path PATH]
    python patch-asar.py --revert [--capy-path PATH]
"""
import argparse
import hashlib
import json
import os
import re
import struct
import sys

TARGET = "/out/main/main.js"
MAP_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "main-i18n.json")
# Full-expression rules for labels built by ternary expressions.
EXTRA_RULES = [
    (r'\? "Two permissions needed" : "Permission needed"',
     '? "需要两项权限" : "需要权限"'),
]
# Exact user-facing message literals in the main process (auth/error cards).
STRING_MAP = {
    "Capy can't confirm your sign-in": "Capy 无法确认你的登录状态",
    "Could not reach the sign-in service, check your connection, VPN, or proxy and try again":
        "无法连接登录服务，请检查网络、VPN 或代理后重试",
    "Something went wrong, try again": "出错了，请重试",
    "Your session on this computer ended, sign in again to continue":
        "本机登录会话已结束，请重新登录以继续",
    "Sign in before verifying": "请先登录再验证",
    "You're already signed in": "你已登录",
    "Sign in with SSO to reconnect": "使用 SSO 登录以重新连接",
    "Sign-in is not configured": "尚未配置登录",
    "No identity provider configured": "未配置身份提供商",
    "Capy's window stopped working": "Capy 窗口停止响应",
}


def read_asar(path):
    with open(path, "rb") as f:
        prefix = f.read(16)
        if len(prefix) < 16 or struct.unpack_from("<I", prefix, 0)[0] != 4:
            raise ValueError("Not a valid ASAR archive: " + path)
        json_len = struct.unpack_from("<I", prefix, 12)[0]
        header_bytes = f.read(json_len)
        header = json.loads(header_bytes.decode("utf-8"))
        padding = (4 - ((16 + json_len) % 4)) % 4
        f.read(padding)
        data_start = 16 + json_len + padding
        data = f.read()
    return header, data_start, data


def write_asar(path, header, data):
    json_bytes = json.dumps(header, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    padding = (4 - ((16 + len(json_bytes)) % 4)) % 4
    out_header = struct.pack(
        "<IIII", 4, len(json_bytes) + 10, len(json_bytes) + 6, len(json_bytes)
    ) + json_bytes + b"\x00" * padding
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(out_header)
        f.write(data)
    os.replace(tmp, path)


def walk_files(header):
    def rec(node, prefix=""):
        for name, entry in node.get("files", {}).items():
            p = prefix + "/" + name
            if "files" in entry:
                yield from rec(entry, p)
            elif entry.get("offset") is not None:
                yield p, entry
    yield from rec(header)


def build_patterns():
    with open(MAP_FILE, encoding="utf-8") as f:
        mapping = json.load(f)
    out = []
    for en, zh in mapping.items():
        variants = {en}
        if "…" in en:
            variants.add(en.replace("…", "\\u2026"))
        for v in variants:
            # Only replace label/title property values so code identifiers and
            # secret-detection rule labels are never modified accidentally.
            pat = re.compile(r'(\b(?:label|title)\s*:\s*)"' + re.escape(v) + r'"')
            out.append((pat, '"' + zh + '"', en))
    return out


def patch(capy_path):
    asar = os.path.join(capy_path, "resources", "app.asar")
    bak = asar + ".bak"
    if not os.path.isfile(asar):
        raise FileNotFoundError("未找到 app.asar：" + asar)
    if not os.path.isfile(bak):
        import shutil
        shutil.copy2(asar, bak)
        print("已备份原始 app.asar：" + bak)
    else:
        print("已存在原始备份，跳过备份：" + bak)

    header, data_start, data = read_asar(asar)
    files = dict(walk_files(header))
    if TARGET not in files:
        raise RuntimeError("asar 中未找到 " + TARGET)
    entry = files[TARGET]
    off = int(entry["offset"])
    size = int(entry["size"])
    text = data[off:off + size].decode("utf-8")
    orig_len = size

    changed = {}
    for pat, rep, en in build_patterns():
        text, n = pat.subn(lambda m: m.group(1) + rep, text)
        if n:
            changed[en] = changed.get(en, 0) + n
    for pat, rep in EXTRA_RULES:
        text, n = re.subn(pat, rep, text)
        if n:
            changed["(权限提示规则)"] = changed.get("(权限提示规则)", 0) + n
    for en, zh in STRING_MAP.items():
        text, n = re.subn(r'"' + re.escape(en) + r'"', '"' + zh + '"', text)
        if n:
            changed[en] = changed.get(en, 0) + n

    new_bytes = text.encode("utf-8")
    delta = len(new_bytes) - orig_len
    if delta == 0 and not changed:
        print("主进程文案已是中文或无可替换条目；未修改 app.asar。")
        return

    print("已汉化主进程文案 %d 条，共 %d 处：" % (len(changed), sum(changed.values())))
    for en, n in sorted(changed.items()):
        print("  %-40s x%d" % (en, n))

    data = data[:off] + new_bytes + data[off + size:]
    entry["size"] = len(new_bytes)
    # Keep embedded ASAR integrity hashes valid if Electron checks them.
    integ = entry.get("integrity")
    if isinstance(integ, dict) and integ.get("algorithm"):
        alg = integ["algorithm"].lower().replace("-", "")
        hasher = getattr(hashlib, alg, hashlib.sha256)
        bs = int(integ.get("blockSize") or len(new_bytes) or 1)
        blocks = [hasher(new_bytes[i:i + bs]).hexdigest()
                  for i in range(0, len(new_bytes), bs)]
        integ["hash"] = blocks[0] if blocks else ""
        if isinstance(integ.get("blocks"), list):
            integ["blocks"] = blocks
    if delta:
        for p, e in files.items():
            if p != TARGET and int(e["offset"]) > off:
                e["offset"] = str(int(e["offset"]) + delta)

    write_asar(asar, header, data)
    print("已写入汉化补丁：" + asar)


def revert(capy_path):
    asar = os.path.join(capy_path, "resources", "app.asar")
    bak = asar + ".bak"
    if not os.path.isfile(bak):
        print("未找到备份 app.asar.bak，跳过还原。")
        return
    import shutil
    shutil.copy2(bak, asar)
    print("已从备份还原 app.asar：" + asar)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--capy-path", default=os.environ.get("LOCALAPPDATA", "") + r"\Programs\Capy")
    ap.add_argument("--revert", action="store_true")
    args = ap.parse_args()
    try:
        if args.revert:
            revert(args.capy_path)
        else:
            patch(args.capy_path)
    except Exception as e:
        print("错误：" + str(e), file=sys.stderr)
        print("请确认 Capy Desktop 已彻底退出（含系统托盘图标）后重试。", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
