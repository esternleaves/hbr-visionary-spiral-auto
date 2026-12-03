import os
import time
import threading
import ctypes
import numpy as np
import global_data

from tkinter import *
from tkinter import ttk
from typing import Callable
from time import sleep
from keyboard import press_and_release
from mouse import hbr_left_click
from global_data import (search_range, awaken_hbr_window, click_point, data,
                         hbr_get_handle, root_path, test_log_write)

from presets_read import get_sp_check_list, output_battle_list, get_od_check_list
from presets_read import save_text_content_into_txt, load_txt_content_into_text, load_setting, save_setting

from re_enter_hbr import rcg_attack_visionary_spiral, re_enter_hbr_when_enter_visionary_spiral

from screenshot_match import get_start_flag, default_recognition, rcg_daily_rewards_and_exit, save_enemy_label, rcg_hp
from screenshot_match import visionary_spiral_auto_normal, visionary_spiral_get_flag, turn_off_auto_visionary_spiral
from number_recognize import get_sp_through_initial_position, get_od_percentage

from action_in_battle_one_turn import main_action_in_battle_one_turn, press_key_list, auto_one_turn

from visionary_spiral_card_choose import visionary_spiral_card_use

ui_range = [700, 0, 1650, 500]  # 窗口范围[左上角x,左上角y,右下角x,右下角y]
ui_er = [search_range["window_size"][2] - ui_range[0], 0, ui_range[2] - ui_range[0], ui_range[3] - ui_range[1]]
ui_ot = [0, 0, search_range["window_size"][2] - ui_range[0], ui_range[3] - ui_range[1]]  # 被hbr窗口遮挡的部分
py_file_name = ((os.path.abspath(__file__)).split('\\')[-1]).replace('.py', '')


def default_place(item, place_range: list, default_interval: int = 3):
    """组件默认的place方法"""
    item.place(x=int(place_range[0] + default_interval), y=int(place_range[1] + default_interval),
               width=int(place_range[2] - place_range[0] - default_interval),
               height=int(place_range[3] - place_range[1] - default_interval), anchor=NW)


def grid_range_in_window(grid_list: list, range_in_window: list, rows=100, columns=100) -> list:
    """range_in_window窗口内执行grid()的区域,返回相对窗口自身的range,分了100*100"""
    width, height = ((range_in_window[2] - range_in_window[0]) / rows,
                     (range_in_window[3] - range_in_window[1]) / columns)
    return [range_in_window[0] + grid_list[0] * width, range_in_window[1] + grid_list[1] * height,
            range_in_window[0] + grid_list[2] * width, range_in_window[1] + grid_list[3] * height]


def expose_range_grid(item, grid_list: list, default_interval=4):
    """不在hbr窗口遮挡范围内的grid()"""
    default_place(item, grid_range_in_window(grid_list, ui_er), default_interval=default_interval)


def other_grid(item, grid_list: list, default_interval=1):
    """在hbr窗口遮挡范围内的grid()"""
    default_place(item, grid_range_in_window(grid_list, ui_ot), default_interval=default_interval)


def gbr(number, rows=10, columns=3) -> list:
    """快捷按钮的简易grid排布"""
    row, column = number // columns, number % columns
    place_range = grid_range_in_window([0, 17, 33, 99],  # 快捷排布区
                                       [0, 0, search_range["window_size"][2] - ui_range[0], ui_range[3] - ui_range[1]])
    width, height = (place_range[2]-place_range[0])/columns, (place_range[3]-place_range[1])/rows
    return [int(place_range[0] + width * column), int(place_range[1] + height * row),
            int(place_range[0] + width * column + width), int(place_range[1] + height * row + height)]


def update_entry(target_entry, update_text_):
    target_entry.delete(0, END)
    target_entry.insert(0, string=str(update_text_))


def update_text(target_text, update_text_):
    target_text.delete(1.0, END)
    target_text.insert(1.0, update_text_)


def get_non_repeatable_index_list(vars_list: list) -> list:
    return [i for i, var in enumerate(vars_list) if var.get() == 1]


def init_checkboxes(vars_list, initial_list):
    for var in vars_list:
        var.set(0)
    for idx in initial_list:
        if 0 <= idx < len(vars_list):
            vars_list[idx].set(1)


def if_close_map_or_complete_teleportation_visionary_spiral(
        is_test: bool = False,
        search_frequency: float = 0.5):
    """梦幻螺旋中,检测到打开地图后,在完成传送点间的传送/关闭地图前阻塞换层识别(程序无法区分传送点间传送的动画和进入下一层的动画)"""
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


