import os.path
import win32gui
import win32con
import time
import cv2
import numpy as np
import json

from path_lib import resource_path


root_path = resource_path["root_path"]
# hbr_path = read_presets("hbr_path", is_program_presets=True)[0]
hbr_url = "steam://rungameid/1973710"


# 加载设定
with open(resource_path["setting"], 'r', encoding='utf-8') as f:
    data = json.load(f)
is_test = data["is_test"]


def hbr_get_handle():
    """获取窗口句柄，返回句柄"""
    return win32gui.FindWindow(None, "HeavenBurnsRed")


"""
def hbr_get_handle():
    handle = win32gui.FindWindow(None, "HeavenBurnsRed")
    print(handle)
    return handle  log_prev
"""


def log_write(log_: str, tkinter_text=None):
    """在tkinter_text和log.txt写日志"""
    if tkinter_text is not None:
        tkinter_text.insert('end', get_time_str() + " " + str(log_) + "\n")
        tkinter_text.see('end')
    with open(resource_path["log"], 'a', encoding='utf-8') as file_save:
        file_save.write(get_time_str() + " " + log_ + "\n")


def test_log_write(log_: str):
    if is_test:
        print(log_)
        with open(resource_path["log"], 'a', encoding='utf-8') as file_save:
            file_save.write(get_time_str() + " " + log_ + "\n")


def refresh_log():
    """
    如果log.txt非空
    1，清空log_prev.txt中的内容
    2:将log.txt中的内容复制到log_prev.txt中
    3,清空log.txt中的内容
    :return:
    """
    # 2. 复制log.txt到log_prev.txt
    with open(resource_path["log"], 'r', encoding='utf-8') as log:
        content = log.read()
    if content:
        with open(resource_path["log_prev"], 'w', encoding='utf-8') as f:
            pass  # 写入空，清空
        with open(resource_path["log_prev"], 'w', encoding='utf-8') as log_prev:
            log_prev.write(content)
        with open(resource_path["log"], 'w', encoding='utf-8') as f:
            pass


def is_window_minimized(handle):
    return bool(win32gui.IsIconic(handle))


def awaken_hbr_window(handle, up_flag=True):
    """通过系统函数或鼠标点击把hbr窗口拉到前台，调试时改注释掉上一行
    原因是我在用pycharm内测试时win32gui.SetForegroundWindow(handle)随机报错
    (大概率,可能同样代码1分钟前不报下一次就报了),测试时就鼠标点击唤醒到前台了.
    exe中不会像py内一样报错,我也不知道为什么
    """
    win32gui.SetWindowPos(handle, None, 0, 0, 0, 0, win32con.SWP_NOSIZE)
    if up_flag:
        win32gui.SetForegroundWindow(handle)


def get_time_str(is_file_name: bool = False) -> str:
    """获得时间字符串,True时返回能作为文件名保存的字符串"""
    time_second = time.time()
    local_time = time.localtime(time_second)
    if is_file_name:
        return time.strftime("%Y%m%d%H%M%S", local_time)
    else:
        return time.strftime("%Y-%m-%d %H:%M:%S", local_time)


def get_tem_array(file_relative_path: str):
    """
    把读取完的模版加进内存,避免反复读取
    :param file_relative_path: 图片模版相对于resource文件夹的路径,不需要带.png
    :return: 模版的 3D array (高度,宽度,[B G R 三通道])
    """
    if file_relative_path in tem_array_pool:
        return tem_array_pool[file_relative_path]
    else:
        tem_path = os.path.join(root_path, "resource", file_relative_path + ".png")
        tem_array = cv2.imdecode(buf=np.fromfile(file=tem_path, dtype=np.uint8), flags=-1)
        tem_array_pool[file_relative_path] = tem_array
        return tem_array


def default_thread_flag() -> bool:
    """默认线程函数,仅返回True"""
    return True


# 标志可以行动的flag列表
global_action_flag_list_default = [
    True,  # start action按钮和exit按钮同时亮起
    "switch_team",  # start action按钮和换队按钮同时亮起
]

