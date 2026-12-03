# 一次行动的全部识图和操作
from keyboard import press_and_release, press, release
from time import sleep, time
from ctypes.wintypes import HWND
from typing import Callable

from mouse import hbr_left_click
from screenshot_match import get_od_level_select, get_od_level_battle
from global_data import (click_point, get_location, skill_position, default_thread_flag, data, test_log_write,
                         global_action_flag_list_default, global_battle_end_flag_list_default)
from screenshot_match import is_skill_can_use, rcg_damage_limit
from number_recognize import get_od_percentage, get_sp_through_initial_position

# sleep时间太短容易让hbr窗口还没反应过来,纯键盘也容易报错,这是比较稳定的
recognize_button_circle = data["search_frequency"] # 识别技能使用按钮可用性的频率
default_sleep = 0.2


def return_now_order(initial_order, order_of_stations: list) -> int:
    """返回进场编号为initial_order的角色现在的位置编号,从左到右分别为1,2,3,4,5,6,或返回敌人的位置编号
    order_of_stations[a],order_of_stations[b] = order_of_stations[b],order_of_stations[a]
    """
    if initial_order < 7:  # 返回己方
        for now_order_of_stations in range(6):
            if order_of_stations[now_order_of_stations] == initial_order:
                return now_order_of_stations + 1  # 己方实际位置是数组序号+1
    else:  # 返回敌人编号
        return initial_order


def swap_role_by_initial_order(handle: HWND, x_order: int, y_initial_order: int, order_of_stations):
    """进场时，所有角色从左到右编号为1,2,3,4,5,6,将目前x_order位的角色与进场编号y_initial_order的角色交换。"""
    y_now_order = return_now_order(y_initial_order, order_of_stations)  # 编号为y_initial_order的角色目前的站位
    if x_order != y_now_order:
        hbr_left_click(handle, click_point["empty_position"])
        sleep(0.1)
        hbr_left_click(handle, get_location(y_now_order))
        sleep(default_sleep + 0.1)
        hbr_left_click(handle, get_location(x_order))
        order_of_stations[x_order - 1], order_of_stations[y_now_order - 1] = order_of_stations[y_now_order - 1], \
            order_of_stations[x_order - 1]  # 数组要-1
        sleep(default_sleep + 0.1)


def choose_skill_and_select_target(
        handle: HWND,
        order_of_stations,
        role_order: int,
        skill_order0: float,
        skill_target: int,
        damage_limit_flag: bool = False) -> bool:
    """
    使用从左到右数第role_order位角色的第skill_order个技能,释放给skill_target目标
    :param handle: 窗口句柄
    :param order_of_stations: 角色站位
    :param role_order: 角色序号
    :param skill_order0: 技能序号
    :param skill_target: 技能目标
    :param damage_limit_flag: 是否调整伤害限制宝玉
    :return: 是否使用成功
    """

    hbr_left_click(handle, click_point["empty_position"])  # 清除状态
    sleep(0.1)
    hbr_left_click(handle, get_location(role_order))  # 点击角色
    sleep(recognize_button_circle + 0.2)  # 多等一会儿,不要技能框没加载出来就识别了

    if damage_limit_flag:  # 调整限伤设置
        if rcg_damage_limit():  # 识别到确实带了限伤宝玉,不带就不选
            press_and_release("s")
            sleep(0.2)
            press_and_release("Enter")
            sleep(0.2)
            press_and_release("w")
            sleep(0.2)

    if (skill_order0 - int(skill_order0)) == 0.5:  # 如果需要切换技能的话
        switch_skill_flag: bool = True
    else:
        switch_skill_flag: bool = False
    skill_order = int(skill_order0)

    if switch_skill_flag:
        # 切技能
        if rcg_damage_limit():
            for i in range(skill_order + 1):  # 识别到伤害值限制后,要多按一下s
                press_and_release("s")
                sleep(0.2)
        else:
            for i in range(skill_order):
                press_and_release("s")
                sleep(0.2)
        sleep(0.2)
        press_and_release("Tab")  # 先切换技能,再检查可用性
        sleep(0.6)

        if skill_order < 4:
            if is_skill_can_use(skill_order):
                press_and_release("Enter")
                sleep(0.2)
            else:
                press_and_release("Esc")
                return False
        else:
            if is_skill_can_use(3):
                press_and_release("Enter")
                sleep(0.2)
            else:
                press_and_release("Esc")
                return False
    else:
        if skill_order < 4:
            if is_skill_can_use(skill_order):
                hbr_left_click(handle, skill_position(skill_order))
            else:
                press_and_release("Esc")
                return False
        else:  # 如果选择大于3的技能,鼠标逐个拖动,键盘输入用win32api都无效
            if rcg_damage_limit():
                for i in range(skill_order + 1):  # 识别到伤害值限制后,要多按一下s
                    press_and_release("s")
                    sleep(0.2)
            else:
                for i in range(skill_order):  # api接口被屏蔽,这是调用系统底层驱动的库
                    press_and_release("s")
                    sleep(0.2)
            sleep(0.2)
            if is_skill_can_use(3):
                hbr_left_click(handle, skill_position(3))
            else:
                press_and_release("Esc")
                return False
        sleep(0.2)
        if skill_target != 0:  # 选择施放目标
            hbr_left_click(handle, get_location(return_now_order(skill_target, order_of_stations)))
            sleep(0.2)
    return True


