# 梦幻螺旋迷宫进入选卡界面后,完成识牌/选牌/换牌的全部函数
import os
import cv2
import numpy as np
from time import sleep
from global_data import click_point, search_range, root_path, test_log_write
from mouse import hbr_left_click
from screenshot_match import (match_ps_in_w, match_p_in_w, capture_image_png,
                              png_cropping, get_match_tolerance)
from keyboard import press_and_release
from non_repeatable_cards_select import get_cards_priority_sequence_number_with_non_repeatable_pools

window_size = search_range["window_size"]

# 空卡槽模版
no_card_held = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "no_card_held.png"), dtype=np.uint8),
    flags=-1)
# 选卡界面舍弃按钮
discard_cards = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "discard_cards.png"),
                    dtype=np.uint8), flags=-1)
# 附加效果卡一览检查界面
card_check_visionary_spiral = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "card_check_visionary_spiral.png"),
                    dtype=np.uint8), flags=-1)
# 发动或存放卡片
active_card_visionary_spiral = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "active_card_visionary_spiral.png"),
                    dtype=np.uint8), flags=-1)
store_card_visionary_spiral = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "store_card_visionary_spiral.png"),
                    dtype=np.uint8), flags=-1)
# 替换卡片
replace_card_visionary_spiral = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "replace_card_visionary_spiral.png"),
                    dtype=np.uint8), flags=-1)
# 卡片模板
path_pools = [
    os.path.join(root_path, "resource", "card_visionary_spiral", "0"),
    os.path.join(root_path, "resource", "card_visionary_spiral", "1"),
    os.path.join(root_path, "resource", "card_visionary_spiral", "2"),
    os.path.join(root_path, "resource", "card_visionary_spiral", "3"),
    os.path.join(root_path, "resource", "card_visionary_spiral", "active_immediately"),  # 存放卡片
    os.path.join(root_path, "resource", "card_visionary_spiral", "storage"),
]

# img_path_list_all_pools = []
img_array_list_all_pools = []

for pool in path_pools:
    # 获取含全部img文件名的路径列表
    # img_path_list_all_pools.append([os.path.join(pool, item) for item in os.listdir(pool)])
    img_array_list_all_pools.append([
        cv2.imdecode(buf=np.fromfile(file=os.path.join(pool, item), dtype=np.uint8), flags=-1)
        for item in os.listdir(pool)])

# 一次性发动卡片
single_use_card = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "card_visionary_spiral", "single_use_card.png"),
                    dtype=np.uint8), flags=-1)
single_use_card_1 = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "card_visionary_spiral", "single_use_card_1.png"),
                    dtype=np.uint8), flags=-1)


