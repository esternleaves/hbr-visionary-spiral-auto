# 小退战斗/大退 重进hbr函数
import os
import cv2
import win32gui
import win32con
import time
import numpy as np
from typing import Callable
from time import sleep
from mouse import hbr_left_click
from global_data import hbr_get_handle, hbr_url, click_point, search_range, root_path, test_log_write
from screenshot_match import visionary_spiral_get_flag, match_p_in_w, capture_image_png, is_black


# login_screen识图
login_screen = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "login_screen.png"),
                    dtype=np.uint8), flags=-1)
# now_loading识图
now_loading = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "now_loading.png"),
                    dtype=np.uint8), flags=-1)
# 出击按钮
attack_visionary_spiral = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "enter_battle", "attack_visionary_spiral.png"),
                    dtype=np.uint8), flags=-1)


def close_window_by_handle(hwnd) -> bool:
    """
    通过窗口句柄关闭窗口 (发送 WM_CLOSE 消息)
    :return: 是否关闭
    """
    try:
        # 向指定句柄的窗口发送关闭消息
        win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
        # print(f"已向句柄 {hwnd} 的窗口发送关闭消息.")
        return True
    except Exception as e:
        # print(f"关闭窗口时出错: {e}")
        return False


def hbr_start(time_limit=90) -> bool:
    """
    若hbr窗口未打开,打开hbr窗口
    :param time_limit: 时间限制,超时打开失败
    :return: 是否打开成功
    """
    t0 = time.time()
    while True:
        if hbr_get_handle():
            return True
        elif time.time() - t0 > time_limit:
            return False
        else:
            os.startfile(hbr_url)
            sleep(10)


def hbr_end(
        handle_,
        time_limit=90) -> bool:
    """
    若hbr窗口未关闭,关闭hbr窗口
    :param handle_: 窗口句柄
    :param time_limit: 时间限制,超时打开失败
    :return: 是否关闭成功
    """
    t0 = time.time()
    if handle_:
        close_window_by_handle(handle_)
        sleep(3)
    while True:
        if handle_ := hbr_get_handle():
            close_window_by_handle(handle_)
            sleep(5)
        elif time.time() - t0 > time_limit:
            return False
        else:
            return True