class Application(Frame):
    """hbr自动战斗脚本的ui"""
    root = Tk()

    root.title(py_file_name + " (使用时请将游戏界面设为视窗1280*720,屏幕缩放为100%)")
    ui_windows_range = ui_range  # 窗口范围的屏幕坐标, [左上X, 左上Y,右下X, 右下Y]
    exposure_x_range = [search_range["window_size"][2], ui_windows_range[2]]  # 暴露在hbr窗口外的部分
    root.geometry(str(ui_windows_range[2] - ui_windows_range[0]) + "x" + str(ui_windows_range[3] - ui_windows_range[1])
                  + "+" + str(ui_windows_range[0]) + "+" + str(ui_windows_range[1]))
    root.resizable(False, False)

    # 固定读取
    is_test = data["is_test"]
    search_frequency = data["search_frequency"]

    def __init__(self, master=root):
        super().__init__(master)
        self.master = master
        self.pack()
        self.root.bind('<Control-Alt-c>', lambda event: self.hbr_auto_battle_stop)
        self.root.protocol("WM_DELETE_WINDOW", self._quit)  # 终止线程再关窗口
        # default_font = font.nametofont("TkDefaultFont")
        # default_font.configure(family="Light", size=10)
        # 日志打印区
        self.scrollbar_log = Scrollbar(self.master, orient="vertical")
        self.text_log = Text(self.master, yscrollcommand=self.scrollbar_log.set, font=("arial", 12))
        self.scrollbar_log.config(command=self.text_log.yview)
        expose_range_grid(self.text_log, [1, 14, 94, 99], default_interval=0)
        expose_range_grid(self.scrollbar_log, [94, 14, 100, 99], default_interval=0)
        # 重开区-sp检查设置区
        self.if_pause_when_all_passed_var = IntVar()
        self.record_after_pause_var = IntVar()
        self.if_pause_when_all_check_passed = Checkbutton(self.master, variable=self.if_pause_when_all_passed_var,
                                                          text="spod检查内容\n全通过后暂停")
        other_grid(self.if_pause_when_all_check_passed, [82, 92, 99, 100], default_interval=0)
        # 操作区
        self.save_all_button = Button(self.master, text="保存\n设定", command=self.save_all_presets, font=("arial", 13))
        self.is_test_var = IntVar()
        self.is_test_set = Checkbutton(self.master, variable=self.is_test_var, text="调试模式", font=("arial", 10))

        self.run_button = Button(self.master, text="运行\n程序", command=self.press_run_button, font=("arial", 13))
        self.stop_button = Button(self.master, text="停止", command=self.hbr_auto_battle_stop)
        self.continue_button = Button(self.master, text="(暂不可用)", command=self.press_continue_button)

        # 启动模式
        self.tip_start_mode = Label(self.master, text="启动模式")
        self.selected_var_start_mode = StringVar(value="普通")
        self.combo_start_mode_values = ["普通", "梦幻螺旋", "钟楼", "(待添加)"]
        self.combo_start_mode = ttk.Combobox(
            self.master, textvariable=self.selected_var_start_mode,
            values=self.combo_start_mode_values)
        self.combo_start_mode['state'] = 'readonly'
        expose_range_grid(self.tip_start_mode, [25, 3.6, 50, 8])
        expose_range_grid(self.combo_start_mode, [25, 8, 50, 14])
        self.combo_start_mode.bind("<<ComboboxSelected>>", self.set_start_mode)
        # 保存/是否调试
        expose_range_grid(self.save_all_button, [0, 0, 25, 14])
        expose_range_grid(self.is_test_set, [25, 0, 50, 4])
        # 启动,暂停,停止
        expose_range_grid(self.run_button, [50, 0, 75, 14])
        expose_range_grid(self.stop_button, [75, 0, 100, 7])
        expose_range_grid(self.continue_button, [75, 7, 100, 14])

        # 操作不可用时 grid_range_in_window([81, 8, 100, 41], ui_ot)
        # self.choose_action_when_wrong(grid_range_in_window([81, 8, 100, 41], ui_ot))
        # other_grid(self.if_skip_plot_checkbutton, [82, 0, 99, 8])
        # 缺少sp/od时如何行动
        self.tip_when_lack_spod = Label(self.master, text="sp/od不足时")
        self.selected_var_when_lack_spod = StringVar(value="empty over")
        self.combo_when_lack_spod_values = ["stop", "empty over", "auto normal", "auto full", "re-enter"]
        self.combo_when_lack_spod = ttk.Combobox(
            self.master, textvariable=self.selected_var_when_lack_spod,
            values=self.combo_when_lack_spod_values)
        self.combo_when_lack_spod['state'] = 'readonly'
        other_grid(self.tip_when_lack_spod, [81, 0, 100, 4])
        other_grid(self.combo_when_lack_spod, [83, 4, 99, 9])
        # 战斗列表执行完毕,敌人还活着时如何行动
        self.tip_when_battle_list_empty = Label(self.master, text="战斗列表执行完毕\n,敌人还活着时")
        self.selected_var_when_battle_list_empty = StringVar(value="auto full")
        self.combo_when_battle_list_empty_values = ["stop", "empty over", "auto normal", "auto full", "re-enter"]
        self.combo_when_battle_list_empty = ttk.Combobox(
            self.master, textvariable=self.selected_var_when_battle_list_empty,
            values=self.combo_when_battle_list_empty_values)
        self.combo_when_battle_list_empty['state'] = 'readonly'
        other_grid(self.tip_when_battle_list_empty, [81, 9, 100, 16])
        other_grid(self.combo_when_battle_list_empty, [83, 16, 99, 21])
        # 识图频率
        self.tip_search_frequency = Label(self.master, text="常规识图间隔", font=("Light", 9))
        self.entry_search_frequency = Entry(self.master, font=("Light", 10))
        other_grid(self.tip_search_frequency, [81, 21, 94, 26])
        other_grid(self.entry_search_frequency, [93, 21.5, 99, 26])
        # 梦幻螺旋设置
        self.tip_visionary_spiral_set = Label(self.master, text="梦幻螺旋设置", font=("Light", 11), justify='left')
        other_grid(self.tip_visionary_spiral_set, [81, 25.5, 99, 30.5])

        # 大退总次数
        self.tip_re_enter_count = Label(self.master, text="大退总次数", font=("Light", 8))
        self.entry_re_enter_count = Entry(self.master, font=("Light", 10))
        other_grid(self.tip_re_enter_count, [81, 30, 94, 33.5])
        other_grid(self.entry_re_enter_count, [93, 30, 99, 33.5])
        # 首轮大退时机
        self.tip_re_enter_timing = Label(self.master, text="首轮大退时机", font=("Light", 8))
        self.entry_re_enter_timing = Entry(self.master, font=("Light", 10))
        other_grid(self.tip_re_enter_timing, [81, 33.5, 94, 37])
        other_grid(self.entry_re_enter_timing, [93, 33.5, 99, 37])
        # 后续大退时机
        self.tip_re_enter_timing_other = Label(self.master, text="后续大退时机", font=("Light", 8))
        self.entry_re_enter_timing_other = Entry(self.master, font=("Light", 10))
        other_grid(self.tip_re_enter_timing_other, [81, 37, 94, 40.5])
        other_grid(self.entry_re_enter_timing_other, [93, 37, 99, 40.5])

        # 重开道具使用限制 [93, 30, 99, 44])
        self.tip_item = Label(self.master, text="道具限制:废墟票\n:生命石:预备生命力\n:生命力", font=("Light", 9))
        self.entry_item = Entry(self.master, font=("arial", 11), justify='right')
        other_grid(self.tip_item, [81, 40, 99, 50])
        other_grid(self.entry_item, [82, 48, 98, 52])
        # 重开层数
        self.tip_re_enter_floor = Label(self.master, text="重开层数")
        self.selected_var_re_enter_floor = StringVar(value="51")
        self.combo_re_enter_floor_values = ["51", "46", "41", "36", "31"]
        self.combo_re_enter_floor = ttk.Combobox(
            self.master, textvariable=self.selected_var_re_enter_floor,
            values=self.combo_re_enter_floor_values)
        self.combo_re_enter_floor['state'] = 'readonly'
        other_grid(self.tip_re_enter_floor, [81, 52, 92, 56])
        other_grid(self.combo_re_enter_floor, [92, 52, 99, 56])

        # 何时停止(无0池卡片遇boss时)/退出(开战hp低于一定值)
        self.tip_timing_to_stop = Label(self.master, text="停止运行时机")
        self.selected_var_timing_to_stop = StringVar(value="无")
        self.combo_timing_to_stop_values = ["无", "无0池卡遇boss1", "无0池卡遇boss2", "无0池卡遇boss3",
                                            "遇boss1", "遇boss2", "遇boss3"]
        self.combo_timing_to_stop = ttk.Combobox(
            self.master, textvariable=self.selected_var_timing_to_stop,
            values=self.combo_timing_to_stop_values)
        self.combo_timing_to_stop['state'] = 'readonly'
        other_grid(self.tip_timing_to_stop, [81, 56, 100, 59])
        other_grid(self.combo_timing_to_stop, [81, 59, 100, 63])

        self.tip_timing_to_exit = Label(self.master, text="退出战斗时机:上次")
        self.selected_var_timing_to_exit = StringVar(value="开战时hp=0")
        self.combo_timing_to_exit_values = ["开战时hp=0", "开战时hp<=20", "开战时hp<=40", "开战时hp<=60",
                                            "开战时hp<=80", "体力为空后"]
        self.combo_timing_to_exit = ttk.Combobox(
            self.master, textvariable=self.selected_var_timing_to_exit,
            values=self.combo_timing_to_exit_values)
        self.combo_timing_to_exit['state'] = 'readonly'
        other_grid(self.tip_timing_to_exit, [81, 63, 100, 67])
        other_grid(self.combo_timing_to_exit, [81, 67, 100, 71])
        # 不可重复池
        self.tip_non_repeatable_pool = Label(self.master, text="存储不可重复卡的卡池", font=("Light", 8))
        self.vars_non_repeatable_index = [IntVar() for _ in range(4)]
        self.pool_0 = Checkbutton(self.master, variable=self.vars_non_repeatable_index[0], text="池子0")
        self.pool_1 = Checkbutton(self.master, variable=self.vars_non_repeatable_index[1], text="池子1")
        self.pool_2 = Checkbutton(self.master, variable=self.vars_non_repeatable_index[2], text="池子2")
        self.pool_3 = Checkbutton(self.master, variable=self.vars_non_repeatable_index[3], text="池子3")
        other_grid(self.tip_non_repeatable_pool, [79, 71, 101, 74])
        other_grid(self.pool_0, [81, 74, 90, 78])
        other_grid(self.pool_1, [90, 74, 100, 78])
        other_grid(self.pool_2, [81, 78, 90, 82])
        other_grid(self.pool_3, [90, 78, 100, 82])

        # 战斗方案选择/自定义打开区
        self.label_battle_list_edite = Label(self.master, text="编辑中/普通模式下待执行方案", font=("arial", 11), anchor="w")
        self.entry_battle_list_edite = Entry(self.master, font=("arial", 11))
        self.tip_battle_list_edite = Label(self.master, text=".txt", font=("arial", 11), anchor="w")
        self.button_battle_list_edite = Button(self.master, text="打开", font=("arial", 11),
                                               command=self.print_presets)
        other_grid(self.label_battle_list_edite, [0, 1, 33, 7])
        other_grid(self.entry_battle_list_edite, [33, 1, 68, 7])
        other_grid(self.tip_battle_list_edite, [67, 2, 72, 7])
        other_grid(self.button_battle_list_edite, [72, 0, 82, 8])
        # 快捷编辑
        self.scrollbar_battle_list_edite = Scrollbar(self.master, orient="vertical")
        self.text_battle_list_edite = Text(self.master, yscrollcommand=self.scrollbar_battle_list_edite.set,
                                           font=("arial", 17))
        self.scrollbar_battle_list_edite.config(command=self.text_battle_list_edite.yview)
        other_grid(self.text_battle_list_edite, [33, 8, 78, 99], default_interval=0)
        other_grid(self.scrollbar_battle_list_edite, [78, 8, 81, 99], default_interval=0)
        # 批量安放快捷按钮
        self.tip_battle_list_edite = Label(
            self.master, text="快捷编辑/快捷选择\n普通启动模式战斗方案", font=("Light", 11), anchor="w")
        other_grid(self.tip_battle_list_edite, [0, 8, 33, 16])
        self.creat_convenient_component(gbr(0), "0", "0")
        self.creat_convenient_component(gbr(1), "1", "1")
        self.creat_convenient_component(gbr(2), "2", "2")
        self.creat_convenient_component(gbr(3), "3", "3")
        self.creat_convenient_component(gbr(4), "4", "4")
        self.creat_convenient_component(gbr(5), "5", "5")
        self.creat_convenient_component(gbr(6), "6", "6")
        self.creat_convenient_component(gbr(7), "7", "7")
        self.creat_convenient_component(gbr(8), "8", "8")
        self.creat_convenient_component(gbr(9), "9", "9")
        self.creat_convenient_component(gbr(10), "积分挑战", "score_attack")
        self.creat_convenient_component(gbr(11), "钟楼", "bell_tower")
        self.creat_convenient_component(gbr(12), "异时层", "divergence")
        self.creat_convenient_component(gbr(13), "炽天使\n遭遇战", "seraph_skirmish_sim_1f")
        self.creat_convenient_component(gbr(14), "梦幻螺旋\n开局启动", "visionary_spiral_0")
        self.creat_convenient_component(gbr(15), "梦幻螺旋\n连续战斗1", "visionary_spiral_1")
        self.creat_convenient_component(gbr(16), "梦幻螺旋\n连续战斗2", "visionary_spiral_2")
        self.creat_convenient_component(gbr(17), "梦幻螺旋\n连续战斗3", "visionary_spiral_3")
        self.creat_convenient_component(gbr(18), "梦幻螺旋\nboss1", "visionary_spiral_boss1")
        self.creat_convenient_component(gbr(19), "梦幻螺旋\nboss2", "visionary_spiral_boss2")
        self.creat_convenient_component(gbr(20), "梦幻螺旋\nboss3", "visionary_spiral_boss3")
        self.parent_battle_list_name: str = "0"
        # 其他功能区
        self.tip_other = Label(self.master, text="其他功能", font=("Light", 12))
        default_place(self.tip_other, gbr(21))
        self.open_corresponding_checklist(gbr(22), "打开对应\nsp检查表", "sp")
        self.open_corresponding_checklist(gbr(23), "打开对应\nod检查表", "od")
        self.sp_check_test(gbr(24))  #
        self.shot_enemy_label(gbr(25))
        # 异时层数据
        self.ability_up_limit: int = 0  # 异时层梦泪使用限制次数
        self.divergence_enemy_number: int = 1  # 异时层敌人选择,从左到右分别为1,2,3....
        self.ability_up_number: int = 0  # 异时层梦泪使用层数
        # 暂停前残留数据
        self.un_executed_battle_list_all_teams = None
        self.un_executed_inherited_order_of_stations = None
        self.un_executed_inherited_turn = 0
        # 函数运行参量
        self.hbr_handle = None
        self.battle_list_all_teams = None
        self.order_of_stations_all_teams = None
        self.start_mode = 0
        self.inherited_order_of_stations = None
        self.sp_check_list = None
        self.od_check_list = None
        self.inherited_turn = 0
        self.action_flag_when_wrong: int = 0
        self.record_after_pause_flag = False
        # 初始化默认值,线程停止符
        self.initialize()
        self.run_thread_flag: bool = True

        # 大退时机
        self.re_enter_timing: float = 0.4
        self.re_enter_count = 3
        self.re_enter_timing_other = 0.9
        self.re_enter_floor = 51
        self.timing_to_stop = "无"
        self.timing_to_exit = "开战时hp=0"
        # 梦幻螺旋道具使用参数 -1=全部使用
        self.rest_flag: int = 0  # 0 energy+5, 1 dp, 2 +3
        self.item_limit = [0, 0, 0, -1]  # [废墟票使用限制，生命石使用限制，预备生命力使用限制，生命力使用限制]
        self.energy_empty_flag = False
        self.fork_flag: int = 0

        self.battle_count: int = 0
        self.item_used = [0, 0, 0, 0]  # [废墟票已使用次数，生命石已使用次数，预备生命力已使用次数，生命力已使用次数]
        self.battle_count_energy_empty: int = 0
        self.card_pool_active = [None, None, None, None]
        self.card_pool_storage = [None, None, None, None]
        # 手里四张牌所属池子及顺位 [[-1, -1], [-1, -1], [-1, -1], [-1, -1]]
        self.flag_when_lack_spod: str = "empty over"  # ["stop", "empty over", "auto normal", "auto full", "re-enter"]
        self.flag_when_battle_list_empty = "auto full"  # ["stop", "empty over", "auto normal", "auto full", "re-enter"]
        # 不可重复池列表
        self.non_repeatable_index_list: list = []
        # 梦幻螺旋局内参数
        self.floor = int(self.re_enter_floor)
        self.room = 1

    def refresh_visionary_spiral_set(self):
        """重进迷宫后,刷新设置"""
        # 暂停模块
        self.inherited_order_of_stations = None
        self.inherited_turn = 0
        # 梦幻螺旋模块
        self.battle_count: int = 0
        self.battle_count_energy_empty: int = 0
        self.energy_empty_flag = False
        self.card_pool_active = [None, None, None, None]
        self.card_pool_storage = [None, None, None, None]
        # 梦幻螺旋局内参数
        self.floor = int(self.re_enter_floor)
        self.room = 1

    def save_all_presets(self):
        """保存全部修改内容到txt文档和程序, 运行前也执行一次"""
        # 保存sp_check_list
        self.sp_check_list = get_sp_check_list(self.parent_battle_list_name)
        # 保存od_check_list
        self.od_check_list = get_od_check_list(self.parent_battle_list_name)
        # 根据entry_battle_list_edite中的文件名保存text_battle_list_edite中的内容
        file_name = self.entry_battle_list_edite.get()
        if file_name in ["editable_note", "visionary_spiral_set"]:  # 自定义提示文本,梦幻螺旋设置
            path_set = os.path.join(root_path, "battle_presets", file_name + ".txt")
            save_text_content_into_txt(self.text_battle_list_edite, path_set)
        else:
            path_battle_list = os.path.join(root_path, "battle_presets", file_name + ".txt")
            save_text_content_into_txt(self.text_battle_list_edite, path_battle_list)

        # 保存start_mode
        self.start_mode = int(self.combo_start_mode_values.index(self.selected_var_start_mode.get()))
        save_setting("start_mode", self.start_mode)
        # 保存调试模式
        self.is_test = self.is_test_var.get()
        save_setting("is_test", bool(self.is_test))
        # 识图频率
        self.search_frequency = float(self.entry_search_frequency.get())
        save_setting("search_frequency", self.search_frequency)
        # 跟随启动模式的设置
        self.save_start_mode_setting()
        # 打印时间
        self.log_print("已保存全部设置")

    def save_start_mode_setting(self):
        pool = str(self.start_mode)
        # sp/od检测全过是否暂停
        self.if_pause_when_all_check_passed = self.if_pause_when_all_passed_var.get()
        save_setting("if_pause_when_all_check_passed", self.if_pause_when_all_check_passed, setting_pool=pool)
        # 行动中发现缺sp/od,如何行动
        self.flag_when_lack_spod = self.selected_var_when_lack_spod.get()
        save_setting("flag_when_lack_spod", self.flag_when_lack_spod, setting_pool=pool)
        # 行动完了怪物还活着,如何行动
        self.flag_when_battle_list_empty = self.selected_var_when_battle_list_empty.get()
        save_setting("flag_when_battle_list_empty", self.flag_when_battle_list_empty, setting_pool=pool)
        # 大退次数
        self.re_enter_count = int(self.entry_re_enter_count.get())
        save_setting("re_enter_count", self.re_enter_count, setting_pool=pool)
        # 首轮大退时机
        self.re_enter_timing = float(self.entry_re_enter_timing.get())
        save_setting("re_enter_timing", self.re_enter_timing, setting_pool=pool)
        # 后续大退时机
        self.re_enter_timing_other = float(self.entry_re_enter_timing_other.get())
        save_setting("re_enter_timing_other", self.re_enter_timing_other, setting_pool=pool)
        # 梦幻螺旋道具使用限制 废墟票:生命石:预备生命力:生命力
        item_use_set = np.array(self.entry_item.get().split(":"), int)
        self.item_limit = item_use_set
        ruin_coupon_use_limit = int(item_use_set[0])
        vitality_stone_use_limit = int(item_use_set[1])
        reserve_vitality_use_limit = int(item_use_set[2])
        vitality_use_limit = int(item_use_set[3])
        save_setting("ruin_coupon_use_limit", ruin_coupon_use_limit, setting_pool=pool)
        save_setting("vitality_stone_use_limit", vitality_stone_use_limit, setting_pool=pool)
        save_setting("reserve_vitality_use_limit", reserve_vitality_use_limit, setting_pool=pool)
        save_setting("vitality_use_limit", vitality_use_limit, setting_pool=pool)
        # 重开层数
        self.re_enter_floor = int(self.selected_var_re_enter_floor.get())
        save_setting("re_enter_floor", self.re_enter_floor, setting_pool=pool)
        # 停止运行时机
        self.timing_to_stop = str(self.selected_var_timing_to_stop.get())
        save_setting("timing_to_stop", self.timing_to_stop, setting_pool=pool)
        # 退出迷宫时机
        self.timing_to_exit = str(self.selected_var_timing_to_exit.get())
        save_setting("timing_to_exit", self.timing_to_exit, setting_pool=pool)
        # 不可重复池
        self.non_repeatable_index_list = get_non_repeatable_index_list(self.vars_non_repeatable_index)
        save_setting("non_repeatable_index_list", self.non_repeatable_index_list, setting_pool=pool)

    def load_start_mode_setting(self):
        pool = str(self.start_mode)
        # 是否在sp全部通过后暂停
        self.if_pause_when_all_passed_var.set(
            load_setting("if_pause_when_all_check_passed", 0, setting_pool=pool))
        # sp/od不够时的行动
        self.flag_when_lack_spod = str(load_setting("flag_when_lack_spod", "empty over", setting_pool=pool))
        self.selected_var_when_lack_spod.set(self.flag_when_lack_spod)
        # 执行完列表敌人仍然没有死亡的操作
        self.flag_when_battle_list_empty = str(
            load_setting("flag_when_battle_list_empty", "auto full", setting_pool=pool))
        self.selected_var_when_battle_list_empty.set(self.flag_when_battle_list_empty)
        # 大退次数
        self.re_enter_count = load_setting("re_enter_count", 3, setting_pool=pool)
        update_entry(self.entry_re_enter_count, self.re_enter_count)
        # 首轮大退时机
        self.re_enter_timing = load_setting("re_enter_timing", 0.3, setting_pool=pool)
        update_entry(self.entry_re_enter_timing, self.re_enter_timing)
        # 后续大退时机
        self.re_enter_timing_other = load_setting("re_enter_timing_other", 0.9, setting_pool=pool)
        update_entry(self.entry_re_enter_timing_other, self.re_enter_timing_other)
        # 梦幻螺旋道具使用设置
        item_use_set_read = [load_setting("ruin_coupon_use_limit", 0, setting_pool=pool),
                             load_setting("vitality_stone_use_limit", 0, setting_pool=pool),
                             load_setting("reserve_vitality_use_limit", 0, setting_pool=pool),
                             load_setting("vitality_use_limit", 0, setting_pool=pool), ]
        item_use_set = (str(item_use_set_read[0]) + ":" + str(item_use_set_read[1]) + ":" +
                        str(item_use_set_read[2]) + ":" + str(item_use_set_read[3]))
        update_entry(self.entry_item, item_use_set)
        # 重开楼层
        self.re_enter_floor = int(load_setting("re_enter_floor", 51, setting_pool=pool))
        self.selected_var_re_enter_floor.set(str(self.re_enter_floor))
        # 停止运行时机
        self.timing_to_stop = str(load_setting("timing_to_stop", "无", setting_pool=pool))
        self.selected_var_timing_to_stop.set(self.timing_to_stop)
        # 退出迷宫时机
        self.timing_to_exit = str(load_setting("timing_to_exit", "开战时hp=0", setting_pool=pool))
        self.selected_var_timing_to_exit.set(self.timing_to_exit)
        # 不可重复池
        self.non_repeatable_index_list = load_setting("non_repeatable_index_list", [], setting_pool=pool)
        init_checkboxes(self.vars_non_repeatable_index, self.non_repeatable_index_list)

    def set_start_mode(self, event):
        self.start_mode = int(self.combo_start_mode_values.index(self.selected_var_start_mode.get()))
        self.load_start_mode_setting()
        return 0

    def initialize(self):
        """初始化时,打印sp_check.txt和start_mode.txt中的全部内容到对应文本框中"""
        # 默认战斗方案"0.txt"的战斗列表
        update_entry(self.entry_battle_list_edite, "0")
        path_0 = os.path.join(root_path, "battle_presets", "0.txt")
        load_txt_content_into_text(self.text_battle_list_edite, path_0)

        # start_mode
        self.start_mode = int(load_setting("start_mode", 0))
        self.selected_var_start_mode.set(self.combo_start_mode_values[self.start_mode])
        # 调试模式
        self.is_test = load_setting("is_test", False)
        self.is_test_var.set(self.is_test)
        # 识图频率
        self.search_frequency = load_setting("search_frequency", 0.5)
        update_entry(self.entry_search_frequency, self.search_frequency)
        # 根据启动模式加载
        self.load_start_mode_setting()
        # 提示文本
        test_log_write("initialized")

    def creat_convenient_component(
            self,
            raw_range,
            button_text: str,
            file_name: str = None):
        """
        批量安放战斗列表快捷选择按钮
        :param raw_range: 按钮范围[左上角x,左上角y,右下角x,右下角y]
        :param button_text: 按钮文本
        :param file_name: 战斗预设对应的txt文件名称
        """
        def cb_press():
            # 根据entry_battle_list_edite中的文件名保存text_battle_list_edite中的内容
            file_name_prev = self.entry_battle_list_edite.get()
            if file_name_prev in ["editable_note", "visionary_spiral_set"]:  # 自定义提示文本,梦幻螺旋设置
                path_set = os.path.join(root_path, "battle_presets", file_name_prev + ".txt")
                save_text_content_into_txt(self.text_battle_list_edite, path_set)
            else:
                path_battle_list = os.path.join(root_path, "battle_presets", file_name_prev + ".txt")
                save_text_content_into_txt(self.text_battle_list_edite, path_battle_list)

            self.parent_battle_list_name = str(file_name)
            update_entry(self.entry_battle_list_edite, file_name)
            self.print_presets()
        cb = Button(self.master, text=button_text, command=cb_press)
        default_place(cb, raw_range)

    def open_corresponding_checklist(
            self,
            raw_range,
            button_text: str,
            list_type: str = "sp"):

        def cb_press():
            file_name = str(self.parent_battle_list_name + "_" + list_type + "_check")
            update_entry(self.entry_battle_list_edite, file_name)
            self.print_presets()

        cb = Button(self.master, text=button_text, command=cb_press)
        default_place(cb, raw_range)

    # 其他模式功能区
    def shot_enemy_label(self, range_0):
        """截图敌人名字列表"""
        def save_label():
            save_enemy_label()
            self.log_print("截图成功,请到resource/enemy_label-battle_preset中查看标签并重命名,系统在模式5下识别到该敌人标签后,"
                           "会执行battle_presets中文件‘标签名.txt’内的预设方案,若没有对应预设文件,则执行0.txt文件的方案")
        screenshot_button = Button(self.master, text="截图\n敌人标签", command=save_label)
        default_place(screenshot_button, range_0)

    def sp_check_test(self, range_0):
        """sp检查测试"""
        def check_test():
            if handle := hbr_get_handle():
                awaken_hbr_window(handle)
                for order in range(1, 7):
                    self.log_print("从左到右第" + str(order) + "位角色的sp为" + str(get_sp_through_initial_position(order)))
                self.log_print("od:" + str(get_od_percentage()) + "%")
            else:
                self.log_print("没有找到hbr的steam窗口")
        sp_check_test_button = Button(self.master, text="测试sp\nod识别", command=check_test)
        default_place(sp_check_test_button, range_0)

    # 读取文件和初始化
    def print_presets(self, print_type: str = None):
        """打开txt文件并在text_battle_list_edite中打印其内容"""
        file_name = self.entry_battle_list_edite.get()
        if print_type is None:  # 默认
            file_path = os.path.join(root_path, "battle_presets", file_name + ".txt")
            if os.path.exists(file_path):
                load_txt_content_into_text(self.text_battle_list_edite, file_path)
            else:
                self.text_battle_list_edite.delete(1.0, END)
                self.log_print("暂无对应预设\n如要创建新预设,可直接在文本框内编辑并按'保存设定'按钮")
        else:
            self.log_print("打印指令有误")

    def update_un_executed_data(self, list1=None, list2=None, int3=0):
        self.un_executed_battle_list_all_teams = list1
        self.un_executed_inherited_order_of_stations = list2
        self.un_executed_inherited_turn = int(int3)

    def update_run_tip(self):
        self.log_print("程序开始运行")
        if self.sp_check_list:
            self.log_print("本次运行sp检查列表为:" + str(self.sp_check_list) + ".具体检查内容为:")
            for i in range(len(self.sp_check_list)):
                self.log_print("第" + str(self.sp_check_list[i][0]) +
                               "动时,进场编队中从左到右第" + str(self.sp_check_list[i][1])
                               + "个角色的sp是否为" + str(self.sp_check_list[i][2]) + ".")
        if self.od_check_list:
            self.log_print("本次运行od检查列表为:" + str(self.od_check_list) + ".具体检查内容为:")
            for i in range(len(self.od_check_list)):
                self.log_print("第" + str(self.od_check_list[i][0]) +
                               "动时,od是否大于等于" + str(self.od_check_list[i][1]) + "%.")

        if self.if_pause_when_all_check_passed:
            self.log_print("本次运行通过所有sp检查后暂停")
        if self.start_mode == 0:
            self.log_print("运行一般模式")
        elif self.start_mode == 1:
            self.log_print("运行梦幻螺旋模式,务必按说明文档内容编辑好识图模版和对应战斗方案")
            if self.item_limit[3] == -1:
                self.log_print("结束本次出击后,本次运行仍需使用的道具上限为:全部生命力," +
                               str(self.item_limit[0]) + "废墟票," +
                               str(self.item_limit[1]) + "生命石," +
                               str(self.item_limit[2]) + "预备生命力.")
            else:
                self.log_print("结束本次出击后,本次运行仍需使用的道具上限为:" + str(self.item_limit[3]) + "生命力," +
                               str(self.item_limit[0]) + "废墟票," +
                               str(self.item_limit[1]) + "生命石," +
                               str(self.item_limit[2]) + "预备生命力.")
        elif self.start_mode == 2:
            self.log_print("运行无限钟楼循环")
        else:
            print("模式错误")

    def press_run_button(self):
        """默认运行按钮按下"""
        global_data.refresh_log()
        self.save_all_presets()
        self.update_run_tip()
        self.refresh_visionary_spiral_set()
        self.item_used = [0, 0, 0, 0]  # [废墟票已使用次数，生命石已使用次数，预备生命力已使用次数，生命力已使用次数]
        threading.Thread(target=self.run_thread_main).start()

    def press_continue_button(self):
        """继续运行"""
        self.save_all_presets()
        self.update_run_tip()
        if self.un_executed_battle_list_all_teams:  # 有暂停前残留列表继续执行
            self.battle_list_all_teams = self.un_executed_battle_list_all_teams
            self.inherited_order_of_stations = self.un_executed_inherited_order_of_stations
            self.inherited_turn = int(self.un_executed_inherited_turn)
            threading.Thread(target=self.run_thread_main).start()
        else:
            self.log_print("没有暂停前的数据")

    def run_thread_main(self):
        """运行或暂停按钮按下的统一线程函数"""
        if handle := hbr_get_handle():
            self.hbr_handle = handle
            awaken_hbr_window(handle)
            self.run_thread_flag: bool = True
            self.update_un_executed_data()  # 线程启动后清空之前的暂停残留

            if self.start_mode == 0:
                result = self.main_normal()
            elif self.start_mode == 1:
                result = self.main_visionary_spiral_auto()
            else:
                self.log_print("模式不正确")
                result = False

            if result is True:
                self.log_print("正常完成本轮运行")
            elif result == "pause":
                self.log_print("程序暂停,按'继续运行'按钮结束暂停")
            elif result == "stop":
                self.log_print("程序已停止")
            elif result in global_data.global_battle_end_flag_list_default:
                self.log_print("识别到战斗正常结束")
            else:
                self.log_print("程序错误结束")
        else:
            self.log_print("没有找到hbr的steam窗口")

    def main_normal(self):
        """普通模式函数"""
        sleep(self.search_frequency)
        battle_list_name = str(self.entry_battle_list_edite.get())
        self.battle_list_all_teams = output_battle_list(battle_list_name)
        test_log_write("已加载方案:" + battle_list_name)
        test_log_write(str(self.battle_list_all_teams))

        if get_start_flag() not in global_data.global_action_flag_list_default:
            self.log_print("未检测到可进行战斗")
            return False

        result_battle = self.main_battle(
            flag_function=get_start_flag,
            sleep_action_function=None)

        return result_battle

    def main_bell_tower(self):
        """钟楼模式函数"""
        sleep(self.search_frequency)
        battle_list_name = str(self.entry_battle_list_edite.get())
        self.battle_list_all_teams = output_battle_list(battle_list_name)
        test_log_write("已加载方案:" + battle_list_name)
        test_log_write(str(self.battle_list_all_teams))

        if get_start_flag() not in global_data.global_action_flag_list_default:
            self.log_print("未检测到可进行战斗")
            return False

        result_battle = self.main_battle(
            flag_function=get_start_flag,
            sleep_action_function=None)

        return result_battle

    def main_visionary_spiral_auto(self):
        """梦幻螺旋线程函数"""

        battle_end_flag_list_visionary_spiral = [  # 梦幻螺旋特殊结算,不含battle_result,否则会在体力为空时卡在战斗结算界面
            "energy_empty", "crystal_settlement", "rest", "fork", "on_the_way", "card",
        ]

        # 开局大退,可以跳过第一层,增大进入60层可能,先sleep1s等窗口被拉到前台
        sleep(1)
        if rcg_attack_visionary_spiral():
            self.log_print(
                "检测到迷宫出击界面的'出击'按钮,已准备坐飞机时自动大退,本轮大退" + str(self.re_enter_count) + "次,准备进行首次大退"
            )
            re_enter_result = re_enter_hbr_when_enter_visionary_spiral(
                re_enter_count=self.re_enter_count,
                re_enter_timing=self.re_enter_timing,
                re_enter_timing_other=self.re_enter_timing_other,
                is_test=self.is_test,
                if_click_attack=True)
            test_log_write("re enter result:" + str(re_enter_result))
            if re_enter_result is True:
                self.log_print("大退重进成功")
            elif re_enter_result is False:
                self.log_print("大退重进超时,可能发生了识图错误,请检查程序情况")
            self.hbr_handle = hbr_get_handle()  # 大退后重置了句柄
        else:
            self.log_print(
                "未检测到迷宫出击界面的'出击'按钮,认为已经进入迷宫,若错误识别,请不要将鼠标放在'出击'按钮上,停止程序并重新启动")

        prev_auto_flag: bool = True  # 上一场战斗是否可能开启了auto,但后续未关闭
        battle_count_normal_enemy: int = 0  # 遭遇小怪数量
        boss_flag: bool = False  # 下一场战斗是否为boss
        boss_count: int = 1  # 遭遇boss数量

        self.battle_count_energy_empty: int = 0

        while True:
            flag = visionary_spiral_get_flag()
            if not self.thread_flag_function():
                # 线程停止
                return "stop"

            elif flag is True:
                # 进入战斗
                test_log_write("battle start")
                if prev_auto_flag is True:
                    self.log_print("程序已自动关闭auto战斗(若此前开启)")
                    prev_auto_flag = False  # 进入战斗识别到可以按start action说明之前auto已经关了,此后不再识别
                sleep(self.search_frequency)
                hp_percentage = rcg_hp()
                if hp_percentage not in [0, 100]:
                    self.log_print("hp=" + str(hp_percentage))
                if hp_percentage == 0:
                    self.log_print("开战时hp=0,结束战斗后立刻退出")
                    self.energy_empty_flag = True
                    self.battle_count_energy_empty = 4  # 认为已经打了4把
                elif self.timing_to_exit == "开战时hp<=20":
                    if hp_percentage <= 20:
                        self.log_print("hp<=20,结束战斗后立刻退出")
                        self.energy_empty_flag = True
                        self.battle_count_energy_empty = 4  # 认为已经打了4把
                elif self.timing_to_exit == "开战时hp<=40":
                    if hp_percentage <= 40:
                        self.log_print("hp<=40,结束战斗后立刻退出")
                        self.energy_empty_flag = True
                        self.battle_count_energy_empty = 4  # 认为已经打了4把
                elif self.timing_to_exit == "开战时hp<=60":
                    if hp_percentage <= 60:
                        self.log_print("hp<=60,结束战斗后立刻退出")
                        self.energy_empty_flag = True
                        self.battle_count_energy_empty = 4  # 认为已经打了4把
                elif self.timing_to_exit == "开战时hp<=80":
                    if hp_percentage <= 80:
                        self.log_print("hp<=80,结束战斗后立刻退出")
                        self.energy_empty_flag = True
                        self.battle_count_energy_empty = 4  # 认为已经打了4把

                # boss还是小怪,加载战斗列表
                if boss_flag:
                    self.log_print("遭遇boss" + str(boss_count))
                    battle_preset_name = "visionary_spiral_boss" + str(boss_count)
                    self.battle_list_all_teams = output_battle_list(battle_preset_name)
                    test_log_write(str(battle_preset_name) + ":" + str(self.battle_list_all_teams))
                else:
                    if battle_count_normal_enemy == 0:
                        test_log_write("enemy 0")

                        self.battle_list_all_teams = output_battle_list("visionary_spiral_0")
                        test_log_write("已加载方案 visionary_spiral_0")
                        test_log_write(str(self.battle_list_all_teams))
                    else:
                        test_log_write("enemy " + str(battle_count_normal_enemy))

                        battle_list_index = ((battle_count_normal_enemy - 1) % 3) + 1
                        battle_preset_name = "visionary_spiral_" + str(battle_list_index)
                        self.battle_list_all_teams = output_battle_list(battle_preset_name)
                        test_log_write("已加载方案 visionary_spiral_" + str(battle_list_index))
                        test_log_write(str(self.battle_list_all_teams))

                # 根据加载的战斗列表战斗
                result_battle = self.main_battle(
                    flag_function=visionary_spiral_get_flag,
                    battle_end_flag_list=battle_end_flag_list_visionary_spiral,
                    sleep_action_function=self.visionary_spiral_skip)
                test_log_write("battle result:" + str(result_battle))
                if result_battle in ["stop", "timeout", "re-enter"]:
                    return result_battle
                sleep(self.search_frequency)

                # 战斗结束, 结算
                if boss_flag:  # boss回能量,不扣血
                    self.log_print("战胜boss" + str(boss_count))
                    boss_flag = False
                    boss_count += 1
                else:
                    battle_count_normal_enemy += 1
                    self.log_print("战胜小怪数量:" + str(battle_count_normal_enemy))
                    if self.energy_empty_flag:
                        self.battle_count_energy_empty += 1

            elif flag == "card":
                # 识别到选卡界面,开始选卡
                sleep(2)
                if not visionary_spiral_get_flag() == "card":
                    sleep(self.search_frequency)
                    continue
                test_log_write("card pool prev:" + str([self.card_pool_active] + [self.card_pool_storage]))
                result_card = visionary_spiral_card_use(
                    handle_=self.hbr_handle,
                    card_pool_active=self.card_pool_active,
                    card_pool_storage=self.card_pool_storage,
                    non_repeatable_index_list=self.non_repeatable_index_list,
                    is_test=self.is_test)
                if result_card == "stop":
                    return "stop"
                test_log_write("card use result:" + str(result_card))
                test_log_write("card pool now:" + str([self.card_pool_active] + [self.card_pool_storage]))
                sleep(2)

            elif self.battle_count_energy_empty >= 5:
                # 打完五把,在开auto继续前迅速退出防败北惩罚
                result_exit = self.exit_visionary_spiral()
                test_log_write("exit result:" + str(result_exit))
                sleep(5)
                # 判断是否还有道具需要使用,若没有,结束线程函数返回True
                re_enter_flag = False
                if self.item_limit[3] == -1:
                    self.log_print("仍使用一次全部生命力")
                    re_enter_flag = True
                if self.item_limit[0] > self.item_used[0]:
                    self.log_print(str(self.item_limit[0] - self.item_used[0]) + "废墟票可使用")
                    re_enter_flag = True
                if self.item_limit[2] > self.item_used[2]:
                    self.log_print(str(self.item_limit[2] - self.item_used[2]) + "预备生命力可使用")
                    re_enter_flag = True
                if self.item_limit[1] > self.item_used[1]:
                    self.log_print(str(self.item_limit[1] - self.item_used[1]) + "生命石可使用")
                    re_enter_flag = True
                if re_enter_flag is False:
                    self.log_print("已使用完全部道具,程序停止")
                    return True
                # 进入到选择队伍等待出击的界面函数
                self.log_print("将选择进入" + str(self.re_enter_floor) + "层")
                self.enter_visionary_spiral(re_enter_floor=self.re_enter_floor)
                while not rcg_attack_visionary_spiral():
                    if self.thread_flag_function() is False:
                        return "stop"
                    sleep(1)
                # 重新进迷宫并大退
                re_enter_result = re_enter_hbr_when_enter_visionary_spiral(
                    re_enter_count=self.re_enter_count,
                    re_enter_timing=self.re_enter_timing,
                    re_enter_timing_other=self.re_enter_timing_other,
                    is_test=self.is_test,
                    if_click_attack=True)
                if re_enter_result == "stop":
                    return "stop"
                test_log_write("re enter result:" + str(re_enter_result))
                self.hbr_handle = hbr_get_handle()  # 大退后重置了句柄
                # 进入新一把,刷新参数
                self.refresh_visionary_spiral_set()
                battle_count_normal_enemy = 0
                boss_flag: bool = False
                boss_count: int = 1

                self.energy_empty_flag = False
                self.battle_count_energy_empty = 0

            elif flag == "on_the_way":
                # 识别到道中,如果没有开auto normal或由于误触停止,继续开auto normal
                sleep(self.search_frequency)
                if self.thread_flag_function() is False:
                    return "stop"
                result_on_the_way = visionary_spiral_auto_normal(self.hbr_handle)
                if result_on_the_way:
                    test_log_write("open auto normal")
                sleep(self.search_frequency)

            elif flag == "fork":
                # 遇到岔路
                test_log_write("fork")
                sleep(self.search_frequency)
                press_key_list(["w"] * (int(self.fork_flag) + 1) + ["Enter"])
                test_log_write("fork choose:" + str(self.fork_flag))
                sleep(5)

            elif flag == "rest":
                # 遇到休息点
                test_log_write("rest")
                # 遇到boss是否停止
                if self.timing_to_stop == "无0池卡遇boss1":
                    if self.if_no_0_pool_card() is True and boss_count >= 1:
                        self.log_print(self.timing_to_stop + ",停止")
                        return "stop"
                if self.timing_to_stop == "无0池卡遇boss2":
                    if self.if_no_0_pool_card() is True and boss_count >= 2:
                        self.log_print(self.timing_to_stop + ",停止")
                        return "stop"
                if self.timing_to_stop == "无0池卡遇boss3":
                    if self.if_no_0_pool_card() is True and boss_count >= 3:
                        self.log_print(self.timing_to_stop + ",停止")
                        return "stop"
                if self.timing_to_stop == "遇boss1":
                    if boss_count >= 1:
                        self.log_print(self.timing_to_stop + ",停止")
                        return "stop"
                if self.timing_to_stop == "遇boss2":
                    if boss_count >= 2:
                        self.log_print(self.timing_to_stop + ",停止")
                        return "stop"
                if self.timing_to_stop == "遇boss3":
                    if boss_count >= 3:
                        self.log_print(self.timing_to_stop + ",停止")
                        return "stop"
                sleep(self.search_frequency)
                # 选energy+5
                self.left_click(click_point["rest"][int(self.rest_flag)])
                test_log_write("rest choose:" + str(int(self.rest_flag)))
                sleep(5)
                boss_flag = True  # 休息后下一把是boss

            elif flag == "crystal_settlement":  # 可能是体力已清空
                sleep(2)
                if visionary_spiral_get_flag() == "crystal_settlement":  # 停在有色结晶结算界面,大概率是energy空了
                    press_key_list(["Esc"])
                    sleep(2)
                else:
                    sleep(self.search_frequency)

            elif flag == "energy_empty":  # 体力已清空,打5把退
                self.log_print("体力为空")  # 若在54层体力就归零,55f打完boss后体力还会归零一次
                sleep(self.search_frequency)
                press_key_list(["Enter"])
                self.energy_empty_flag = True
                if self.timing_to_exit == "体力为空后":
                    self.log_print("体力为空,根据设置立刻退出")
                    self.energy_empty_flag = True
                    self.battle_count_energy_empty = 4  # 认为已经打了4把
                else:
                    self.log_print("本轮退出策略为:若上一场战斗" + self.timing_to_exit + ",立即退出")

                sleep(2)

            elif flag == "map":
                self.log_print("检测到打开地图,地图打开时,认为下一次地图移动为传送点传送,而非进入下一层")
                if_close_map_or_complete_teleportation_visionary_spiral()
                self.log_print("已关闭地图,恢复换层检测")

            elif flag == "switch_floor":
                self.floor += 1
                self.room = 1
                # self.log_print("floor:" + str(self.floor) + ",room:" + str(self.room))
                sleep(self.search_frequency)
                while True:
                    flag = visionary_spiral_get_flag()
                    if flag == "switch_floor":
                        sleep(self.search_frequency)
                    else:
                        break

            elif flag == "switch_room":
                sleep(self.search_frequency)
                self.room += 1
                self.log_print("floor:" + str(self.floor) + ",room:" + str(self.room))
                while True:
                    flag = visionary_spiral_get_flag()
                    if flag == "switch_room":
                        sleep(self.search_frequency)
                    else:
                        break

            elif prev_auto_flag is True:  # 此前开了auto,先自动关掉
                result_turn_off_auto = turn_off_auto_visionary_spiral()
                if not result_turn_off_auto:  # 成功关掉了
                    sleep(0.3)

            else:
                sleep(self.search_frequency)

    def if_no_0_pool_card(self):
        for i in range(len(self.card_pool_active)):
            if self.card_pool_active[i]:
                if self.card_pool_active[i][0] == 0:
                    return False
        return True

    def main_battle(
            self,
            flag_function: Callable[[], bool | str | None],
            # 下面的参数一般都可以空着,给默认值
            action_flag_list: list = None,
            battle_end_flag_list: list = None,
            sleep_action_function: Callable = None
    ):
        """
        所有模式的主战斗函数
        :param flag_function: 各个模式给出当前状态的函数
        :param action_flag_list: 各个模式标识可以行动的flag(由flag_function返回)
        :param battle_end_flag_list: 各个模式标识战斗结束的flag(由flag_function返回)
        :param sleep_action_function: 各个模式在等待时,需要执行的操作函数(如skip剧情,点地板跳过energy empty后的结算)
        :return: 战斗结果,battle_end_flag_list中的flag/stop/timeout
        """
        if action_flag_list is None:
            action_flag_list = global_data.global_action_flag_list_default

        if battle_end_flag_list is None:
            # 默认加载标志战斗结束的flag列表
            battle_end_flag_list = global_data.global_battle_end_flag_list_default

        self.order_of_stations_all_teams = [[1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6]]

        if not (flag_function() in action_flag_list):
            self.order_of_stations_all_teams = None
            self.battle_list_all_teams = None
            return "not_in_battle"

        # 开始战斗,开启auto后,站位会乱,故开启auto后便不关闭
        if_auto = False
        turn: int = 1  # 实际turn+额外回合+骑兵小按钮发动次数......

        while True:

            if self.thread_flag_function() is False:
                self.order_of_stations_all_teams = None
                self.battle_list_all_teams = None
                return "stop"
            elif not self.battle_list_all_teams[0]:
                # 为空,没有行动,是否开auto
                if self.flag_when_battle_list_empty in ["stop", "re-enter"]:
                    self.log_print("battle list已执行完,敌人未死亡,执行" + self.flag_when_battle_list_empty)
                    self.order_of_stations_all_teams = None
                    self.battle_list_all_teams = None
                    return self.flag_when_battle_list_empty
                elif self.flag_when_battle_list_empty in ["empty over", "auto normal", "auto full"]:
                    self.log_print("battle list已执行完,敌人未死亡,执行" + self.flag_when_battle_list_empty + "直至结束战斗")
                    if_auto = True
                else:
                    self.log_print("执行完列表后的操作选项错误")
                    self.order_of_stations_all_teams = None
                    self.battle_list_all_teams = None
                    return "stop"
            # elif self.battle_list_all_teams[0]:
                # 判断这动是否有行动
                # test_log_write("1队下一次行动/当前站位:" + str(self.battle_list_all_teams[0][0]) + str(
                    # self.order_of_stations_all_teams[0]))
            # 处理本动sp/od检查列表(待添加)

            if if_auto is True:  # 战斗列表剩余为空开auto,开启zuto后,站位被打乱,无法恢复正常战斗
                result_auto = auto_one_turn(
                    # ["stop", "empty over", "auto normal", "auto full", "re-enter"]
                    auto_flag=self.flag_when_battle_list_empty,
                    handle=self.hbr_handle,
                    flag_function=flag_function,
                    thread_flag_function=self.thread_flag_function,
                    battle_end_flag_list=battle_end_flag_list,
                    action_flag_list=action_flag_list,
                    sleep_action_function=sleep_action_function,
                    search_frequency=self.search_frequency,
                    time_limit=90)
                test_log_write("result_auto:" + str(result_auto))
                if result_auto in ["stop", "timeout"]:  # True/"stop"/"timeout"
                    # 超时或停止
                    self.order_of_stations_all_teams = None
                    self.battle_list_all_teams = None
                    return result_auto
                elif result_auto in battle_end_flag_list:
                    # auto实现结束战斗
                    self.log_print("通过:" + self.flag_when_battle_list_empty + "结束战斗")
                    self.order_of_stations_all_teams = None
                    self.battle_list_all_teams = None
                    return result_auto
                turn += 1
                continue

            result_action_once = main_action_in_battle_one_turn(
                handle=self.hbr_handle,
                battle_list_all_teams=self.battle_list_all_teams,
                order_of_stations_all_teams=self.order_of_stations_all_teams,
                flag_function=flag_function,  # 梦幻螺旋flag函数
                thread_flag_function=self.thread_flag_function,
                battle_end_flag_list=battle_end_flag_list,

                od_percentage_limit=None,
                sp_check_list_this_turn=None,

                action_flag_list=action_flag_list,
                sleep_action_function=sleep_action_function,
                if_sleep_until_next_turn=True,
                search_frequency=self.search_frequency,
                time_limit=90)

            test_log_write("result_action:" + str(result_action_once))
            # True/"lack_od"/"can_not_rcg_od"/"lack_sp"/"timeout"/"stop"/battle_end_flag_list返回

            if result_action_once is True:
                # 正确执行完毕,删掉这一动
                del self.battle_list_all_teams[0][0]
                turn += 1
            elif result_action_once == "switch_team":
                # 换队不计一动
                test_log_write("switch_team")
                continue
            elif result_action_once in ["lack_sp", "lack_od", "can_not_rcg_od"]:
                # 缺sp/od或无法正确识别
                self.log_print("检测到错误:" + result_action_once)
                if result_action_once == "lack_sp":
                    self.log_print("请确认角色是否带了3个以上的主动技能,携带的主动技能过少,会造成技能位置不同,可用性识别失败")
                if self.flag_when_lack_spod in ["empty over", "auto normal", "auto full"]:
                    self.log_print("执行:" + self.flag_when_lack_spod)
                    result_auto = auto_one_turn(
                        # ["stop", "empty over", "auto normal", "auto full", "re-enter"]
                        auto_flag=self.flag_when_lack_spod,
                        handle=self.hbr_handle,
                        flag_function=flag_function,
                        thread_flag_function=self.thread_flag_function,
                        battle_end_flag_list=battle_end_flag_list,
                        action_flag_list=action_flag_list,
                        sleep_action_function=sleep_action_function,
                        search_frequency=self.search_frequency,
                        time_limit=90)
                    test_log_write("result_auto:" + str(result_auto))
                    if result_auto in ["stop", "timeout"]:  # True/"stop"/"timeout"/battle_end_flag_list
                        # 超时或停止
                        self.order_of_stations_all_teams = None
                        self.battle_list_all_teams = None
                        return result_auto
                    elif result_auto in battle_end_flag_list:
                        # auto实现结束战斗
                        self.log_print("通过:" + self.flag_when_lack_spod + "结束战斗")
                        self.order_of_stations_all_teams = None
                        self.battle_list_all_teams = None
                        return result_auto
                    if self.flag_when_lack_spod in ["auto normal", "auto full"]:
                        # 开启auto后,站位会乱,故开启auto后便不关闭
                        self.log_print("sp/od不足或错误识别,执行" + self.flag_when_battle_list_empty + "直至结束战斗")
                        if_auto = True
                        turn += 1
                    else:  # "empty over"
                        # empty over等待sp/od够用,暂停turn的变化
                        self.log_print("sp/od不足或未能识别,普攻空过等待,直至sp/od足够/可正确识别")
                    continue

                elif self.flag_when_lack_spod in ["stop", "re-enter"]:
                    self.log_print("sp/od不足或错误识别,执行" + self.flag_when_lack_spod)
                    self.order_of_stations_all_teams = None
                    self.battle_list_all_teams = None
                    return self.flag_when_lack_spod

                else:
                    self.log_print("缺少sp/od时的选项错误")
                    self.order_of_stations_all_teams = None
                    self.battle_list_all_teams = None
                    return "stop"

            else:  # "timeout"/"stop"/battle_end_flag_list
                self.order_of_stations_all_teams = None
                self.battle_list_all_teams = None
                return result_action_once

    def visionary_spiral_skip(self):
        # 用于在梦幻螺旋模式下,不管体力有无用尽,点击空白处跳过各类结算
        self.left_click(click_point["empty_position_visionary_spiral"])
        sleep(0.1)
        self.left_click(click_point["empty_position_visionary_spiral"])

    # 退出、进入战斗部分
    def img_rcg_action(self,
                       img_target_list: list,
                       alternative_keyboard_action: list = None,
                       handle=None,
                       img_resource_sub_file_name: str = None,
                       search_sleep_time: float = 0.3,
                       wait_new_window_time: float = 1.4,
                       press_sleep_time: float = 0.4,
                       time_limit: int = 105,
                       match_tolerance: float = 0.95) -> bool:
        """
        已增加自动退深夜的每日奖励领取环节
        战斗外默认识图操作函数,用于通过键盘鼠标混合输入进行识图点击或识图键盘操作,如进入打分/钟楼/异时层
        :param img_target_list: 1D list, 需要识别的img文件名列表
        :param alternative_keyboard_action: 2D list,识图对应的按键,每一张图对应一个1D list,1D list为空采用鼠标点击
        :param handle: 采用鼠标点击时输入的句柄,如果没有,按屏幕绝对坐标点击, hbr窗口必须有句柄才能点的动
        :param img_resource_sub_file_name: 图片位于resource的哪个子文件夹下
        :param search_sleep_time: 识图等待时间
        :param wait_new_window_time: 识图成功,操作完毕后等待新的窗口弹出的时间
        :param press_sleep_time: 按键列表alternative_keyboard_action逐个按下的时间间隔
        :param time_limit: 识图过程允许的最长时间,单位s,超时自动退出
        :param match_tolerance: 识图过程允许的最长时间,单位s,超时自动退出
        :return: True/False代表是否执行正确
        """
        if button_number := len(img_target_list):
            if img_resource_sub_file_name:  # 如果图片位于resource的子文件夹下
                for num in range(len(img_target_list)):
                    img_target_list[num] = os.path.join(img_resource_sub_file_name, img_target_list[num])
            if not alternative_keyboard_action:
                alternative_keyboard_action = [[]] * len(img_target_list)
            t0 = time.time()
            while not default_recognition(img_target_list[button_number - 1], match_tolerance=match_tolerance):
                if not self.thread_flag_function():  # 线程退出点
                    return True
                elif time.time() - t0 > time_limit:  # 超时,可能是断网之类或者跳了其他窗口导致找不到进入关卡的按钮
                    if rcg_daily_rewards_and_exit():  # 有可能是每天凌晨一次的奖励结算界面弹出
                        sleep(search_sleep_time)
                        t0 = time.time()  # 重新设定超时时限
                    else:
                        return False  # 确实已超时
                else:
                    sleep(search_sleep_time)
                for j in range(button_number - 1):
                    if point_j := default_recognition(img_target_list[j], match_tolerance=match_tolerance):
                        if alternative_keyboard_action[j]:  # 设置了对应按键
                            press_key_list(alternative_keyboard_action[j], press_sleep_time)
                        else:  # 未设置对应按键就鼠标点
                            sleep(press_sleep_time)  # 识到图了不等于你马上能点
                            hbr_left_click(handle, point_j)
                        sleep(wait_new_window_time)  # 等待窗口跳转
                    else:
                        sleep(search_sleep_time)
            while point_last := default_recognition(img_target_list[button_number - 1],
                                                    match_tolerance=match_tolerance):
                if not self.thread_flag_function():  # 线程退出点
                    return True
                elif alternative_keyboard_action[button_number - 1]:
                    press_key_list(alternative_keyboard_action[button_number - 1], press_sleep_time)
                else:
                    sleep(press_sleep_time)  # 识到图了不等于你马上能点
                    hbr_left_click(handle, point_last)
            return True
        else:
            return False

    def enter_bell_tower(self) -> bool:
        """进钟楼,
        ["exclamation_tip", "fight_bell_tower", "attack"]为识别的png图像名字
        [["f"], ["Enter"], ["s", "Enter", "w"]]为对应执行的操作,子列表为空[]则为鼠标点击
        img_resource_sub_file_name="enter_battle"为检索resource子文件夹enter_battle中的模版
        search_sleep_time=self.recognize_button_circle控制检索时间间隔
        ["s", "Enter", "w"]中最后的"w"是为了防止前面的"Enter"没按下去"""
        return self.img_rcg_action(["exclamation_tip", "fight_bell_tower", "attack"],
                                   [["f"], ["Enter"], ["s", "Enter", "w"]],
                                   self.hbr_handle, img_resource_sub_file_name="enter_battle",
                                   search_sleep_time=self.search_frequency)

    def use_item(self) -> bool:
        """
        优先级：生命力，废墟票，预备生命力，生命石
        self.item_limit = [废墟票使用限制，生命石使用限制，预备生命力使用限制，生命力使用限制]
        self.item_used = [废墟票已使用次数，生命石已使用次数，预备生命力已使用次数，生命力已使用次数]
        :return:
        """
        if self.item_limit[0] > self.item_used[0]:
            self.item_used[0] += 5
            self.log_print("已使用5废墟票,可使用/已使用道具为:" + str(self.item_limit) + str(self.item_used))
            return self.img_rcg_action(["ruin_coupon", "ruin_coupon_1", "usage_count_1"],
                                       [[], ["Enter"], ["p", "Enter"]],
                                       self.hbr_handle, img_resource_sub_file_name="enter_battle",
                                       search_sleep_time=self.search_frequency, match_tolerance=0.99)
        elif self.item_limit[2] > self.item_used[2]:
            self.item_used[2] += 5
            self.log_print("已使用5预备生命力,可使用/已使用道具为:" + str(self.item_limit) + str(self.item_used))
            return self.img_rcg_action(["reserve_vitality", "reserve_vitality_1", "usage_count_1"],
                                       [[], ["Enter"], ["p", "Enter"]],
                                       self.hbr_handle, img_resource_sub_file_name="enter_battle",
                                       search_sleep_time=self.search_frequency, match_tolerance=0.99)
        elif self.item_limit[1] > self.item_used[1]:
            self.item_used[1] += 5
            self.log_print("已使用5生命石,可使用/已使用道具为:" + str(self.item_limit) + str(self.item_used))
            return self.img_rcg_action(["vitality_stone", "vitality_stone_1", "usage_count_1"],
                                       [[], ["Enter"], ["p", "Enter"]],
                                       self.hbr_handle, img_resource_sub_file_name="enter_battle",
                                       search_sleep_time=self.search_frequency, match_tolerance=0.99)
        # 运行完以上内容,再自动使用全部生长出来生命力
        elif self.item_limit[3] == -1:
            if default_recognition(image_name=os.path.join("enter_battle", "vitality_1"), match_tolerance=0.99):
                self.item_limit[3] = 0
                if self.img_rcg_action(["ok_visionary_spiral", "usage_count_1"],
                                       [["Enter"], ["p", "Enter"]],
                                       self.hbr_handle, img_resource_sub_file_name="enter_battle",
                                       search_sleep_time=self.search_frequency, match_tolerance=0.99):
                    self.log_print("已使用全部生命力,可使用/已使用道具为:" + str(self.item_limit) + str(self.item_used))
                    return True
                else:
                    self.log_print("已无可使用的生命石和其他道具,程序停止")
                    return False

        else:
            self.log_print("已无可使用的道具,程序停止")
            return False

    def enter_visionary_spiral(self, re_enter_floor: int = 51) -> bool:
        """进梦幻螺旋,["Enter","f"]防跳奖励弹窗界面,
        ["s", "Enter", "w"]中最后的"w"是为了防止前面的"Enter"没按下去"""
        if str(re_enter_floor) not in self.combo_re_enter_floor_values:
            self.log_print("进入层数错误!")
            return False
        if default_recognition("colored_crystals"):
            return True

        if re_enter_floor < 51:
            a_count = int((51 - re_enter_floor) / 5) - 1
            press_key_list(["a"] * a_count)
            img_list = [str(re_enter_floor) + "F", "challenge_visionary_spiral"]
            action_list = [[], []]
        else:  # 默认51层
            img_list = ["main_visionary_spiral", "challenge_visionary_spiral"]
            action_list = [["Enter"], []]
        r1 = self.img_rcg_action(img_list, action_list,
                                 self.hbr_handle, img_resource_sub_file_name="enter_battle",
                                 search_sleep_time=self.search_frequency)

        sleep(1)

        if r1:
            r2 = self.use_item()
            return r2
        else:
            return False

    def exit_visionary_spiral(self, time_limit=360):
        t0 = time.time()
        self.hbr_handle = hbr_get_handle()
        # 点地板停止auto模式
        while not default_recognition(image_name="exit_choose_visionary_spiral_flag1"):
            if not self.thread_flag_function():  # 线程退出点
                return "stop"
            elif time.time() - t0 > time_limit:
                return False
            elif visionary_spiral_get_flag() == "card":  # 万一退出战斗后秒遇选卡
                sleep(1)
                self.left_click(click_point["discard_card"])  # 舍弃卡牌
                sleep(2)
            else:
                self.left_click([490, 500])
                sleep(0.4)

        while not default_recognition("exit_choose_visionary_spiral_ok"):
            if not self.thread_flag_function():  # 线程退出点
                return "stop"
            elif point := default_recognition("exit_choose_visionary_spiral_flag1"):
                sleep(1)
                self.left_click(point)
                sleep(4)
                press_key_list(["w"] * 4 + ["a", "Enter"])
                sleep(4)
            else:
                sleep(2)
        while point1 := default_recognition("exit_choose_visionary_spiral_ok"):
            self.left_click(point1)
            sleep(2)

        while not default_recognition(image_name=os.path.join("main_visionary_spiral")):
            if not self.thread_flag_function():  # 线程退出点
                return True
            elif time.time() - t0 > time_limit:
                return False
            else:
                self.left_click(click_point["empty_position_visionary_spiral"])
                # press_and_release("Enter")
                sleep(4)
        return True

    def left_click(self, click_point_: list):
        hbr_left_click(handle=self.hbr_handle, x_y=click_point_)

    def log_print(self, print_contents):
        global_data.log_write(print_contents, self.text_log)
        print(print_contents)

    # 运行调用,关闭/弹出/维持窗口
    def hbr_auto_battle_stop(self):  # 停止线程
        self.run_thread_flag = False

    def thread_flag_function(self) -> bool:
        if global_data.is_window_minimized(self.hbr_handle):  # hbr窗口最小化，立即停止
            if self.run_thread_flag:
                self.log_print("检测到hbr窗口最小化,程序立刻停止.")
            self.run_thread_flag = False
        return self.run_thread_flag

    def hbr_auto_battle_run(self):  # 维持窗口
        self.root.mainloop()

    def _quit(self):
        def close_window():
            sleep(5)
            # self.root.destroy() 不加这一行窗口也会关闭,加了反而会无法正常结束线程关闭窗口
            self.root.quit()
        self.hbr_auto_battle_stop()
        threading.Thread(target=close_window).start()


# 打包指令(无cmd窗口) pyinstaller --noconsole 1.1.0_hbr_visionary_spiral_auto_tool.py 需要管理员权限和杀毒软件对pycharm的白名单
# 打包指令 pyinstaller 1.2.2_hbr_visionary_spiral_auto_tool.py
if __name__ == '__main__':

    def test_main():
        sleep(1)
        hbr.hbr_handle = hbr_get_handle()
        hbr.card_pool = [[1, 0], [1, 1], [3, 2], [2, 0]]
        hbr.exit_visionary_spiral()
        sleep(5)
        hbr.enter_visionary_spiral(re_enter_floor=36)


    def set_console_window_pos_size(x, y, width, height):
        """设置控制台窗口的位置和大小（像素单位）"""
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if hwnd:
            ctypes.windll.user32.MoveWindow(hwnd, x, y, width, height, True)


    set_console_window_pos_size(0, 720, 1280, 1050-720)
    hbr = Application()
    hbr.hbr_auto_battle_run()
    # 还没有识别体力槽空的函数
    # test_main()