def change_role(handle, x_order):
    """切换从左到右第x_order个的角色人格(如可怜/可可怜)"""
    hbr_left_click(handle, click_point["empty_position"])  # 清除状态
    sleep(0.2)
    hbr_left_click(handle, get_location(x_order))
    sleep(recognize_button_circle)  # 多等一会儿,不要技能框没加载出来就识别了
    hbr_left_click(handle, click_point["change_role"])
    sleep(1.5)
    return 0


def action_in_battle_one_turn(
        handle: HWND,
        action: list,
        order_of_stations: list,
        if_action: bool = True) -> bool:
    """
    action数组转换为行动的接口,先换位再选技能,不然有些人切到后排后技能会释放失败
    :param handle: 句柄
    :param action: 一个行动的1d list
    :param order_of_stations: 站位
    :param if_action: 是否正常行动,False就自动开auto模式
    :return: 是否正常操作(开了auto认为非正常操作)
    """
    action = list(action)  # 如果改了后出什么问题就删掉这行
    if if_action:
        if action[0] == 8:
            press_and_release("alt")
            sleep(0.8)
            press_and_release("Enter")
            sleep(1)
            return True
        else:
            skill_flag: bool = True
            damage_limit_flag_list = [False, False, False]  # 本回合前排三个角色是否开启伤害值限制
            # 更换角色位置
            if action[1] != 0:
                if action[1] < 0:  # 伤害值限制
                    damage_limit_flag_list[0] = True
                    action[1] = abs(action[1])
                swap_role_by_initial_order(handle, 1, int(action[1]), order_of_stations)
            if action[4] != 0:
                if action[4] < 0:  # 伤害值限制
                    damage_limit_flag_list[1] = True
                    action[4] = abs(action[4])
                swap_role_by_initial_order(handle, 2, int(action[4]), order_of_stations)
            if action[7] != 0:
                if action[7] < 0:  # 伤害值限制
                    damage_limit_flag_list[2] = True
                    action[7] = abs(action[7])
                swap_role_by_initial_order(handle, 3, int(action[7]), order_of_stations)
            # 切换人格
            if action[1] - int(action[1]) == 0.5:  # 切换人格
                change_role(handle, 1)
            if action[4] - int(action[4]) == 0.5:  # 切换人格
                change_role(handle, 2)
            if action[7] - int(action[7]) == 0.5:  # 切换人格
                change_role(handle, 3)
            # 选择角色技能
            if action[1] != 0:
                if not choose_skill_and_select_target(handle, order_of_stations, 1, action[2], int(action[3]),
                                                      damage_limit_flag=damage_limit_flag_list[0]):
                    skill_flag = False
                    sleep(1)  # 重新打开技能栏再尝试一次,排除大多数识别错误
                    if choose_skill_and_select_target(handle, order_of_stations, 1, action[2], int(action[3])):
                        skill_flag = True
            if action[4] != 0:
                if not choose_skill_and_select_target(handle, order_of_stations, 2, action[5], int(action[6]),
                                                      damage_limit_flag=damage_limit_flag_list[1]):
                    skill_flag = False
                    sleep(1)
                    if choose_skill_and_select_target(handle, order_of_stations, 2, action[5], int(action[6])):
                        skill_flag = True
            if action[7] != 0:
                if not choose_skill_and_select_target(handle, order_of_stations, 3, action[8], int(action[9]),
                                                      damage_limit_flag=damage_limit_flag_list[2]):
                    skill_flag = False
                    sleep(1)
                    if choose_skill_and_select_target(handle, order_of_stations, 3, action[8], int(action[9])):
                        skill_flag = False
    else:
        skill_flag: bool = False
    return skill_flag