# 标志本场战斗已经结束的flag列表
global_battle_end_flag_list_default = [
    "battle_result",  # 普通战斗结算
    "energy_empty", "crystal_settlement", "rest", "fork", "on_the_way", "card", "switch_floor"# , "switch_room"  # 梦幻螺旋战斗外结算
    "stop",  # 停止指令
]


# 下面的全局变量和两个函数是在1280*720解析度下有关识图点击的坐标,调整这些参量可以用于其他的解析度
search_range = {  # 按钮检索范围,节省识图资源,同时加快识图打轴速度,懒就直接window_size,本程序适用于1280*720
    # 程序本体各运行模式运行必须
    "window_size": [0, 0, 1320, 760],  # 整个游戏屏幕的大小
    "start_action": [870, 600, 1260, 710],  # start_action按钮检索范围,节省识图资源[1100, 540, 1260, 710]
    "exit_or_switch_team": [45, 35, 120, 100],  # 退出按钮和换队按钮位置
    "battle_result": [30, 20, 200, 125],  # 一般模式的战斗结算
    "damage_limit": [1040, 165, 1190, 200],  # 有无携带限伤宝玉
    # 梦幻螺旋卡片文字识图范围 [140, 400, 1150, 570],
    "card_rcg_visionary_spiral": [[135, 400, 395, 570],  # 第1张卡牌
                                  [515, 400, 780, 570],  # 第2张卡牌
                                  [900, 400, 1160, 570]],  # 第3张卡牌
    # 大退后识别登录界面的识图范围
    "login_screen": [60, 85, 130, 155],
    "now_loading": [1020, 695, 1200, 730],  # 坐飞机大退识别
    # 梦幻螺旋模式get_flag主函数使用的范围.这些范围可以大幅缩减识图时间,若全部设置为全屏,识图时间可能大于1s,而截图后为0.1s
    # 如果识图时间过长,会造成很多函数坏掉/消耗大量电脑资源导致卡死
    "switch_floor_visionary_spiral": [1080, 220, 1275, 360],  # 梦幻螺旋换层大退识别范围 范围195*145，图片133*79
    "map_visionary_spiral": [15, 50, 120, 90],  # 梦幻螺旋模式打开地图识别位置
    "battle_result_visionary_spiral": [830, 50, 970, 95],  # 战斗结算
    "colored_crystals": [1110, 190, 1275, 270],
    "discard_cards": [1090, 60, 1260, 130],
    "rest": [545, 60, 690, 120],
    "fork": [545, 60, 690, 120],
    "crystal_settlement": [390, 135, 920, 180],
    "energy_empty": [530, 335, 770, 395],
    # 迷宫小地图
    "map_next_floor": [1100, 60, 1260, 155],
    # 梦幻螺旋选卡函数识别范围
    "card_check_visionary_spiral": [555, 90, 745, 135],
    "active_or_store_card_visionary_spiral": [320, 455, 965, 505],
    "replace_card_visionary_spiral": [650, 135, 980, 220],
    # 梦幻螺旋中,发动/存储中的卡片数量的识图位置
    "card_held_active": [[200, 275, 425, 333],
                         [425, 275, 645, 333],
                         [645, 275, 875, 333],
                         [875, 275, 1095, 333]],
    "card_held_storage": [[200, 566, 425, 624],  # [[200, 600, 425, 658],
                          [425, 566, 645, 624],
                          [645, 566, 875, 624],
                          [875, 566, 1095, 624]],
    "auto_off_visionary_spiral_battle":  [205, 55, 310, 90],  # 梦幻螺旋战斗内auto off模式识别
    # 梦幻螺旋重开下一把识图范围
    "attack_visionary_spiral": [530, 655, 780, 730],
    # hp识别 目前只识别第一个角色
    "hp": [[20, 665, 205, 710]],
    # od识别
    "od": [1140, 50, 1240, 130],
    "od_select": [230, 345, 1045, 455],  # 选择发动od等级界面的识图范围
    "skill_1": [485, 225, 635, 270],  # 第一个技能位是否高亮(能使用)的识图范围,函数固定适配50*50,约用0.02s
    "skill_2": [470, 345, 620, 390],
    "skill_3": [445, 470, 595, 515],
    "daily_rewards": [1050, 30, 1270, 110],  # 每日登录奖励的弹出的skip按钮位置
    "daily_rewards_shadow": [1050, 30, 1270, 110],  # 前者的阴影模版
    "od_choose": [550, 625, 730, 700],  # 点击od后,选择开多少od界面的识别位置
    # sp识别,其他模式调用必须
    "1_sp": [130, 550, 185, 600],  # 从左到右第1个人的sp检索位置
    "2_sp": [330, 550, 385, 600],  # 从左到右第2个人的sp检索位置
    "3_sp": [515, 550, 575, 600],  # 从左到右第3个人的sp检索位置
    "4_sp": [700, 570, 745, 600],  # 从左到右第4个人的sp检索位置
    "5_sp": [860, 570, 905, 600],  # 从左到右第5个人的sp检索位置
    "6_sp": [1020, 570, 1065, 600],  # 从左到右第6个人的sp检索位置
    "od_percentage": [1085, 108, 1137, 127],  # od百分比的识图位置
    "enemy_label": [1000, 155, 1210, 175],  # 敌人标签字体范围
    # 下面的这些理论上都可以删掉,会自动识别全屏
    "screenshot_score_attack": [0, 0, 210, 470],  # 打分mvp识图标签位置
    "1_mvp": [96, 116, 190, 189],  # 1号位mvp标签的范围
    "2_mvp": [59, 197, 158, 270],  # 2号位mvp标签的范围
    "3_mvp": [38, 281, 137, 357],  # 3号位mvp标签的范围
    "4_mvp": [37, 372, 133, 446],  # 4号位mvp标签的范围
    "score_attack_start": [870, 600, 1160, 680],  # 打分界面开始按钮  "start_action": [1100, 540, 1260, 710]
    "challenge_score_attack": [800, 600, 1080, 700],  # 挑战按钮

    "exclamation_tip": [0, 50, 1280, 360],  # 钟楼进入关卡的感叹号框识别,上半屏幕,避免打分重开识别到黑猫的对话框
    "fight_bell_tower": [735, 595, 880, 675],
    "attack": [600, 635, 710, 720],  # 异时层里attack按钮字间距更大,其他正常界面相同
    "divergence_0": [510, 380, 675, 435],  # 点开项目后的异时层小标签,由于不能截到剩余票数,太小了必须要限定范围
    "divergence": [95, 40, 230, 130],  # 异时层
    "challenge_divergence": [800, 600, 1080, 700],  # 挑战按钮
    "practice_mode": [550, 510, 720, 575],
    "ok": [645, 410, 1270, 740],
    "start_next_sss_battle": [1100, 600, 1250, 680],
    "0_level": [420, 645, 490, 690],  # 异时层梦泪增强等级,需要指定范围,不然图片太小有可能识别不到
    "1_level": [420, 645, 490, 690],  # 异时层梦泪增强等级
    "2_level": [420, 645, 490, 690],  # 异时层梦泪增强等级
    "3_level": [420, 645, 490, 690],  # 异时层梦泪增强等级
    "4_level": [420, 645, 490, 690],  # 异时层梦泪增强等级
    "5_level": [420, 645, 490, 690],  # 异时层梦泪增强等级
    # 骨龙异时层最终阶段重开的识图范围
    "next_divergence": [1110, 640, 1270, 750],
    "stop_teach": [1060, 680, 1280, 730],
    # 进入梦幻螺旋的识图范围 dungeon_1
    "dungeon_1": [500, 210, 830, 520],
    "dungeon_2": [500, 210, 830, 520],
    "dungeon_3": [500, 210, 830, 520],

    "visionary_spiral_auto_normal":  [25, 65, 215, 125],  # 梦幻螺旋auto模式识别
    "auto_off_visionary_spiral":  [400, 60, 540, 115],  # 梦幻螺旋战斗外auto off模式识别

}
click_point = {
    # 一个都不能少
    "attack_visionary_spiral": [655, 693],
    "start_action": [1180, 620],  # start_action按钮位置
    "empty_position": [40, 150],  # 空位置,要求没有任何按钮,用来清除技能选择状态,点击关闭战斗奖励结算界面用[40, 150]
    "empty_position_visionary_spiral": [460, 165],  # 空位置,用来清除技能选择状态,点击关闭战斗奖励结算界面用,不能点到卡牌
    "empty_position_in_sss_battle": [40, 250],
    "auto": [245, 70],  # auto按钮,用于在技能使用时发现sp不够时自动开auto模式
    "normal_full": [[390, 70], [510, 70]],  # auto开什么模式
    "change_role": [640, 85],  # 切换人格,如可怜,可可怜
    "rest": [[700, 300], [700, 440], [700, 590]],  # 梦幻螺旋休息点
    "refresh_card": [[387, 185], [771, 185], [1155, 185]],  # 梦幻螺旋刷新战术卡
    "visionary_spiral_card": [[260, 360], [650, 360], [1035, 360]],  # 梦幻螺旋选择发动卡片
    "active_card": [880, 485],  # 发动卡片按钮
    "store_card": [350, 485],  # 存放卡片按钮
    "held_card": [108, 96],  # 持有卡片按钮
    "visionary_spiral_auto_normal": [[478, 88], [570, 88]],  # energy清空后,开启auto normal
    "discard_card": [1165, 100],
    # 替换卡片

    "existing_card": [[210, 410], [510, 410], [790, 410], [1070, 410]],
    "discard_existing_card": [[210, 240], [510, 240], [790, 240], [1070, 240]],
}


