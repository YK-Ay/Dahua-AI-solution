"""现场勘察清单：把方案中的待确认项转成可执行的现场工作表。"""
from __future__ import annotations

from pathlib import Path


BASE_SECTIONS = [
    ("点位与区域", [
        "逐点核对区域、楼栋、楼层、安装位置和点位数量",
        "记录监控目标、视场方向、识别距离、逆光和遮挡情况",
        "确认是否需要枪机、半球、球机、全景、热成像或测温设备",
    ]),
    ("安装条件", [
        "确认墙面、吊顶、立杆、桥架和设备箱的安装条件",
        "记录安装高度、支架形式、防护等级和防雷接地条件",
        "确认室外点位的防水、防尘、防雷和夜间补光条件",
    ]),
    ("供电与网络", [
        "确认前端取电位置、供电距离、空开和接地条件",
        "确认 PoE 供电、交换机端口、功率预算和上联方式",
        "确认光纤/网线路由、链路距离、汇聚点、VLAN 和 IP 规划",
    ]),
    ("机房与存储", [
        "确认机房位置、机柜数量、机架空间、散热和消防条件",
        "核对 NVR/服务器盘位、RAID、热备和硬盘实际可用容量",
        "确认录像保存天数、录像模式、备份策略和运维权限",
    ]),
    ("平台与联动", [
        "确认现有平台品牌、版本、授权数量和接入协议",
        "确认 GB/T 28181、ONVIF、SDK 或第三方平台对接边界",
        "确认门禁、报警、消防、停车、信号机或其他系统联动需求",
    ]),
    ("施工与交付", [
        "确认土建开孔、立杆基础、管线敷设和夜间施工条件",
        "确认设备到货、施工窗口、成品保护和物业协调责任",
        "确认测试、试运行、培训、验收资料和售后响应边界",
    ]),
]


def checklist(spec: dict) -> list[dict]:
    """按项目行业补充现场勘察项，所有内容都是待核实事项。"""
    industry = str((spec.get("project") or {}).get("industry") or "")
    sections = [(name, list(items)) for name, items in BASE_SECTIONS]
    if "交管" in industry or "交通" in industry:
        sections[-2][1].extend([
            "确认卡口/电警抓拍方向、车道数、补光、测速和违法取证要求",
            "确认信号机、诱导屏、交警平台和违法数据接口责任边界",
        ])
    if "电力" in industry:
        sections[1][1].extend([
            "确认变电站分区、危险区域、接地网和防爆/测温要求",
        ])
    return [
        {"section": name, "items": [
            {"item": item, "status": "待现场确认", "owner": "售前/实施", "note": ""}
            for item in items
        ]}
        for name, items in sections
    ]


def render_markdown(spec: dict, path: Path | str) -> Path:
    """生成可以直接打印或发给现场人员填写的 Markdown 清单。"""
    path = Path(path)
    project = (spec.get("project") or {}).get("name") or "未命名项目"
    industry = (spec.get("project") or {}).get("industry") or "未明确"
    lines = [
        f"# {project} · 现场勘察清单",
        "",
        f"- 行业：{industry}",
        f"- 点位数：{sum(int(x.get('lanes') or 0) for x in spec.get('requirements') or [])} 路",
        f"- 录像保存：{(spec.get('storage') or {}).get('retention_days') or '待确认'} 天",
        "- 使用说明：逐项填写现场事实、照片编号或图纸位置；不要用经验值替代现场确认。",
        "",
    ]
    for group in checklist(spec):
        lines += [f"## {group['section']}", "", "| 检查项 | 状态 | 责任人 | 现场记录/照片编号 |",
                  "|---|---|---|---|"]
        lines += [f"| {row['item']} | {row['status']} | {row['owner']} |  |"
                  for row in group["items"]]
        lines.append("")
    lines += [
        "## 现场结论",
        "",
        "- 重大变更：",
        "- 待补图纸/资料：",
        "- 需要厂家确认：",
        "- 需要商务确认：",
        "- 勘察人员/日期：",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