def clear_skill_use(handle, order_of_stations=None, check_list_this_turn: list = None):
    """在后开od后检测sp时,若检查角色处于前排,可能残留od前选取的技能,在sp检查前清空角色的技能选择情况
    check_list_this_turn = [[检查回合(首回合为1),角色1的进场编号,角色1正确的sp值],[回合,角色2......]]
    """
    if check_list_this_turn:  # 只清空前排需要检查的人的技能选取,加快速度
        for role in range(len(check_list_this_turn)):
            order = return_now_order(check_list_this_turn[role][1], order_of_stations)
            if order <= 3:
                choose_skill_and_select_target(handle, order_of_stations, order, 0, 0)
    else:  # 单纯前排全选普攻,与站位无关
        if order_of_stations is None:
            order_of_stations = [1, 2, 3, 4, 5, 6]
        choose_skill_and_select_target(handle, order_of_stations, 1, 0, 0)
        choose_skill_and_select_target(handle, order_of_stations, 2, 0, 0)
        choose_skill_and_select_target(handle, order_of_stations, 3, 0, 0)
        sleep(1)


def press_key(string_key: str, press_time=0.15, sleep_time=0.1):
    """跳剧情按ctrl用的"""
    press(string_key)
    sleep(press_time)
    release(string_key)
    sleep(sleep_time)


def press_key_list(key_list, p_s: float = 0.4):
    for press_event in range(len(key_list)):
        sleep(p_s)  # 识到图了不等于你马上能点
        press_and_release(key_list[press_event])


def switch_team(flag_function: Callable[[], bool | str | None]) -> bool:
    """检测到换队列表[9,0,0,0,0,0,0,0,0,0]的换队操作"""
    if flag_function() is True:  # True返回没有换队按钮
        return False
    else:  # 返回2,说明有换队按钮
        while flag_function() == "switch_team":
            press_key_list(["Esc", "Enter", "Esc"])
            sleep(3)
    return True


def sleep_until_flag_appear(
        flag_function: Callable[[], bool | str | None],
        stop_sleep_flag_list: list,
        thread_flag_function: Callable[[], bool] = None,
        sleep_action_function: Callable = None,
        search_frequency: float = recognize_button_circle,
        time_limit: int = 60):
    """
    在flag_function返回stop_sleep_flag_list中的元素前,等待直至超时
    :param flag_function: 判断何时结束等待的函数
    :param stop_sleep_flag_list: flag_function返回stop_sleep_flag_list中的元素后,结束等待
    :param thread_flag_function: 系统线程函数,若检测到返回False函数立即停止
    :param sleep_action_function: 等待过程中的操作函数,如skip跳过异时层剧情,梦幻螺旋energy empty停止自动时跳过结算等
    :param search_frequency: 搜索频率,单位秒
    :param time_limit: 时间限制,单位秒
    :return: "stop"/"timeout"+stop_sleep_flag_list中的元素,标识识别到flag的结果
    """
    if thread_flag_function is None:
        thread_flag_function = default_thread_flag

    t0 = time()
    while True:
        flag = flag_function()
        if flag in stop_sleep_flag_list:
            return flag
        elif not thread_flag_function():
            return "stop"
        elif time() - t0 > time_limit:
            return "timeout"
        else:
            if sleep_action_function is not None:
                sleep_action_function()
                sleep(1)
            sleep(search_frequency)


