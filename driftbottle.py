# -*- coding: utf-8 -*-
"""modules/driftbottle.py - 漂流瓶模块

提供丢漂流瓶、捡漂流瓶命令。
配置文件：drift_bottle.json（通过 mjbconfig.load_module_config 读写）

数据结构（drift_bottle.json）：
    {
        "<bottle_id_11位>": {
            "user": "丢瓶者QQ",
            "name": "丢瓶者昵称/群名片",
            "dbn": "漂流瓶内容"
        },
        ...
    }
"""
import os
import json
import random

from bin import send, logger, mjbconfig


def modcfg():
    return {
        "version": "1.0.3.4",
        "author": "JsoftStudio",
        "description": "漂流瓶模块：丢漂流瓶/捡漂流瓶",
    }


# ---- 数据读写 ----
def load_drift_bottles():
    """加载漂流瓶数据 drift_bottle.json"""
    try:
        data = mjbconfig.load_module_config("drift_bottle.json")
        if isinstance(data, dict):
            return data
    except Exception as e:
        logger.error(f"读取漂流瓶数据失败: {e}")
    return {}


def save_drift_bottles(drift_bottles):
    """保存漂流瓶数据 drift_bottle.json"""
    try:
        mjbconfig.save_module_config("drift_bottle.json", drift_bottles)
        return True
    except Exception as e:
        logger.error(f"保存漂流瓶失败: {e}")
        return False


# ---- 命令函数 ----
def cmd_throw_drift_bottle(group_id, user_id, config_data, *args):
    """丢漂流瓶命令

    Args:
        group_id: 群号
        user_id: 用户ID
        config_data: 配置数据
        *args: 漂流瓶内容参数

    Returns:
        str: 操作结果消息
    """
    # 检查参数
    if not args:
        send.group_at(group_id, user_id, " 请提供漂流瓶内容")
        return "缺少漂流瓶内容"

    # 合并参数为漂流瓶内容，每两个参数之间加上空格
    bottle_content = " ".join(args)

    # 生成11位随机ID
    bottle_id = ''.join([str(random.randint(0, 9)) for _ in range(11)])

    # 获取用户昵称
    username = "未知用户"  # 默认昵称
    try:
        member_info = send.get_group_member_info(group_id, user_id)
        if member_info:
            # 优先使用群名片，如果没有则使用昵称
            username = member_info.get('card', '') or member_info.get('nickname', '未知用户')
    except Exception as e:
        logger.error(f"获取用户昵称失败: {e}")

    # 加载漂流瓶数据
    drift_bottles = load_drift_bottles()

    # 添加新的漂流瓶
    drift_bottles[bottle_id] = {
        "user": str(user_id),
        "name": username,
        "dbn": bottle_content
    }

    # 保存漂流瓶数据
    if save_drift_bottles(drift_bottles):
        # 通知用户成功
        send.group_at(group_id, user_id, " 漂流瓶已成功丢出！")
        logger.info(f"用户{user_id}在群{group_id}丢出漂流瓶，ID: {bottle_id}")
        return f"漂流瓶已成功丢出"
    else:
        send.group(group_id, "漂流瓶保存失败，请稍后再试")
        return "保存漂流瓶失败"


def cmd_get_drift_bottle(group_id, user_id, config_data, *args):
    """获取漂流瓶命令

    Args:
        group_id: 群号
        user_id: 用户ID
        config_data: 配置数据
        *args: 命令参数（无需参数）

    Returns:
        str: 操作结果消息
    """
    # 加载漂流瓶数据
    drift_bottles = load_drift_bottles()

    # 检查是否有漂流瓶
    if not drift_bottles:
        send.group(group_id, "当前没有漂流瓶，请先丢出一些漂流瓶")
        return "没有漂流瓶"

    # 随机选择一个漂流瓶
    bottle_id = random.choice(list(drift_bottles.keys()))
    bottle = drift_bottles[bottle_id]

    # 构建消息内容
    message_content = f"【漂流瓶】\n{bottle['dbn']}\n  ——来自{bottle['name']}({bottle['user']})"

    # 使用合并转发形式发送，伪造发送者为丢漂流瓶的QQ号，伪造名称为"漂流瓶"
    send.send_group_forward_msg(group_id, [message_content], fake_qq=bottle['user'], fake_name="漂流瓶")

    # 从数据库中删除已被捡走的漂流瓶
    del drift_bottles[bottle_id]
    save_drift_bottles(drift_bottles)

    logger.info(f"用户{user_id}在群{group_id}获取了漂流瓶，ID: {bottle_id}，已从数据库中删除")
    return "已获取漂流瓶"


# 兼容 group.json 中的函数名映射（throw_bottle/get_bottle）
cmd_throw_bottle = cmd_throw_drift_bottle
cmd_get_bottle = cmd_get_drift_bottle


def init():
    """模块初始化（暂无后台任务需启动）"""
    pass