def get_location(order: int) -> list:
    """返回点击坐标，己方从左到右编号为1,2,3,4,5,6,
    敌方单位分别为8,9,7三体)/8,7(双体),0为默认不选择,省时间则点击0"""
    if order == 1:
        return [120, 630]
    elif order == 2:
        return [310, 630]
    elif order == 3:
        return [510, 630]
    elif order == 4:
        return [690, 630]
    elif order == 5:
        return [850, 630]
    elif order == 6:
        return [1010, 630]
    elif order == 8:  # 左侧敌人
        return [675, 400]
    elif order == 9:  # 中间敌人/无敌人
        return [885, 400]
    elif order == 7:  # 右侧敌人
        return [1110, 400]
    else:
        return [0, 0]


def skill_position(skill_order: int) -> list:
    """根据skill_order返回从上到下三个技能位置的点击坐标,若skill_order不是1-3,则选择普通攻击"""
    if skill_order == 1:  # 调整这些数值时,注意兼顾other["switch_skill_target_x_offset"]点击的切换技能位置
        return [500, 230]
    elif skill_order == 2:
        return [478, 360]
    elif skill_order == 3:
        return [456, 490]
    else:
        return [170, 465]


tem_array_pool = {  # 存储已读过文件的template array

}


if __name__ == '__main__':
    def print_dict(d, indent=0):
        """
        递归打印字典的所有键值对，嵌套字典自动缩进。

        参数:
            d (dict): 要打印的字典
            indent (int): 缩进级别，调用时无需手动提供，递归时自动增加
        """
        for key, value in d.items():
            # 打印缩进和键名
            print('    ' * indent + str(key) + ':', end=' ')
            if isinstance(value, dict):
                # 如果值是字典，换行并递归打印
                print()
                print_dict(value, indent + 1)
            else:
                # 否则直接打印值
                print(value)

    print_dict(data, indent=0)
    print("time:", get_time_str(True))
    # refresh_log()
    handle__ = hbr_get_handle()
    print("handle:", handle__)
    # time.sleep(1)
    print(is_window_minimized(hbr_get_handle()))