def get_card_use_flag(
        match_tolerance=0.95,
        is_test=False):
    """进入选牌界面后,获取当前在选牌界面的状态"""
    image_screen = capture_image_png(window_size)[:, :, :3]

    if match_p_in_w(image_array=png_cropping(image_screen, search_range["discard_cards"]),
                    template=discard_cards,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        return "card"  # 选卡中
    elif match_p_in_w(image_array=png_cropping(image_screen, search_range["card_check_visionary_spiral"]),
                      template=card_check_visionary_spiral,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return "card_check"  # 检查卡片中
    elif rcg_active_or_store_card(
            img=capture_image_png(search_range["active_or_store_card_visionary_spiral"]),
            match_tolerance=match_tolerance,
            is_test=is_test):
        return "active_or_store_card"  # 发动/储存卡片中 "active_or_store_card"
    elif match_p_in_w(image_array=png_cropping(image_screen, search_range["replace_card_visionary_spiral"]),
                      template=replace_card_visionary_spiral,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return "replace_card"  # 替换卡片中 replace_card
    else:
        return False


def rcg_active_or_store_card(
        img,
        match_tolerance=0.95,
        is_test=False):
    if match_p_in_w(image_array=img,
                    template=active_card_visionary_spiral,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        return True  # 选卡中
    elif match_p_in_w(image_array=img,
                      template=store_card_visionary_spiral,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return True
    return False


# 识图函数
def rcg_card_held_count(is_test=False,
                        match_tolerance: float = 0.95):
    """打开持有卡片界面后 识别已持有卡片的数目"""
    image_screen = capture_image_png(window_size)[:, :, :3]

    if match_p_in_w(image_array=png_cropping(image_screen, search_range["card_check_visionary_spiral"]),
                    template=card_check_visionary_spiral,
                    match_tolerance=match_tolerance,
                    is_test=is_test):

        card_active: int = 4
        for item in search_range["card_held_active"]:
            if match_p_in_w(image_array=png_cropping(image_screen, item),
                            template=no_card_held,
                            match_tolerance=match_tolerance,
                            is_test=is_test):
                card_active -= 1

        card_storage: int = 4
        for item in search_range["card_held_storage"]:
            if match_p_in_w(image_array=png_cropping(image_screen, item),
                            template=no_card_held,
                            match_tolerance=match_tolerance,
                            is_test=is_test):
                card_storage -= 1

        return card_active, card_storage
    else:
        print("未处于检查持有卡片的界面")
        return None


def rcg_card_visionary_spiral_old(
        match_tolerance: float = 0.992,
        is_test=False) -> list:
    """
    识别梦幻螺旋卡片,匹配度取0.992
    :param match_tolerance:
    :param is_test:
    :return: [[卡1所在池子,卡1的优先级], [卡2所在池子，卡2的优先级], [卡3所在池子,卡3顺的优先级]] 无则返回None
    """
    result = [None, None, None]

    image_screen = capture_image_png(window_size)[:, :, :3]
    img_card = [png_cropping(image_screen, search_range["card_rcg_visionary_spiral"][0]),  # 三张牌文字的范围
                png_cropping(image_screen, search_range["card_rcg_visionary_spiral"][1]),
                png_cropping(image_screen, search_range["card_rcg_visionary_spiral"][2])]

    number_of_pool = len(path_pools)

    # print(path_list0, path_list1, path_list2, path_list3)

    for card_position in range(3):  # 逐张检测待选的三张卡
        for pool_index in range(number_of_pool):
            if img_array_list_all_pools[pool_index]:  # 某一个pool中存储了待查找的img模板文件
                # print("正在比对第" + str(card_position + 1) + "张卡是否在池子" + str(pool_index))
                match_list = match_ps_in_w(template_opts=img_array_list_all_pools[pool_index],
                                           image_source=img_card[card_position],
                                           match_tolerance=match_tolerance,
                                           is_test=is_test)

                for card_priority in range(len(match_list)):  # 池子中越靠前的优先级越高
                    if match_list[card_priority]:  # 搜索到img_path_list_all_pools[pool_index]
                        result[card_position] = [pool_index, card_priority]
                        break  # 避免重复识别
        # elif is_test: print("第", pool_index, "个池子为空")

    return result


def rcg_card_visionary_spiral(
        match_tolerance: float = 0.992,
        is_test=False):
    """
    识别梦幻螺旋卡片,匹配度取0.992
    :param match_tolerance:
    :param is_test:
    :return: [[卡1所在池子,卡1的优先级]/None, [卡2所在池子，卡2的优先级]/None....],[卡1的类型,卡2的类型......]
    """
    result = [None, None, None]
    number_of_pool = len(path_pools)

    image_screen = capture_image_png(window_size)[:, :, :3]
    img_card = [png_cropping(image_screen, search_range["card_rcg_visionary_spiral"][0]),  # 三张牌文字的范围
                png_cropping(image_screen, search_range["card_rcg_visionary_spiral"][1]),
                png_cropping(image_screen, search_range["card_rcg_visionary_spiral"][2])]

    # print(path_list0, path_list1, path_list2, path_list3)

    for card_position in range(3):  # 逐张检测待选的三张卡
        # 识别卡片本身
        max_match_tolerance = 0
        max_match_tolerance_card = None
        for pool_index in range(number_of_pool):
            if img_array_list_all_pools[pool_index]:  # 某一个pool中存储了待查找的img模板文件
                for card_index in range(len(img_array_list_all_pools[pool_index])):
                    result_i = get_match_tolerance(
                        template=img_array_list_all_pools[pool_index][card_index],
                        image_array=img_card[card_position])
                    # print("第" + str(card_position + 1) + "张卡与" + str([pool_index, card_index]) +
                    # "的匹配度为" + str(result_i))
                    if result_i > max_match_tolerance:
                        max_match_tolerance = result_i
                        max_match_tolerance_card = [pool_index, card_index, None]
        if max_match_tolerance > match_tolerance:
            result[card_position] = max_match_tolerance_card
            # 判断是否为一次性发动卡片
            if match_p_in_w(
                    template=single_use_card,
                    image_array=img_card[card_position],
                    match_tolerance=0.985,
                    is_test=False):
                max_match_tolerance_card[2] = "single_use"
            if match_p_in_w(
                    template=single_use_card_1,
                    image_array=img_card[card_position],
                    match_tolerance=0.985,
                    is_test=False):
                max_match_tolerance_card[2] = "single_use"
        # elif is_test: print("第", pool_index, "个池子为空")

    return result


def active_card(
        handle_,
        active_index: int,
        replace_index: int = None):
    """
    发动卡片效果,如果需要替换卡片,替换优先级最低的卡片
    :param handle_:
    :param active_index: 需要发动的卡片位置索引
    :param replace_index: 需要替换的卡片位置索引
    :return:
    """
    for i in range(3):
        if get_card_use_flag() == "card":
            hbr_left_click(handle_, click_point["visionary_spiral_card"][active_index])
            sleep(2)
        else:
            break
    press_and_release("a")
    sleep(1)
    press_and_release("Enter")
    sleep(2)
    for i in range(3):
        if get_card_use_flag() == "active_or_store_card":
            sleep(2)
            if get_card_use_flag() == "active_or_store_card":
                hbr_left_click(handle_, click_point["active_card"])
        else:
            break

    if replace_index is not None:
        replace_index = int(replace_index)
        for i in range(4):
            if get_card_use_flag() != "replace_card":
                sleep(2)
            else:
                break
        # 舍弃优先级最低的卡片换上新卡
        for i in range(4):
            if get_card_use_flag() == "replace_card":
                sleep(1)
                hbr_left_click(handle_, click_point["existing_card"][replace_index])
                sleep(1)
                hbr_left_click(handle_, click_point["discard_existing_card"][replace_index])
                sleep(3)
            else:
                break


"""
    for i in range(3):
        if get_card_use_flag() == "active_or_store_card":
            hbr_left_click(handle_, click_point["active_card"])
            sleep(1.5)
        else:
            break
"""


def store_card(handle_, card_position):
    """
    发动卡片效果,如果需要替换卡片,替换优先级最低的卡片
    :param handle_:
    :param card_position:
    :return:
    """
    while get_card_use_flag() == "card":
        hbr_left_click(handle_, click_point["visionary_spiral_card"][card_position])
        sleep(2)
    press_and_release("d")
    sleep(1)
    press_and_release("Enter")
    sleep(1.5)
    for i in range(3):
        if get_card_use_flag() == "active_or_store_card":
            sleep(2)
            if get_card_use_flag() == "active_or_store_card":
                hbr_left_click(handle_, click_point["store_card"])
        else:
            break


def visionary_spiral_active_card_once(
        handle_,
        card_pool_selected: list,
        card_pool_active: list,
        card_count_active: int,
        search_round: int = 1,
        non_repeatable_index_list=None,
        is_test=False):
    """
    在选卡界面上,尝试发动一次卡片,若没有需要使用的卡片,返回False,若有且使用成功,返回True
    :param handle_: hbr窗口句柄
    :param card_pool_selected: 待选卡牌
    :param card_pool_active: 正在发动的卡池数据
    :param card_count_active: 有几张牌正在发动
    :param search_round: 搜索轮次,仅在第二轮才会发动卡池3中的卡片
    :param non_repeatable_index_list: 不可重复池的索引列表,如[0, 2]表示编号为0和2的卡池是不可重复池,[]或None为没有不可重复池
    :param is_test:
    :return: 发动卡牌后的card_pool_active/False: 无卡牌发动
    """
    # 识别卡片(不含刷新)
    test_log_write("card_to_be_selected/is_single_use:" + str(card_pool_selected))

    active_sequence_numbers_list, selected_sequence_numbers_list = (
        get_cards_priority_sequence_number_with_non_repeatable_pools(
            card_active=card_pool_active,
            card_to_be_selected=card_pool_selected,
            non_repeatable_index_list=non_repeatable_index_list
        ))
    test_log_write(str(active_sequence_numbers_list) + str(selected_sequence_numbers_list))
    # 获取待选卡牌中优先级序号最小(优先级最高)的卡片数据
    min_selected_sequence_number = min(selected_sequence_numbers_list)
    min_selected_index = selected_sequence_numbers_list.index(min_selected_sequence_number)
    min_selected_card = card_pool_selected[min_selected_index]

    if min_selected_card:
        test_log_write("selected_card_data,index=" + str(min_selected_card) + ","
                       + str(min_selected_index))
    else:
        test_log_write("没有需要使用的卡牌")
        return False  # 没有需要使用的卡片,返回False

    # 部分卡池的使用限制
    if search_round == 1 and min_selected_card[0] == 3:
        test_log_write("优先级最高的卡片属于池子3,但第1轮选卡不选取池子3中的卡片")
        return False
    if min_selected_card[0] in [4, 5]:  # 需要存储/立即发动,完成全部刷新后才会考虑
        test_log_write("优先级最高的卡片为需存储/立即使用,仅在刷新过一次卡牌后才会触发存储")
        return False

    if card_count_active < 4:  # 仍有空卡槽 选取池子中优先级最靠前的卡
        active_card(handle_=handle_,
                    active_index=min_selected_index)
        card_pool_active[card_count_active] = min_selected_card
        test_log_write("发动卡牌到第" + str(card_count_active + 1) + "个空卡槽")
    else:
        # 无空卡槽,查找手牌中优先级序号最大的卡(优先级最低)
        max_active_sequence_number = max(active_sequence_numbers_list)
        max_active_index = int(active_sequence_numbers_list.index(max_active_sequence_number))
        # 判断优先级最低的卡片与新卡的优先级顺序
        if min_selected_sequence_number < max_active_sequence_number:
            active_card(handle_=handle_,
                        active_index=min_selected_index,
                        replace_index=max_active_index)
            test_log_write("尝试替换卡牌" + str(card_pool_active[max_active_index]))
            # 更新卡池
            del card_pool_active[max_active_index]
            card_pool_active.append(min_selected_card)
        else:
            test_log_write("卡片优先级低于池子中所有卡牌,不选取")
            return False
    return True


def visionary_spiral_store_card_or_active_immediately(
        handle_,
        card_pool_selected: list,
        card_pool_storage,
        card_count_storage,
        is_test=False) -> bool:
    """
    结束刷新卡牌后,选取需要存储/立即发动的卡使用
    :param handle_:
    :param card_pool_selected: 待选卡牌
    :param card_pool_storage:
    :param card_count_storage:
    :param is_test:
    :return:
    """

    if card_count_storage < 4:

        for i in range(3):
            if card_pool_selected[i]:
                if card_pool_selected[i][0] == 5:  # 需要存储的卡片
                    test_log_write("找到可存储的卡片" + str(card_pool_selected[i]))
                    store_card(handle_=handle_, card_position=i)
                    card_pool_storage[card_count_storage] = card_pool_selected[i]
                    return True
        test_log_write("未找到可存储的卡片")
    else:
        test_log_write("存储的卡片已满")

    for i in range(3):
        if card_pool_selected[i]:
            if card_pool_selected[i][0] == 4:  # 卡片为立即发动
                if is_test:
                    test_log_write("找到可立即发动的卡片" + str(card_pool_selected[i]))
                active_card(handle_=handle_, active_index=i)
                return True

    test_log_write("未找到可以发动的卡片")
    return False


def visionary_spiral_card_use(
        handle_,
        card_pool_active: list,
        card_pool_storage: list,
        non_repeatable_index_list: list = None,
        is_test=False):
    """
    确认进入选卡界面后,检测已持有卡牌数(据此判断上一张卡牌类型为一次性发动还是持续发动),修正卡池中已有卡牌,使用卡牌
    :param handle_: 句柄
    :param card_pool_active: 正在发动中的卡牌池子
    :param card_pool_storage: 存储中的卡牌
    :param non_repeatable_index_list: 不可重复池的索引列表,如[0, 2]表示编号为0和2的卡池是不可重复池,[]或None为没有不可重复池
    :param is_test: 是否测试
    :return: 是否使用了卡牌
    """
    # 检查已有卡片数,并删除之前使用的卡,将识别前已携带的卡设为最高优先级
    while get_card_use_flag() == "card":
        hbr_left_click(handle_, click_point["held_card"])
        sleep(2)
    card_count = rcg_card_held_count()
    if card_count is None:
        return "no card"
    card_count_prev = sum(x is not None for x in card_pool_active)  # 理论上的手牌数,可能有已持有的卡牌,也可能发动过一次性卡牌
    card_count_active = card_count[0]  # 发动中卡片数量
    card_count_storage = card_count[1]  # 存储中卡片数量
    if card_count_prev > card_count_active:  # 一次性卡片已被发动,删除它们
        for i in range(4):
            if card_pool_active[i]:
                if card_pool_active[i][2] == "single_use":
                    del card_pool_active[i]
                    card_pool_active.append(None)
    # 将识别前已携带的卡设为最高优先级
    for empty_index in range(0, card_count_active):
        if card_pool_active[empty_index] is None:
            card_pool_active[empty_index] = [-1, -1, None]
    # 处理未识别到的一次性卡片,留出空槽
    for empty_index in range(card_count_active, 4):
        card_pool_active[empty_index] = None
    # 处理存储中的卡片
    for empty_index in range(0, card_count_storage):
        if card_pool_storage[empty_index] is None:
            card_pool_storage[empty_index] = [-1, -1, None]
    for empty_index in range(card_count_storage, 4):
        card_pool_storage[empty_index] = None
    test_log_write("card_count=" + str(card_count))
    while get_card_use_flag() == "card_check":
        press_and_release("Esc")
        sleep(2)

    # card_pool_selected = rcg_card_visionary_spiral()
    rcg_result_1 = rcg_card_visionary_spiral()

    r1 = visionary_spiral_active_card_once(
        handle_=handle_,
        card_pool_selected = rcg_result_1,
        card_pool_active=card_pool_active,
        card_count_active=card_count_active,
        search_round=1,
        non_repeatable_index_list=non_repeatable_index_list,
        is_test=is_test)
    # 没有牌,洗一次牌
    if r1 is False:
        for i in range(3):
            hbr_left_click(handle_, click_point["refresh_card"][i])
            sleep(0.8)
    else:
        return True
    # 再识别一次
    rcg_result_2 = rcg_card_visionary_spiral()

    r2 = visionary_spiral_active_card_once(
        handle_=handle_,
        card_pool_selected=rcg_result_2,
        card_pool_active=card_pool_active,
        card_count_active=card_count_active,
        search_round=2,
        non_repeatable_index_list=non_repeatable_index_list,
        is_test=is_test)

    if not r2:
        # 还是没有卡牌可以发动,看看能不能存储
        r3 = visionary_spiral_store_card_or_active_immediately(
            handle_=handle_,
            card_pool_selected=rcg_result_2,
            card_pool_storage=card_pool_storage,
            card_count_storage=card_count_storage,
            is_test=is_test)
        if not r3:
            sleep(1)
            while get_card_use_flag() == "card":
                hbr_left_click(handle_, click_point["discard_card"])  # 舍弃卡牌
                sleep(2)
            return r3
        else:
            return r3
    return r2


if __name__ == '__main__':
    from global_data import hbr_get_handle

    # selected = [[-1, -1], [-1, -1], [-1, -1], [-1, -1]]
    def check():
        print("新卡片识别结果", rcg_card_visionary_spiral(is_test=True))
        print("原卡片识别结果", rcg_card_visionary_spiral_old(is_test=False))
        print("选卡状态:", get_card_use_flag(is_test=True))

    def card_use_test():
        print("选卡前", active, storage)
        visionary_spiral_card_use(
            hbr_get_handle(),
            active,
            storage,
            non_repeatable_index_list=[2],
            is_test=True)
        print("选卡后", active, storage)

    sleep(1)
    active = [[0, 0], [1, 0], [2, 5], [0, 5]]
    storage = [None, None, None, None]

    # check()
    # card_use_test()

    # print("当前状态:", get_card_choose_flag(match_tolerance=0.95, is_test=True))
    # print("发动中/存储中卡牌数:", rcg_card_held_count(match_tolerance=0.95, is_test=True))
    """def show_shot(img):
        cv2.imshow("test", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        
        # 测出来0.991-0.992最稳定
        0.0 0.9985857021957636
        1,0 0.9986584507860243
        1,1 0.9988613510504365
        1,2 0.9986262456513941
        2,0 0.9970456925220788 0.9960772227495909
        2,1 0.9978928749915212

        词条外最高匹配度
        0.9899682439863682 0.9895475907251239
        
        识别其他属性时
        
        弱点100
        0.9932088716886938
        0.9987207350786775
        有色结晶中度
        0.9963907015044242
        0.9997960314940428
    """
