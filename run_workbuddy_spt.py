#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPT 包装器：在不改动上游 workbuddy_daily.py 的前提下，给内置推送链挂一个
WxPusher 简单推送（simple-push，SPT_ 开头）通道。

做法
----
1. 导入 workbuddy_daily 模块（不触发其 main）；
2. 替换模块级 send_notify_all：先按 WXPUSHER_SPT 走 simple-push，
   SPT 未配置或推送失败时，再回落原始推送渠道
   （PushPlus / Bark / 标准 WxPusher / Server酱 / 企业微信 / 钉钉 / 青龙）；
3. 调用 main() 跑完整签到流程。

环境变量
--------
WXPUSHER_SPT  【可选】WxPusher 简单推送 SPT（SPT_ 开头），一条即可；
              不填则行为与直接跑 workbuddy_daily.py 完全一致。
"""
import os
import requests

import workbuddy_daily as wb


def _spt_push(title, content):
    """WxPusher simple-push 推送；未配置 WXPUSHER_SPT 则跳过。"""
    spt = os.environ.get("WXPUSHER_SPT", "").strip()
    if not spt:
        return False
    if len(content) > 30000:
        content = content[:30000] + "\n...(内容过长已截断)"
    try:
        s = requests.Session(); s.trust_env = False
        r = s.post("https://wxpusher.zjiecode.com/api/send/message/simple-push",
                   json={"spt": spt, "content": content, "summary": title[:120],
                         "contentType": 1},
                   timeout=20, verify=False)
        d = r.json()
        if d.get("success") or d.get("code") == 1000:
            print("📢 WxPusher 简单推送成功")
            return True
        print("📢 WxPusher 简单推送失败: %s" % str(d.get("msg", ""))[:80])
    except Exception as e:
        print("📢 WxPusher 简单推送异常: %s" % str(e)[:80])
    return False


_orig_send_notify_all = wb.send_notify_all


def _patched_send_notify_all(title, content):
    spt_ok = _spt_push(title, content)
    return spt_ok or _orig_send_notify_all(title, content)


wb.send_notify_all = _patched_send_notify_all

if __name__ == "__main__":
    wb.main()
