# -*- coding: utf-8 -*-
"""
最高院「标准化工作」专栏 —— 一键总流程（统一启动入口）
========================================================
用途：双击运行后，按正确顺序自动完成「抓取 → 清洗 → 脱敏 → 元信息添加」
      四个步骤，复用现有脚本逻辑，保持各脚本原有功能不变。

执行顺序与说明：
  1. 抓取        : 最高院标准化工作抓取.py  → 写入主目录（增量）
  2. 清洗        : 批量清洗md.py             → 原地清洗主目录
  3. 脱敏        : 脱敏跑批.py               → 输出到「脱敏后」子目录
  4. 元信息添加  : 添加YAML元信息头.py --dir 脱敏后 → 给脱敏后文件加 YAML 头

设计原则：
  - 完全复用现有脚本（subprocess 调用），不修改各脚本的独立双击按钮功能；
  - 每步失败记录但不阻断后续步骤，最终统一汇总；
  - 子进程输出实时透传，便于观察进度。

用法：
  python 一键总流程.py                      # 完整四步流程
  python 一键总流程.py --skip-fetch         # 跳过抓取
  python 一键总流程.py --skip-clean         # 跳过清洗
  python 一键总流程.py --skip-mask          # 跳过脱敏
  python 一键总流程.py --skip-meta          # 跳过元信息
  python 一键总流程.py --dry-run            # 预览各步命令（不实际执行）

依赖：仅 Python 标准库。
"""

import os
import sys
import subprocess
import argparse
import datetime

# ==================== 配置 ====================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORK_DIR = r"D:\WorkBuddy-夜校测试\11、知识库\最高院\最高院标准化工作"
MASK_OUT = "脱敏后"  # 脱敏输出子目录名

PYTHON = sys.executable  # 使用当前 Python 解释器

# 四个步骤的定义（顺序执行）
STEPS = [
    {
        "名称": "抓取",
        "脚本": "最高院标准化工作抓取.py",
        "参数": [],
        "说明": "抓取最新新闻并增量写入主目录",
    },
    {
        "名称": "清洗",
        "脚本": "批量清洗md.py",
        "参数": ["--dir", WORK_DIR],
        "说明": "清理主目录文稿中的冗余信息",
    },
    {
        "名称": "脱敏",
        "脚本": "脱敏跑批.py",
        "参数": ["--dir", WORK_DIR],
        "说明": f"对主目录文稿脱敏，输出到「{MASK_OUT}」子目录",
    },
    {
        "名称": "元信息",
        "脚本": "添加YAML元信息头.py",
        "参数": ["--dir", os.path.join(WORK_DIR, MASK_OUT)],
        "说明": "为脱敏后的文稿统一添加 YAML 元信息头",
    },
]


def run_step(step, dry_run):
    """执行单个步骤，返回是否成功。"""
    name = step["名称"]
    script = os.path.join(SCRIPT_DIR, step["脚本"])
    params = step["参数"]
    print("\n" + "=" * 62)
    print(f"【步骤 {step['序号']}/{len(STEPS)}】{name} —— {step['说明']}")
    print(f"  命令: {PYTHON} {script} {' '.join(params)}")
    print("=" * 62)

    if dry_run:
        print("  (预览模式，跳过实际执行)")
        return True

    if not os.path.exists(script):
        print(f"  [失败] 脚本不存在: {script}")
        return False

    cmd = [PYTHON, script] + params
    try:
        # stdin 喂一个回车，避免抓取脚本末尾的 input() 阻塞
        result = subprocess.run(
            cmd,
            cwd=SCRIPT_DIR,
            input="\n",
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=600,
        )
        ok = (result.returncode == 0)
        if ok:
            print(f"\n  [完成] {name} 步骤执行成功")
        else:
            print(f"\n  [失败] {name} 步骤退出码 {result.returncode}")
        return ok
    except subprocess.TimeoutExpired:
        print(f"\n  [失败] {name} 步骤执行超时（600 秒）")
        return False
    except Exception as e:
        print(f"\n  [失败] {name} 步骤执行异常: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="最高院标准化工作 一键总流程")
    parser.add_argument("--skip-fetch", action="store_true", help="跳过抓取")
    parser.add_argument("--skip-clean", action="store_true", help="跳过清洗")
    parser.add_argument("--skip-mask", action="store_true", help="跳过脱敏")
    parser.add_argument("--skip-meta", action="store_true", help="跳过元信息")
    parser.add_argument("--dry-run", action="store_true", help="预览各步命令，不实际执行")
    args = parser.parse_args()

    # 根据跳过参数筛选步骤
    skip_map = {
        "抓取": args.skip_fetch,
        "清洗": args.skip_clean,
        "脱敏": args.skip_mask,
        "元信息": args.skip_meta,
    }
    steps_to_run = [s for s in STEPS if not skip_map.get(s["名称"], False)]
    for i, s in enumerate(steps_to_run, 1):
        s["序号"] = i

    print("=" * 62)
    print("最高院「标准化工作」专栏 —— 一键总流程")
    print(f"时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"工作目录: {WORK_DIR}")
    print(f"执行顺序: " + " → ".join(s["名称"] for s in steps_to_run))
    print(f"模式: {'预览(dry-run)' if args.dry_run else '正式执行'}")
    print("=" * 62)

    results = {}
    for step in steps_to_run:
        results[step["名称"]] = run_step(step, args.dry_run)

    # 汇总
    print("\n" + "=" * 62)
    print("总流程执行结果")
    print("=" * 62)
    all_ok = True
    for name, ok in results.items():
        status = "成功" if ok else "失败"
        if not ok:
            all_ok = False
        print(f"  {name}: {status}")
    print("-" * 62)
    print(f"  最终状态: {'全部成功' if all_ok else '存在失败步骤，请检查上方日志'}")
    if not args.dry_run:
        print(f"  脱敏结果目录: {os.path.join(WORK_DIR, MASK_OUT)}")
    print("=" * 62)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[错误] {e}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            input("\n按回车键关闭窗口...")
        except Exception:
            pass
