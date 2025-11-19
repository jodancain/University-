#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一个用来测试 Git / Working Copy 的小脚本

你可以：
- 第一次提交：保持原样
- 第二次提交：改动版本号 / 文本，看看 diff 和 commit 记录
"""

import datetime
import platform


APP_NAME = "WorkingCopy Demo"
APP_VERSION = "1.0.0"


def get_env_info():
    """获取当前环境信息"""
    return {
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def main():
    print("=" * 40)
    print(f"{APP_NAME} v{APP_VERSION}")
    print("=" * 40)

    info = get_env_info()
    print("当前时间:", info["time"])
    print("Python 版本:", info["python_version"])
    print("运行平台:", info["platform"])
    print()
    print("如果你看到这段输出，说明代码文件没问题，")
    print("现在可以在 Working Copy 里随便改几行，然后提交看看效果。")


if __name__ == "__main__":
    main()