def rcg_login_screen(
        match_tolerance=0.997,
        is_test=False):
    """
    识别重开hbr游戏后进入登录界面
    :param match_tolerance:
    :param is_test:
    :return:
    """
    if match_p_in_w(image_array=capture_image_png(search_range["login_screen"])[:, :, :3],
                    template=login_screen,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        return True
    else:
        return False


def re_enter_hbr(
        time_limit=120,
        is_test=False) -> bool:
    """
    大退重进hbr游戏,检测到Tap to start界面出现后,点击进入游戏,成功进入后return True
    :param time_limit:
    :param is_test:
    :return: 重进成功为True
    """
    t0 = time.time()
    if handle_ := hbr_get_handle():
        hbr_end(handle_, time_limit=time_limit)
    sleep(1)
    hbr_start(time_limit=time_limit)
    sleep(1)
    while not rcg_login_screen(is_test=is_test):
        if time.time() - t0 > time_limit:
            return False
        else:
            sleep(2)
    handle_ = hbr_get_handle()
    while rcg_login_screen(is_test=is_test):
        if time.time() - t0 > time_limit:
            return False
        else:
            hbr_left_click(handle_, click_point["empty_position_visionary_spiral"])
            sleep(2)
    return True


def rcg_attack_visionary_spiral(
        match_tolerance=0.95,
        is_test=False):
    """
    :param match_tolerance:
    :param is_test:
    :return:
    """
    if match_p_in_w(image_array=capture_image_png(search_range["attack_visionary_spiral"])[:, :, :3],
                    template=attack_visionary_spiral,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        return True
    else:
        return False


def re_enter_after_two_black_screen(
        re_enter_timing=0.3,
        time_limit=60,
        is_test=False):
    t0 = time.time()
    while True:
        if is_black(is_test=is_test):
            test_log_write("检测到首轮黑屏")
            while True:  # 等待播放飞机起飞动画
                if not is_black():  # 第一次黑屏结束
                    break
                elif time.time() - t0 > time_limit:
                    return False
                else:
                    sleep(0.05)
            test_log_write("首轮黑屏结束")
            while True:  # 坐飞机动画等待中
                if is_black():
                    test_log_write("检测到第二轮黑屏,已大退,准备重进")
                    sleep(re_enter_timing)
                    return re_enter_hbr()
                elif time.time() - t0 > time_limit:
                    return False
                else:
                    sleep(0.05)

        elif time.time() - t0 > time_limit:
            return False

        else:
            sleep(0.1)


def re_enter_hbr_when_enter_visionary_spiral_first_time(
        match_tolerance: float = 0.95,
        time_limit=180,
        re_enter_timing=0.4,  #
        is_test=False,
        thread_flag_function: Callable[[], bool] = None,
        if_click_attack=True) -> bool:
    """
    开局坐飞机大退识别函数
    :param match_tolerance:
    :param time_limit: 大退总时限
    :param re_enter_timing: 黑屏后读秒大退时间,若为-1,则识别到now_loading亮起后再大退,为正则为飞机起飞后读秒
    :param is_test: 是否调试
    :param thread_flag_function:
    :param if_click_attack: 是否主动单击"出击按钮"进入
    :return:
    """
    if rcg_attack_visionary_spiral():

        test_log_write("检测到迷宫出击界面的'出击'按钮,等待点击出击")
        sleep(1)

        if if_click_attack:
            handle = hbr_get_handle()
            hbr_left_click(handle, click_point["attack_visionary_spiral"])

        t0 = time.time()
        while True:
            if re_enter_timing > 0:  # 两次黑屏后读秒大退
                return re_enter_after_two_black_screen(
                    re_enter_timing=re_enter_timing,
                    time_limit=time_limit,
                    is_test=is_test
                )
            # 检测到now loading后0.3秒退
            if is_black(is_test=is_test):

                while True:
                    if match_p_in_w(image_array=capture_image_png(search_range["now_loading"])[:, :, :3],
                                    template=now_loading,
                                    match_tolerance=match_tolerance,
                                    is_test=is_test):
                        sleep(0.1)
                        test_log_write("检测到now loading")
                        if match_p_in_w(image_array=capture_image_png(search_range["now_loading"])[:, :, :3],
                                        template=now_loading,
                                        match_tolerance=match_tolerance,
                                        is_test=is_test):
                            sleep(0.2)
                            re_enter_hbr(time_limit=time_limit, is_test=is_test)
                            return True
                    sleep(0.2)

            elif time.time() - t0 > time_limit:
                return False

            else:
                sleep(0.2)  # 0.4
    else:
        return False


def if_close_map_or_complete_teleportation_visionary_spiral(
        is_test: bool = False,
        search_frequency: float = 0.5):
    """梦幻螺旋中,检测到打开地图后,在完成传送点间的传送/关闭地图前阻塞重开(程序无法区分传送点间传送的动画和进入下一层的动画)"""
    while visionary_spiral_get_flag(is_test=is_test) == "map":
        if is_test:
            print("检测到地图打开中")
        sleep(search_frequency)
    if is_test:
        print("检测到离开地图界面")

    # 检测到地图flag消失,说明关闭地图或进行了传送,此时阻塞进程直至确认进入道中,因为程序不能区分换层动画和传送动画
    for i in range(int(10 / search_frequency + 1)):  # 认为传送动画不超过10s
        if visionary_spiral_get_flag(is_test=is_test) == "on_the_way":

            if is_test:
                print("检测到可能关闭地图返回道中/完成传送")
            sleep(1)

            if visionary_spiral_get_flag(is_test=is_test) == "on_the_way":  # 关闭地图或传送动画已播放完成
                if is_test:
                    print("确认已关闭地图返回道中/完成传送")
                break
            else:
                sleep(search_frequency)

        else:
            sleep(search_frequency)
    return True


def re_enter_hbr_when_enter_visionary_spiral(
        match_tolerance: float = 0.95,
        time_limit=180,
        re_enter_count: int = 1,
        re_enter_timing: float = 0.3,  #
        re_enter_timing_other: float = 0.7,
        is_test=False,
        if_click_attack=False) -> bool:
    """
    开局坐飞机大退识别函数
    :param match_tolerance:
    :param time_limit: 大退总时限
    :param re_enter_count: 重开次数
    :param re_enter_timing: 首次二轮黑屏后读秒大退时间,若为-1,则识别到now_loading亮起后再大退,为正则为飞机起飞后黑屏读秒大退
    :param re_enter_timing_other: 非首次二轮黑屏后读秒大退时间,第二次黑屏后大退
    :param is_test: 是否调试
    :param if_click_attack: 是否主动单击"出击按钮"进入
    :return:
    """
    # 不大退,直接等待进入迷宫
    if re_enter_count < 1:
        t0 = time.time()
        handle = hbr_get_handle()
        hbr_left_click(handle, click_point["attack_visionary_spiral"])
        while not visionary_spiral_get_flag() == "on_the_way":
            if time.time() - t0 > time_limit:
                return False
            else:
                sleep(2)
        return True
    # 首次大退,用老函数
    r1 = re_enter_hbr_when_enter_visionary_spiral_first_time(
        match_tolerance=match_tolerance,
        time_limit=time_limit,
        re_enter_timing=re_enter_timing,  #
        is_test=is_test,
        if_click_attack=if_click_attack)

    if r1 is False:
        return False

    for i in range(re_enter_count - 1):
        test_log_write("已完成" + str(i + 1) + "轮大退并重进,准备进行第" + str(i + 2) + "次大退")
        ri = re_enter_after_two_black_screen(
                    re_enter_timing=re_enter_timing_other,
                    time_limit=time_limit,
                    is_test=is_test
                )
        if not ri:
            return False

    # 完成所有大退,等待进入迷宫
    t0 = time.time()
    while not visionary_spiral_get_flag() == "on_the_way":
        if time.time() - t0 > time_limit:
            return False
        else:
            sleep(2)

    return True


if __name__ == '__main__':  # pyinstaller re_enter_tools.py  打包指令
    sleep(1)
    # t0 = time.time()
    # rcg_re_enter_flag()
    # print("识图用时(s):", time.time() - t0)
    # result = re_enter_after_two_black_screen(re_enter_timing=0.3, is_test=True)
    print(re_enter_hbr_when_enter_visionary_spiral(re_enter_count=3, is_test=True))
    # print(is_black(is_test=True))
    # print(rcg_attack_visionary_spiral(match_tolerance=0.95, is_test=True))
    # print(if_close_map_or_complete_transmission_visionary_spiral(is_test=True, search_frequency=0.35))
    # re_enter_hbr(is_test=True)
    """
    while True:
        rcg_login_screen(is_test=True)
        sleep(1)"""
    # test_rcg_switch_floor(is_test=True)
    # print(search_frequency_visionary_spiral)
