# -*- coding: utf-8 -*-
"""modules/pyrun.py - Python 代码执行模块，从 misc.py 迁入

从原单体 bot_v1_1.0.3.py 迁移：
- cmd_python_corun: 执行Python代码（原 3577-3650）

对应 group.json 的 "python.corun": "python_corun" 映射，由 load_modules 自动注册。
"""
import io
from contextlib import redirect_stdout

from bin import send, logger, mjbutils


def modcfg():
    return {"version": "1.0.3.4", "author": "JsoftStudio", "description": "Python 代码执行"}


def cmd_python_corun(group_id, user_id, config_data, *args):
    """执行Python代码命令，管理员可用，可直接执行传入的Python代码
    参数：需要执行的Python代码
    返回：代码执行结果或错误信息"""
    admin_list = mjbutils.get_admin_list_from_config(config_data)

    # 检查是否是管理员调用
    if str(user_id) not in admin_list:
        send.group(group_id, "权限不足，只有管理员可以使用此命令。")
        logger.info(f"非管理员{user_id}尝试使用python.corun命令")
        return "权限不足"

    # 检查是否有参数
    if not args:
        send.group(group_id, "请传入要执行的Python代码")
        return "请传入要执行的Python代码"

    # python.corun 在 message.py 中作为 special_commands 处理，
    # 命令后的完整文本（含换行和空格）作为单个参数传入，无需拼接或转义处理
    code_to_execute = args[0]

    logger.info(f"管理员{user_id}执行Python代码: {code_to_execute}")

    try:
        # 创建一个安全的执行环境
        local_vars = {}

        # 重定向标准输出以捕获print内容
        f = io.StringIO()
        with redirect_stdout(f):
            # 执行代码
            exec(code_to_execute, {}, local_vars)

        # 获取print输出内容
        output = f.getvalue().strip()
        # 获取返回值
        return_value = str(local_vars.get('_', ''))

        # 组合输出和返回值
        result_parts = []
        if output:
            result_parts.append(f"输出内容：\n{output}")
        if return_value and return_value != 'None':
            result_parts.append(f"返回值：\n{return_value}")

        # 如果没有输出和返回值，显示默认消息
        if not result_parts:
            result = "执行成功，无输出和返回值"
        else:
            result = "\n\n".join(result_parts)

        # 限制返回长度，避免消息过长
        if len(result) > 500:
            result = result[:500] + "...（结果过长，已截断）"

        send.group(group_id, f"执行结果：\n{result}")
        return f"执行成功: {result}"
    except Exception as e:
        error_msg = f"执行出错: {str(e)}"
        logger.error(error_msg)
        send.group(group_id, error_msg)
        return error_msg