def auto_one_turn(
        auto_flag: str,
        handle: HWND,
        flag_function: Callable[[], bool | str | None],
        thread_flag_function: Callable[[], bool] = None,
        battle_end_flag_list: list = None,
        # 下面的基本可以不填
        action_flag_list: list = None,
        sleep_action_function: Callable = None,
        search_frequency: float = recognize_button_circle,
        time_limit: int = 90):
    """
    开启auto,等待下一动开始,或flag_function返回error_flag_list退出战斗

    :param auto_flag: ["stop", "empty over", "auto normal", "auto full", "re-enter"]
    :param handle: 句柄
    :param flag_function: 各个模式给出当前状态的函数
    :param thread_flag_function: 线程停止函数
    :param battle_end_flag_list: 各个模式标识战斗结束的flag(由flag_function返回)
    :param action_flag_list: 各个模式标识可以行动的flag(由flag_function返回)
    :param sleep_action_function: 各个模式在等待时,需要执行的操作函数(如skip剧情,点地板跳过energy empty后的结算)
    :param search_frequency: 识图频率
    :param time_limit: True/"stop"/"timeout" + battle_end_flag_list中元素(表示本回合开完auto,识别到flag后战斗结束)
    :return:
    """
    if thread_flag_function is None:
        thread_flag_function = default_thread_flag
    if action_flag_list is None:
        action_flag_list = [True, 2]

    t0 = time()
    while True:
        if not thread_flag_function():
            return "stop"
        elif time() - t0 > time_limit:
            return "timeout"
        flag = flag_function()
        if flag in action_flag_list:
            break
        elif flag in battle_end_flag_list:
            return flag
        else:
            sleep(search_frequency)

    # 开auto
    while True:
        if not thread_flag_function():
            return "stop"
        elif time() - t0 > time_limit:
            return "timeout"
        flag = flag_function()
        if flag in action_flag_list:
            sleep(search_frequency)
            if auto_flag == "auto normal":
                hbr_left_click(handle, click_point["auto"])
                sleep(1)
                hbr_left_click(handle, click_point["normal_full"][0])
            elif auto_flag == "auto full":
                hbr_left_click(handle, click_point["auto"])
                sleep(1)
                hbr_left_click(handle, click_point["normal_full"][1])
            elif auto_flag == "empty over":  # 普攻空过
                clear_skill_use(handle=handle)
                sleep(0.5)
                hbr_left_click(handle, click_point["start_action"])  # 按一下行动按钮
                sleep(0.2)
                press_and_release("Enter")
            else:
                return auto_flag
            sleep(3)
        else:
            break
        if auto_flag in ["auto normal", "auto full"]:  # 关掉等下一回合
            press_and_release("r")
            sleep(1)

    # 等待下一动或根据action_flag_list + error_flag_list的检测退出战斗
    sleep_flag = sleep_until_flag_appear(
        flag_function=flag_function,
        stop_sleep_flag_list=action_flag_list + battle_end_flag_list,
        thread_flag_function=thread_flag_function,
        sleep_action_function=sleep_action_function,
        search_frequency=search_frequency,
        time_limit=time_limit)
    return sleep_flag


def main_action_in_battle_one_turn(
        # 这部分内容基本必填
        handle: HWND,
        battle_list_all_teams: list,
        order_of_stations_all_teams: list,
        flag_function: Callable[[], bool | str | None],
        thread_flag_function: Callable[[], bool] = None,
        battle_end_flag_list: list = None,
        # sp od检查,可以不填
        sp_check_list_this_turn: list = None,
        od_percentage_limit: int = None,
        # 这部分内容基本不用填
        action_flag_list: list = None,
        sleep_action_function: Callable = None,
        if_sleep_until_next_turn: bool = True,
        search_frequency: float = recognize_button_circle,
        time_limit: int = 90):
    """
    行动并等待到下一动开始,如果识别到flag_function抛出error_flag_list的错误信息,提前停止函数运行,并返回错误信息,不能识别程序线程函数
    此为完全的机械操作版本,可以整个复制到主py文件中,并增加识别线程截止退出函数的内容
    :param handle: 窗口句柄
    :param battle_list_all_teams: 全队剩余的操作列表 3D list,仅操作第一队当前第一动
    :param order_of_stations_all_teams: 全队角色站位列表 2D list,仅操纵第一队
    :param flag_function: 返回目前战斗状态的函数 Callable[[], bool | str | None]
    :param thread_flag_function: 系统线程函数,返回True时程序正常运行,若检测到返回False,函数立即停止并返回"stop"
    :param battle_end_flag_list: 如果flag_function返回该列表中的值,代表战斗已结束(如提前打死了敌人),return该信息

    :param sp_check_list_this_turn: 本动的sp检查列表[[角色1初始编号, 最低sp], [角色2初始编号, 最低sp]......]
    :param od_percentage_limit: 检查本动的od百分比是否大于等于该值

    :param action_flag_list: start action按钮亮起,可以操作时flag_function的返回内容
    :param sleep_action_function: 等待过程中的操作函数,如skip跳过异时层剧情,梦幻螺旋energy empty停止自动时跳过结算等
    :param if_sleep_until_next_turn: 完成该动后,是否等待到下一动开始/flag_function抛出battle_end_flag_list中的返回值
    :param search_frequency: 搜索识图频率
    :param time_limit: 一动时间限制,超时返回"timeout"
    :return: True/"lack_od"/"can_not_rcg_od"/"lack_sp"/"timeout"/"stop"/"switch_team"/
    + action_flag_list元素(可以进入下一动) + battle_end_flag_list元素(战斗已结束)
    """
    # 默认值
    if thread_flag_function is None:
        thread_flag_function = default_thread_flag
    if action_flag_list is None:
        action_flag_list = global_action_flag_list_default
    if battle_end_flag_list is None:
        battle_end_flag_list = global_battle_end_flag_list_default

    t0 = time()
    # 判断是否可以开始行动,如start action按钮亮起,flag_function返回True "lack_od"
    flag_0 = flag_function()
    if not (flag_0 in action_flag_list):
        return flag_0

    od_str = str(int(abs(battle_list_all_teams[0][0][0])))

    # od检查 百分比数字,不含"%"
    if od_percentage_limit is not None:
        od_percentage = get_od_percentage()
        if od_percentage:
            if od_percentage < od_percentage_limit:
                return "lack_od"
        else:
            return "can_not_rcg_od"

    # 先开od板块
    if battle_list_all_teams[0][0][0] in [1.0, 2.0, 3.0]:
        od_level = get_od_level_battle()
        if od_level < battle_list_all_teams[0][0][0]:
            return "lack_od"
        while True:
            flag_use_od_before = flag_function()
            if flag_use_od_before in action_flag_list:  # 当前情况可使用od,如start action按钮亮起,flag_function返回True
                sleep(0.5)
                press_and_release("o")
                sleep(1)
                press_and_release(od_str)
                # 等待od动画,直至start action按钮重新亮起
                sleep_flag = sleep_until_flag_appear(
                    flag_function=flag_function,
                    stop_sleep_flag_list=action_flag_list,
                    thread_flag_function=thread_flag_function,
                    sleep_action_function=sleep_action_function,
                    search_frequency=search_frequency,
                    time_limit=time_limit)
                if sleep_flag in ["timeout", "stop"]:
                    return sleep_flag
                else:
                    break
            elif time() - t0 > time_limit:
                return "timeout"
            elif not thread_flag_function():
                return "stop"
            else:
                if sleep_action_function is not None:
                    sleep_action_function()
                    sleep(1)
                sleep(search_frequency)

    # sp识别板块 [[角色1初始编号, 最低sp], [角色2初始编号, 最低sp]......]
    if sp_check_list_this_turn is not None:
        for i in range(len(sp_check_list_this_turn)):
            sp = get_sp_through_initial_position(
                sp_check_list_this_turn[i][0],
                order_of_stations_all_teams[0])
            if sp_check_list_this_turn is not None:
                if sp < sp_check_list_this_turn[i][1]:
                    return "lack_sp"
            else:
                return "can_not_rcg_sp"

    # 正常行动/换队板块
    switch_team_flag: bool = False

    if battle_list_all_teams[0][0][0] == 9.0:
        test_log_write("检测到本动为换队")
        # 换队
        result_switch_team = switch_team(flag_function=flag_function)
        # 切战斗列表,并把换下队伍的战斗列表移到最后
        battle_list_remaining = list(battle_list_all_teams[0])  # 必须浅拷贝
        del battle_list_remaining[0]
        del battle_list_all_teams[0]
        battle_list_all_teams.append(battle_list_remaining)
        test_log_write("after_switch_team,battle_list_all_teams" + str(battle_list_all_teams))
        # 切站位表,并把换下队伍的站位列表移到最后
        order_of_stations = list(order_of_stations_all_teams[0])  # 必须浅拷贝
        del order_of_stations_all_teams[0]
        order_of_stations_all_teams.append(order_of_stations)
        test_log_write("after_switch_team,order_of_stations_all_teams" + str(order_of_stations_all_teams))

        if result_switch_team:
            switch_team_flag = True
    else:
        # 正常行动
        action_flag = action_in_battle_one_turn(
            handle=handle,
            action=battle_list_all_teams[0][0],
            order_of_stations=order_of_stations_all_teams[0])
        # print("action_flag=", action_flag)
        if action_flag is False:
            return "lack_sp"
        else:
            hbr_left_click(handle, click_point["start_action"])  # 按一下行动按钮
            sleep(0.2)
            press_and_release("Enter")
            sleep(search_frequency)

    # 后开od板块
    if not thread_flag_function():
        return "stop"
    elif battle_list_all_teams[0][0][0] in [-1.0, -2.0, -3.0]:
        sleep(1)
        while True:
            od_level = get_od_level_select()
            flag_use_od_after = flag_function()
            if od_level > 0:  # 发现可以发动od了
                if od_level < abs(battle_list_all_teams[0][0][0]):
                    press_and_release("Esc")
                    sleep(0.5)
                    return "lack_od"
                else:
                    sleep(0.5)
                    press_and_release(od_str)
                    sleep(1)
                    break  # 开出od
            elif flag_use_od_after in battle_end_flag_list:  # 可能是提前打死了敌人,战斗结束
                return flag_use_od_after
            elif time() - t0 > time_limit:
                return "timeout"
            elif not thread_flag_function():
                return "stop"
            else:
                press_and_release("o")
                sleep(search_frequency)

    if if_sleep_until_next_turn:  # 识别action_flag_list + battle_end_flag_list退出sleep
        sleep_flag = sleep_until_flag_appear(
            flag_function=flag_function,
            stop_sleep_flag_list=action_flag_list + battle_end_flag_list,
            thread_flag_function=thread_flag_function,
            sleep_action_function=sleep_action_function,
            search_frequency=search_frequency,
            time_limit=time_limit)

        if switch_team_flag is True:
            if sleep_flag in action_flag_list:
                # 本动换队且识别到下一动
                return "switch_team"
            else:  # battle_end_flag_list/stop/timeout 战斗结束
                return sleep_flag
        else:  # switch_team_flag is False
            if sleep_flag == "switch_team":  # 一定要有这一行判断
                # 下一动按钮亮起,检测到可以换队,而上一动没有换队,返回正常完成上一动的True
                return True
            else:  # True/stop/timeout + action_flag_list + battle_end_flag_list
                return sleep_flag
    else:
        if switch_team_flag is True:
            return "switch_team"
        else:
            return True


if __name__ == '__main__':
    from global_data import hbr_get_handle
    from screenshot_match import visionary_spiral_get_flag

    hbr_handle_ = hbr_get_handle()
    order_stations_ = [[1, 2, 3, 4, 5, 6]]
    action_list_ = [[[0.0, 2.0, 3.0, 0.0, 6.0, 1.0, 0.0, 1.0, 1.0, 0.0]]]

    battle_end_flag_list_ = [False, "battle_result", "on_the_way", "crystal_settlement", "energy_empty"]

    sleep(2)

    result = main_action_in_battle_one_turn(
        handle=hbr_handle_,
        battle_list_all_teams=action_list_,
        order_of_stations_all_teams=order_stations_,
        flag_function=visionary_spiral_get_flag,  # 梦幻螺旋flag函数
        thread_flag_function=None,
        battle_end_flag_list=battle_end_flag_list_,

        od_percentage_limit=10,
        sp_check_list_this_turn=None,

        action_flag_list=None,  # [True, 2] 2表示可以换队,左上change team按钮亮起
        sleep_action_function=None,
        if_sleep_until_next_turn=True,
        search_frequency=0.5,
        time_limit=90)

    print(result)
    print("测试返回")
