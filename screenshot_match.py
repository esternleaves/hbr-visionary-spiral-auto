import numpy as np
import cv2
import os
import time

from typing import Union
from ctypes import windll, c_ubyte
from ctypes.wintypes import HWND
from mouse import hbr_left_click
from numpy import uint8, frombuffer
from keyboard import press_and_release

from global_data import search_range, resource_path, get_time_str, get_tem_array, click_point, data
from presets_read import output_battle_list, get_sp_check_list


def show_img(img):
    cv2.imshow("test", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
# 图片截取和识图部分

root_path = resource_path["root_path"]
window_size = search_range["window_size"]
# 识图阈值
skill_available_rcg_thresh = data["skill_available_rcg_thresh"]


# 判断技能能否使用的识图区域,和od等级
range_list = [search_range["skill_1"], search_range["skill_2"], search_range["skill_3"]]

od_0 = cv2.imdecode(buf=np.fromfile(file=resource_path["od_0"], dtype=np.uint8), flags=-1)
od_1 = cv2.imdecode(buf=np.fromfile(file=resource_path["od_1"], dtype=np.uint8), flags=-1)
od_2 = cv2.imdecode(buf=np.fromfile(file=resource_path["od_2"], dtype=np.uint8), flags=-1)
od_3 = cv2.imdecode(buf=np.fromfile(file=resource_path["od_3"], dtype=np.uint8), flags=-1)
od_list = [od_0, od_1, od_2, od_3]

# 选择发动od数目的三个od模板
od_1_select = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "od_1_select.png"),
                    dtype=np.uint8), flags=-1)
od_2_select = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "od_2_select.png"),
                    dtype=np.uint8), flags=-1)
od_3_select = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "od_3_select.png"),
                    dtype=np.uint8), flags=-1)

# 把高频识别的图片array_template加载到内存,避免经常读文件
# start_action按钮
start_action = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "start_action.png"),
                    dtype=np.uint8), flags=-1)
# exit按钮
exit_ = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "exit.png"),
                    dtype=np.uint8), flags=-1)
# 换队按钮
switch_team = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "switch_team.png"),
                    dtype=np.uint8), flags=-1)
# 一般的战斗结算图标
battle_result = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "battle_result.png"),
                    dtype=np.uint8), flags=-1)
# 讨伐点数图标,仅在梦幻螺旋战斗结算时出现
battle_result_visionary_spiral = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "battle_result_visionary_spiral.png"),
                    dtype=np.uint8), flags=-1)
# 有色结晶按钮,有该按钮说明在道中
colored_crystals = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "colored_crystals.png"),
                    dtype=np.uint8), flags=-1)
# 选卡界面舍弃按钮
discard_cards = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "discard_cards.png"),
                    dtype=np.uint8), flags=-1)
# boss房前休息界面
rest = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "rest.png"),
                    dtype=np.uint8), flags=-1)
# 岔路界面
fork = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "fork.png"),
                    dtype=np.uint8), flags=-1)
# 能量清空
energy_empty = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "energy_empty.png"),
                    dtype=np.uint8), flags=-1)
# 五色水晶结算界面
crystal_settlement = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "crystal_settlement.png"),
                    dtype=np.uint8), flags=-1)
# 打开地图的识别模板
map_visionary_spiral = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "map_visionary_spiral.png"),
                    dtype=np.uint8), flags=-1)
# 更换层数的识别模板 白天
switch_floor_visionary_spiral = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "switch_floor_visionary_spiral.png"),
                    dtype=np.uint8), flags=-1)
# 更换层数的识别模板 黄昏
switch_floor_visionary_spiral1 = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "switch_floor_visionary_spiral1.png"),
                    dtype=np.uint8), flags=-1)
# 更换层数的识别模板 夜晚
switch_floor_visionary_spiral2 = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "switch_floor_visionary_spiral2.png"),
                    dtype=np.uint8), flags=-1)
# 梦幻螺旋战斗中的auto按钮为off时的模板
auto_off_visionary_spiral_battle = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "auto_off_visionary_spiral_battle.png"), dtype=np.uint8),
    flags=-1)
# 体力归零,迷宫中立刻大退
hp_0 = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "hp_0.png"), dtype=np.uint8),
    flags=-1)
hp_20 = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "hp_20.png"), dtype=np.uint8),
    flags=-1)
hp_40 = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "hp_40.png"), dtype=np.uint8),
    flags=-1)
hp_60 = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "hp_60.png"), dtype=np.uint8),
    flags=-1)
hp_80 = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "hp_80.png"), dtype=np.uint8),
    flags=-1)
# 体力100
hp_100 = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "hp_100.png"), dtype=np.uint8),
    flags=-1)
# 伤害值限制on
damage_limit_on = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "damage_limit_on.png"), dtype=np.uint8),
    flags=-1)
# 伤害值限制off
damage_limit_off = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "damage_limit_off.png"), dtype=np.uint8),
    flags=-1)
# 地图进入下一层


def blacken_img_dark_areas(img, blacken_thresh=20):
    # 计算每个像素的 RGB 平均值 (形状: h, w)
    avg = np.mean(img, axis=2)
    # 找到平均值低于阈值的像素位置
    mask = avg < blacken_thresh
    # 将这些像素置为黑色
    img[mask] = [0, 0, 0]
    return img


def divide_img_areas(img, thresh=20):
    avg = np.mean(img, axis=2)
    mask = avg < thresh
    mask_1 = avg >= thresh
    img[mask] = [0, 0, 0]
    img[mask_1] = [255, 255, 255]
    return img


thresh_map_exit: int = 190
exit_map = cv2.imdecode(
    buf=np.fromfile(file=os.path.join(root_path, "resource", "exit_map.png"), dtype=np.uint8),
    flags=-1)
# show_img(exit_map)
exit_map = divide_img_areas(exit_map, thresh_map_exit)
# show_img(exit_map)


def get_start_flag(
        match_tolerance: float = 0.96,
        is_test=False):
    """一般模式下的flag函数"""
    image_screen = capture_image_png(window_size)[:, :, :3]
    if match_p_in_w(image_array=png_cropping(image_screen, search_range["start_action"]),  # 裁剪加速识图
                    template=start_action,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        if match_p_in_w(image_array=png_cropping(image_screen, search_range["exit_or_switch_team"]),
                        template=exit_,
                        match_tolerance=match_tolerance,
                        is_test=is_test):
            return True  # start_action和exit按钮同时亮起,表示进入战斗且可以操作
        elif match_p_in_w(image_array=png_cropping(image_screen, search_range["exit_or_switch_team"]),
                          template=switch_team,
                          match_tolerance=match_tolerance,
                          is_test=is_test):
            return "switch_team"
    elif match_p_in_w(image_array=png_cropping(image_screen, search_range["battle_result"]),
                      template=battle_result,
                      match_tolerance=0.94,
                      is_test=is_test):
        time.sleep(0.5)
        if match_p_in_w(image_array=png_cropping(image_screen, search_range["battle_result"]),
                        template=battle_result,
                        match_tolerance=0.94,
                        is_test=is_test):
            return "battle_result"  # 战斗结算奖励界面
    return None


def rcg_exit_map(
        img_map,
        match_tolerance=0.98,
        is_test=False):
    img_map = divide_img_areas(img_map, thresh_map_exit)
    if match_p_in_w(image_array=img_map,
                    template=exit_map,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        return True
    return False


def visionary_spiral_get_flag(
        match_tolerance: float = 0.97,
        is_test=False):
    """
    获取在梦幻螺旋迷宫中当前的状态,设定范围识图以加快识图速度,具体看函数return后的注释,一次识图0.1s上下
    :param match_tolerance:
    :param is_test:
    :return:
    """
    is_test = False

    image_screen = capture_image_png(window_size)[:, :, :3]

    if match_p_in_w(image_array=png_cropping(image_screen, search_range["start_action"]),  # 裁剪加速识图
                    template=start_action,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        if match_p_in_w(image_array=png_cropping(image_screen, search_range["exit_or_switch_team"]),
                        template=exit_,
                        match_tolerance=match_tolerance,
                        is_test=is_test):
            return True  # start_action和exit按钮同时亮起,表示进入战斗且可以操作
    elif match_p_in_w(image_array=png_cropping(image_screen, search_range["battle_result_visionary_spiral"]),
                      template=battle_result_visionary_spiral,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return "battle_result"  # 战斗结算奖励界面

    if match_p_in_w(image_array=png_cropping(image_screen, search_range["colored_crystals"]),
                    template=colored_crystals,
                    match_tolerance=0.96,
                    is_test=is_test):
        return "on_the_way"  # 跑图道中
    elif match_p_in_w(image_array=png_cropping(image_screen, search_range["discard_cards"]),
                      template=discard_cards,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return "card"  # 选卡中
    elif match_p_in_w(image_array=png_cropping(image_screen, search_range["rest"]),
                      template=rest,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return "rest"  # 到达休息点
    elif match_p_in_w(image_array=png_cropping(image_screen, search_range["fork"]),
                      template=fork,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return "fork"  # 遇到岔路
    elif match_p_in_w(image_array=png_cropping(image_screen, search_range["energy_empty"]),
                      template=energy_empty,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return "energy_empty"  # 能量清空
    elif match_p_in_w(image_array=png_cropping(image_screen, search_range["crystal_settlement"]),
                      template=crystal_settlement,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return "crystal_settlement"  # 结算有色结晶奖励中,一般是能量槽清空后才会被识别到
    elif match_p_in_w(image_array=png_cropping(image_screen, search_range["map_visionary_spiral"]),  # 裁剪加速识图
                      template=map_visionary_spiral,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return "map"  # 打开地图中
    elif rcg_switch_floor(png_cropping(image_screen, search_range["switch_floor_visionary_spiral"]),
                          match_tolerance=0.995,
                          is_test=is_test):
        time.sleep(0.1)
        if rcg_switch_floor(capture_image_png(search_range["switch_floor_visionary_spiral"])[:, :, :3],
                            match_tolerance=0.995,
                            is_test=is_test):
            return "switch_floor"  # 切换层数中
        else:
            return None
    elif is_black(img_source=image_screen):
        time.sleep(0.1)
        if is_black():
            return "switch_room"
        else:
            return None
    else:
        return None  # 暂无法识别


def rcg_switch_floor(img_search_range_switch_floor,
                     match_tolerance=0.995,
                     is_test=False):
    """
    检测三种换层动画的固定色块
    :param img_search_range_switch_floor: search_range["switch_floor_visionary_spiral"]的屏幕截图,要求已经截好
    :param match_tolerance:
    :param is_test:
    :return:
    """
    if match_p_in_w(image_array=img_search_range_switch_floor,  # 裁剪加速识图
                    template=switch_floor_visionary_spiral,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        return True
    elif match_p_in_w(image_array=img_search_range_switch_floor,
                      template=switch_floor_visionary_spiral1,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return True
    elif match_p_in_w(image_array=img_search_range_switch_floor,
                      template=switch_floor_visionary_spiral2,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return True
    else:
        return False


# 截图函数
def capture_image_png(raw_range: list,
                      handle: HWND = None) -> np.ndarray:
    """
    对hbr的steam窗口进行截图时,handle必须为None.必须前台截图,该窗口已屏蔽api接口,截得的图全黑或不会变化.
    :param raw_range: 屏幕坐标, [左上X, 左上Y,右下X, 右下Y]
    :param handle: 窗口句柄,handle为None则截取前台
    :return: 截图数据 3D array (高度,宽度,[B G R A 四通道]),若需转为(高度,宽度,[B G R 三通道]),后加[:, :, :3]
    """
    width, height = raw_range[2] - raw_range[0], raw_range[3] - raw_range[1]  # 客户区宽度和高度

    # 创建设备上下文
    dc = windll.user32.GetDC(handle)  # 获取窗口的设备上下文d
    cdc = windll.gdi32.CreateCompatibleDC(dc)  # 创建一个与给定设备兼容的内存设备上下文
    bitmap = windll.gdi32.CreateCompatibleBitmap(dc, width, height)  # 创建兼容位图
    windll.gdi32.SelectObject(cdc, bitmap)  # 将位图选入到内存设备上下文中，准备绘图

    # 执行位块传输，将窗口客户区的内容复制到内存设备上下文中的位图
    windll.gdi32.BitBlt(cdc, 0, 0, width, height, dc, raw_range[0], raw_range[1], 0x00CC0020)

    # 准备缓冲区，用于接收位图的像素数据
    total_bytes = width * height * 4  # 计算总字节数，每个像素4字节（RGBA）
    buffer = bytearray(total_bytes)  # 创建字节数组作为缓冲区
    byte_array = c_ubyte * total_bytes  # 定义C类型数组类型

    # 从位图中获取像素数据到缓冲区
    windll.gdi32.GetBitmapBits(bitmap, total_bytes, byte_array.from_buffer(buffer))

    # 清理资源
    windll.gdi32.DeleteObject(bitmap)  # 删除位图对象
    windll.gdi32.DeleteObject(cdc)  # 删除内存设备上下文
    windll.user32.ReleaseDC(handle, dc)  # 释放窗口的设备上下文

    # 将缓冲区数据转换为numpy数组，并重塑为图像的形状 (高度,宽度,[B G R A四通道])
    image = frombuffer(buffer, dtype=uint8).reshape(height, width, 4)

    return image


def switch_image_png_b_and_w(image, thresh=254, is_test=False):
    img1 = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)  # 处理成黑白简单识别高光数字
    img2 = cv2.threshold(img1, thresh, 255, cv2.THRESH_BINARY)[1]
    if is_test:
        print(img1)
    return np.dstack([img2] * 3)


def capture_image_png_b_and_w(raw_range: list, thresh: int = 254, is_test=False) -> np.ndarray:
    """截图转黑白,thresh为前景阈值,默认用于高亮sp数字识别，高亮部分为255"""
    image = capture_image_png(raw_range)[:, :, :3]
    return switch_image_png_b_and_w(image, thresh, is_test)


# 识图函数
def match_template_with_optional_mask(img_source, img_template) -> np.ndarray:
    """
    使用可选掩模进行模板匹配。

    如果模板图像包含Alpha通道且不是纯白，则使用该Alpha通道作为掩模进行匹配。
    如果模板图像不包含Alpha通道或Alpha通道为纯白，则直接进行匹配。

    Args:
        img_source (numpy.ndarray): 源图像。
        img_template (numpy.ndarray): 模板图像，可能包含Alpha通道作为掩模。

    Returns:
        numpy.ndarray: 匹配结果。
    函数:对应方法 匹配良好输出->匹配不好输出
        CV_TM_SQDIFF:平方差匹配法 [1]->[0]；
        CV_TM_SQDIFF_NORMED:归一化平方差匹配法 [0]->[1]；
        CV_TM_CCORR:相关匹配法 [较大值]->[0]；
        CV_TM_CCORR_NORMED:归一化相关匹配法 [1]->[0]；
        CV_TM_CCOEFF:系数匹配法；
        CV_TM_CCOEFF_NORMED:归一化相关系数匹配法 [1]->[0]->[-1]

        # 检查模板图像是否包含Alpha通道
    """
    method = cv2.TM_SQDIFF_NORMED
    # 检查模板图像是否包含Alpha通道
    if img_template.shape[2] == 4:
        # 提取Alpha通道作为掩模
        mask = img_template[:, :, 3]
        # 移除Alpha通道，保留RGB部分
        img_template = img_template[:, :, :3]

        # 检查掩模是否为纯白
        if not np.all(mask == 255):
            # 掩模非纯白，使用掩模进行匹配
            result = cv2.matchTemplate(image=img_source, templ=img_template, method=method, mask=mask)
            return result

    # 对于不包含Alpha通道或Alpha通道为纯白的情况，直接进行匹配
    result = cv2.matchTemplate(image=img_source, templ=img_template, method=method)
    return result


def match_p_in_w(template,
                 image_array: np.ndarray = None,
                 source_range: list = None,
                 handle=None,
                 match_tolerance: float = 0.95,
                 is_test: bool = False) -> Union[None, list]:
    """
    在image_array图片或窗口source_range范围(若handle为None,则为整个屏幕)所截图片中搜寻有无template图片，若有，返回其中心坐标
    :param template: 目标图片的文件路径或ndarray模版
    :param image_array: 已经截取的图片3D array [B G R A]四通道或[B G R]三通道
    :param source_range: 识别的图像在窗口中的范围,为 [左上X, 左上Y,右下X, 右下Y], 右下位置超出范围取最大(不会报错)
    :param handle: 窗口句柄,没有则识别屏幕前台
    :param match_tolerance: 捕捉准确度阈值 0-1
    :param is_test:是否测试
    Returns: 识别到的目标的中心坐标(相对于截图后)
    """
    if not (image_array is None):
        img_source = image_array[:, :, :3]
    elif source_range:
        img_source = capture_image_png(raw_range=source_range, handle=handle)
        img_source = img_source[:, :, :3]
    else:
        return None

    # 根据 路径 或者 numpy.array 选择是否读取
    if type(template) is np.ndarray:
        img_template = template
    else:
        # 读取目标图像,中文路径兼容方案
        img_template = cv2.imdecode(buf=np.fromfile(file=template, dtype=np.uint8), flags=-1)

    # 自定义的模板匹配
    result = match_template_with_optional_mask(img_source=img_source, img_template=img_template)
    (minVal, maxVal, minLoc, maxLoc) = cv2.minMaxLoc(src=result)
    if is_test:
        print(1 - minVal)

    # 如果匹配度<阈值,就认为没有找到
    if minVal >= 1 - match_tolerance:
        return None

    # 最优匹配的左上坐标
    (start_x, start_y) = minLoc

    # 输出识别到的中心
    center_point = [
        start_x + int(img_template.shape[1] / 2),
        start_y + int(img_template.shape[0] / 2)
    ]
    return center_point


def get_match_tolerance(
        template,
        image_array: np.ndarray = None,
        source_range: list = None,
        handle=None):
    """
    在image_array图片或窗口source_range范围(若handle为None,则为整个屏幕)所截图片中搜寻有无template图片，若有，返回其中心坐标
    :param template: 目标图片的文件路径或ndarray模版
    :param image_array: 已经截取的图片3D array [B G R A]四通道或[B G R]三通道
    :param source_range: 识别的图像在窗口中的范围,为 [左上X, 左上Y,右下X, 右下Y], 右下位置超出范围取最大(不会报错)
    :param handle: 窗口句柄,没有则识别屏幕前台
    Returns: 匹配度
    """
    if not (image_array is None):
        img_source = image_array[:, :, :3]
    elif source_range:
        img_source = capture_image_png(raw_range=source_range, handle=handle)
        img_source = img_source[:, :, :3]
    else:
        return None

    # 根据 路径 或者 numpy.array 选择是否读取
    if type(template) is np.ndarray:
        img_template = template
    else:
        # 读取目标图像,中文路径兼容方案
        img_template = cv2.imdecode(buf=np.fromfile(file=template, dtype=np.uint8), flags=-1)

    # 自定义的模板匹配
    result = match_template_with_optional_mask(img_source=img_source, img_template=img_template)
    (minVal, maxVal, minLoc, maxLoc) = cv2.minMaxLoc(src=result)

    return 1 - minVal


def match_ps_in_w(
        template_opts: list,
        image_source: np.ndarray = None,
        source_range: list = None,
        handle=None,
        match_tolerance: float = 0.95,
        is_test: bool = False) -> Union[None, list]:
    """
    在image_source图片或窗口source_range范围(若handle为None,则为整个屏幕)所截图片中搜寻有无template图片，若有，返回其中心坐标
    :param template_opts: 模版列表，支持路径列表/np.ndarray列表
    :param image_source: 图源
    :param source_range: 匹配范围,[左上X, 左上Y,右下X, 右下Y],
    :param match_tolerance: 匹配度
    :param handle: 窗口句柄,没有则识别屏幕前台
    :param is_test: 是否调试
    :return: result len(template_opts) * ([None] or [[number_point_x, number_point_y]])  (1D/2D list)
    """

    if not (image_source is None):
        source_img = image_source[:, :, :3]
    elif source_range:
        source_img = capture_image_png(raw_range=source_range, handle=handle)[:, :, :3]
        source_img = source_img[:, :, :3]
    else:
        return None

    result_list = []

    for p in range(len(template_opts)):
        result = match_p_in_w(
            template=template_opts[p],
            match_tolerance=match_tolerance,
            source_range=source_range,
            image_array=source_img,
            is_test=is_test
        )
        result_list.append(result)

    if result_list:
        return result_list
    else:
        return None


def png_cropping(image, raw_range: list):
    return image[raw_range[1]:raw_range[3], raw_range[0]:raw_range[2], :]


# 自编部分
def is_likely_gray(img_source: np.ndarray) -> bool:
    """快速通过图上5点判断是否开了灰色滤镜"""
    shape_ = img_source.shape
    point = [img_source[int(shape_[0] / 2)][int(shape_[1] / 2)],
             img_source[int(shape_[0] / 4)][int(shape_[1] / 4)],
             img_source[int(shape_[0] / 4 * 3)][int(shape_[1] / 4)],
             img_source[int(shape_[0] / 4)][int(shape_[1] / 4 * 3)],
             img_source[int(shape_[0] / 4 * 3)][int(shape_[1] / 4 * 3)]]
    for i in range(5):
        if point[i][0] != point[i][1] or point[i][0] != point[i][2]:
            return False
    return True


def cvt_tmp_gray(template: np.ndarray) -> np.ndarray:
    """把BGR三通道彩色图转为三通道灰度图,适配黑白模式读取"""
    return np.dstack([cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)]*3)


def default_recognition(image_name: str,
                        img_range: list = None,
                        match_tolerance: float = 0.95) -> Union[None, list]:
    """
    本程序默认识图函数,要求在resource文件中存image_file_name.png一张模版,
    若图片位于resource文件的子文件夹下,image_name中需要包含子文件夹路径
    自定义在search_range中有无专用识图区域,没有定义就识别整个hbr窗口,识别到电脑开黑白模式则匹配黑白模版
    :param image_name: png图片的名字(不含.png),如果在resource的子文件夹下,需要包含子文件夹路径
    :param img_range: 识别范围,没有就识别窗口全屏
    :param match_tolerance: 识别准确度阈值 0-1
    :return: 图片在截图区域的坐标
        if img_range is None:  # 暂时不用的函数
        file_name = image_name.split("\\")[-1]
        img_range = search_range.setdefault(file_name, window_size)
    """
    if image_name in search_range:
        img_range = search_range[image_name]
    elif img_range is None:  # 路径里包含了母文件夹名,所以set_default没用了
        img_range = window_size

    img_array = capture_image_png(img_range)[:, :, :3]  # 去掉透明度图层
    img_array_template = get_tem_array(image_name)  # 把加载的图片存进内存,避免后续反复读取

    if is_likely_gray(img_array):  # 如果认为开了黑白模式,把模版处理成灰度模式
        img_array_template = cvt_tmp_gray(img_array_template)

    if result := match_p_in_w(image_array=img_array,
                              template=img_array_template,
                              match_tolerance=match_tolerance):
        # print("找到了", image_name)
        return [result[0] + img_range[0], result[1] + img_range[1]]
    else:
        return None


def daily_rewards():
    if default_recognition(
            "daily"
            "_rewards", search_range["daily_rewards"],
            match_tolerance=0.85):
        return True
    elif default_recognition(
            "daily_rewards_shadow",
            search_range["daily_rewards_shadow"],
            match_tolerance=0.85):
        return True
    else:
        return False


def rcg_daily_rewards_and_exit(check_times: int = 6, is_test: bool = False):
    """每天凌晨退掉奖励领取部分"""
    daily_rewards_flag: bool = False  # 判断识图超时是因为出现了每日奖励界面,还是确实出现了掉线等情况
    for i in range(check_times):  # 默认检查六轮,不会有那么多每日奖励弹窗吧
        if daily_rewards():
            if is_test:
                print("检测到skip")
            else:
                press_and_release("esc")
            daily_rewards_flag: bool = True
        elif is_test:
            print("本轮未检测到skip按钮")
        time.sleep(4)
    return daily_rewards_flag


def get_od_level_battle(img_od_normal=None,
                        match_tolerance: float = 0.99,
                        is_test=False) -> int:
    """
    在战斗界面中, 获得当前od等级0,1,2,3(暂不支持5od的ex打分)
    :return:
    """
    if img_od_normal is None:
        img_od_normal = capture_image_png(search_range["od"])[:, :, :3]

    if match_p_in_w(image_array=img_od_normal,  # 裁剪加速识图
                    template=od_3,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        return 3
    elif match_p_in_w(image_array=img_od_normal,
                      template=od_2,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return 2
    elif match_p_in_w(image_array=img_od_normal,
                      template=od_1,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return 1
    else:
        return 0


def get_od_level_select(img_od_select=None,
                        match_tolerance: float = 0.99,
                        is_test=False) -> int:
    """
    在od选择界面获得当前od等级1,2,3(暂不支持5od的ex打分)
    :return:
    """
    if img_od_select is None:
        img_od_select = capture_image_png(search_range["od_select"])[:, :, :3]

    if match_p_in_w(image_array=img_od_select,
                    template=od_3_select,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        return 3
    elif match_p_in_w(image_array=img_od_select,
                      template=od_2_select,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return 2
    elif match_p_in_w(image_array=img_od_select,
                      template=od_1_select,
                      match_tolerance=match_tolerance,
                      is_test=is_test):
        return 1
    else:
        return 0


def get_od_level(
        match_tolerance: float = 0.99,
        is_test=False) -> int:
    """
    获得当前od等级0,1,2,3(暂不支持5od的ex打分)
    同时支持在点击od按钮前,和点击od按钮后选择具体使用od量的界面识别od
    :return:
    """
    img_screen = capture_image_png(window_size)[:, :, :3]

    img_od_normal = png_cropping(img_screen, search_range["od"])
    img_od_select = png_cropping(img_screen, search_range["od_select"])

    if od1 := get_od_level_battle(img_od_normal=img_od_normal,
                                  match_tolerance=match_tolerance,
                                  is_test=is_test):
        return od1
    elif od2 := get_od_level_select(img_od_select=img_od_select,
                                    match_tolerance=match_tolerance,
                                    is_test=is_test):
        return od2
    else:
        return 0


def is_img_not_black(img_source: np.ndarray) -> bool:
    """根据一个X型判断一张灰度图片是否全黑,允许一定数量噪点"""
    non_black_point: int = 0
    shape_ = img_source.shape
    for i in range(shape_[0]):
        if img_source[i][int(i / shape_[0] * shape_[1])] != 0:
            non_black_point += 1
        elif img_source[i][shape_[1] - 1 - int(i / shape_[0] * shape_[1])] != 0:
            non_black_point += 1
    # print(non_black_point)
    if non_black_point >= 2:  # 避免一些诡异动画的噪点
        return True
    else:
        return False


def is_skill_can_use_once(skill_order, thresh: int = skill_available_rcg_thresh) -> bool:
    """
    检查一次,判断技能是否能使用
    :param skill_order: 用的是从上到下第几个技能,只允许1,2,3.0为普攻,必然返回True
    :param thresh: 黑白前后景阈值
    :return: 是否能使用
    """

    skill_order = int(skill_order)

    if skill_order in [1, 2, 3]:
        img_is_skill_can_use = capture_image_png(range_list[skill_order - 1])[:, :, :3]
        img_is_skill_can_use = cv2.cvtColor(img_is_skill_can_use, cv2.COLOR_BGR2GRAY)  # 处理成黑白简单识别高光数字
        img_is_skill_can_use = cv2.threshold(img_is_skill_can_use, thresh, 255, cv2.THRESH_BINARY)[1]
        return is_img_not_black(img_is_skill_can_use)
    elif skill_order == 0:
        return True
    else:
        img_is_skill_can_use = capture_image_png(range_list[2])[:, :, :3]  # 4以上的选之前都用键盘输入到3位
        img_is_skill_can_use = cv2.cvtColor(img_is_skill_can_use, cv2.COLOR_BGR2GRAY)  # 处理成黑白简单识别高光数字
        img_is_skill_can_use = cv2.threshold(img_is_skill_can_use, thresh, 255, cv2.THRESH_BINARY)[1]
        return is_img_not_black(img_is_skill_can_use)


def is_skill_can_use(skill_order, thresh: int = skill_available_rcg_thresh) -> bool:
    """
    判断两次技能是否能使用,基本排除卡顿的干扰
    :param skill_order: 用的是从上到下第几个技能,只允许1,2,3.0为普攻,必然返回True
    :param thresh: 黑白前后景阈值
    :return: 是否能使用
    """
    if not is_skill_can_use_once(skill_order, thresh=thresh):
        time.sleep(0.5)
        if not is_skill_can_use_once(skill_order, thresh=thresh):
            return False
    return True


def save_enemy_label():
    path_enemy_label = os.path.join(root_path, "resource", "enemy_label-battle_preset", get_time_str(True) + ".png")
    enemy_label = capture_image_png_b_and_w(search_range["enemy_label"], 232)
    cv2.imwrite(path_enemy_label, enemy_label)


def return_list_by_enemy_label(label_range: list = window_size,
                               path_in_resource: str = "enemy_label-battle_preset",
                               match_tolerance: float = 0.96,
                               is_test: bool = False,
                               default_sp_check_return: bool = True) -> list:
    """
    长线战斗识图选战斗方案,如果在识别到start_action按钮亮起时识别到了名为battle_preset.png的敌人标签,
    则返回的result[0]为battle_preset文件夹中battle_preset.txt内的战斗方案,没有则执行0.txt的战斗方案
    返回的result[1]为battle_preset文件夹中sp_check-battle_preset.txt内的战斗方案,没有则为None
    :param label_range: 搜索敌人标签的范围(遭遇战中为最高分词条范围)
    :param path_in_resource: 搜索图片位于resource的哪个子文件夹
    :param match_tolerance: 匹配度
    :param is_test: 是否调试
    :param default_sp_check_return: 无sp检查则返回默认
    :return: 找到了,返回2D/1D list:[战斗方案, sp检查方案, [图片x坐标, 图片y坐标]/None]
    """
    def return_default() -> list:
        battle_preset_default = output_battle_list("0")
        sp_check_default = get_sp_check_list()
        return [battle_preset_default, sp_check_default, None]

    path_root = os.path.join(root_path, "resource", path_in_resource)

    file_list = os.listdir(path_root)  # 获取全部文件名
    model_path_list = []
    name_list = []

    for file in file_list:
        model_path_list = model_path_list + [os.path.join(path_root, file)]
        name_list = name_list + [str(file).replace(".png", "")]  # 去掉.png后缀

    match_list = match_ps_in_w(template_opts=model_path_list,
                               source_range=label_range,
                               match_tolerance=match_tolerance)

    if is_test:
        print("model_path_list", model_path_list)
        print(name_list)
        print(match_list)

    if match_list:
        for card_order in range(len(match_list)):
            if match_list[card_order]:  # 输出匹配到的图片对应的battle_preset
                battle_preset_path = os.path.join(root_path, "battle_presets", name_list[card_order] + ".txt")
                if os.path.exists(battle_preset_path):
                    battle_preset = output_battle_list(name_list[card_order])  # 战斗方案
                    sp_check_preset = get_sp_check_list(name_list[card_order])
                    return_list = [battle_preset, sp_check_preset, match_list[card_order]]
                    if is_test:
                        print(return_list)
                        print(match_list[card_order])
                    return return_list
                else:
                    return return_default()
        return return_default()
    else:
        return return_default()


def visionary_spiral_auto_normal(handle, match_tolerance: float = 0.9):
    """检测到未开启auto_normal,开启auto normal"""
    if default_recognition(image_name="auto_off_visionary_spiral", match_tolerance=match_tolerance):
        time.sleep(1)  # 重新开启auto normal自动寻路
        press_and_release("r")
        time.sleep(1)
        hbr_left_click(handle, click_point["visionary_spiral_auto_normal"][1])
        return True
    else:
        return False


def is_auto_off_visionary_spiral_battle(
        match_tolerance: float = 0.95,
        is_test: bool = False) -> bool:
    if match_p_in_w(image_array=capture_image_png(search_range["auto_off_visionary_spiral_battle"])[:, :, :3],
                    template=auto_off_visionary_spiral_battle,
                    match_tolerance=match_tolerance,
                    is_test=is_test):
        return True
    return False


def is_likely_black(
        img_source: np.ndarray,
        is_test=False) -> bool:
    """快速通过图上5点判断图片是否几乎全黑,用于识别梦幻螺旋坐飞机黑屏大退"""
    shape = img_source.shape
    point = [img_source[int(shape[0] / 2)][int(shape[1] / 2)], img_source[int(shape[0] / 4)][int(shape[1] / 4)],
             img_source[int(shape[0] / 4 * 3)][int(shape[1] / 4)], img_source[int(shape[0] / 4)][int(shape[1] / 4 * 3)],
             img_source[int(shape[0] / 4 * 3)][int(shape[1] / 4 * 3)]]
    if is_test:
        print(point)
    for i in range(5):
        if not all(x == 0 for x in point[i]):
            return False
    return True


def is_likely_black_visionary_spiral(img_source: np.ndarray,
                                     thresh=0,
                                     is_test=False) -> bool:
    """快速通过图上4点判断图片是否几乎全黑,用于识别梦幻螺旋坐飞机黑屏大退,不识别左上,因为会有任务弹窗"""
    shape = img_source.shape
    point = [img_source[int(shape[0] / 2)][int(shape[1] / 2)],
             img_source[int(shape[0] / 4 * 3)][int(shape[1] / 4)],
             img_source[int(shape[0] / 4)][int(shape[1] / 4 * 3)],
             img_source[int(shape[0] / 4 * 3)][int(shape[1] / 4 * 3)]]
    for i in range(4):
        if not all(x <= thresh for x in point[i]):
            return False
    return True


def is_black(img_source=None, thresh=0, is_test=False):
    if img_source is None:
        img_source = capture_image_png(search_range["window_size"])[:, :, :3]
    return is_likely_black_visionary_spiral(
        img_source=img_source,
        thresh=thresh,
        is_test=is_test)


def is_in_battle(match_tolerance: float = 0.98,
                 is_test: bool = False) -> bool:
    """
    根据右上角是否有od按钮,初步判断当前是否在战斗中,若开启了auto模式,od按钮也会播放动画,不保证识图结果完全准确
    :param match_tolerance:"auto_off_visionary_spiral_battle"
    :param is_test:
    :return:
    """

    img_od = capture_image_png(search_range["od"])[:, :, :3]

    for item in od_list:
        if match_p_in_w(image_array=img_od,
                        template=item,
                        match_tolerance=match_tolerance,
                        is_test=is_test):
            return True
    return False


def turn_off_auto_visionary_spiral(is_test=False):
    """
    尝试关闭auto模式
    :param is_test:
    :return: True 已关闭auto模式, False 未检测到战斗中的auto模式开启或未成功关闭auto模式
    """
    if is_in_battle(is_test=is_test):
        if is_auto_off_visionary_spiral_battle(is_test=is_test) is False:
            press_and_release("r")
            time.sleep(0.5)
        elif visionary_spiral_get_flag(is_test=is_test) == "battle":
            return True  # 可以检测到start_action按钮亮起,说明已关闭auto
    return False


def rcg_fork_option(match_tolerance: float = 0.95, is_test=False):
    """
    返回识别到的岔路选项列表
    :return:
    0:选择能看见闪耀光芒的道路
    1:选择似乎有稀有物品的道路
    2:选择似乎能变强的道路
    3:选择似乎有什么声音的道路
    4:普通道路
    5:选择有可疑声音的道路
    """
    result = []
    image_screen = capture_image_png(window_size)[:, :, :3]

    fork_0_select = cv2.imdecode(
        buf=np.fromfile(file=os.path.join(root_path, "resource", "fork_0.png"),
                        dtype=np.uint8), flags=-1)
    fork_1_select = cv2.imdecode(
        buf=np.fromfile(file=os.path.join(root_path, "resource", "fork_1.png"),
                        dtype=np.uint8), flags=-1)
    fork_2_select = cv2.imdecode(
        buf=np.fromfile(file=os.path.join(root_path, "resource", "fork_2.png"),
                        dtype=np.uint8), flags=-1)
    fork_3_select = cv2.imdecode(
        buf=np.fromfile(file=os.path.join(root_path, "resource", "fork_3.png"),
                        dtype=np.uint8), flags=-1)
    fork_4_select = cv2.imdecode(
        buf=np.fromfile(file=os.path.join(root_path, "resource", "fork_4.png"),
                        dtype=np.uint8), flags=-1)
    fork_5_select = cv2.imdecode(
        buf=np.fromfile(file=os.path.join(root_path, "resource", "fork_5.png"),
                        dtype=np.uint8), flags=-1)

    if match_p_in_w(
            image_array=image_screen,
            template=fork_0_select,
            match_tolerance=match_tolerance,
            is_test=is_test):
        result.append(0)
    if match_p_in_w(
            image_array=image_screen,
            template=fork_1_select,
            match_tolerance=match_tolerance,
            is_test=is_test):
        result.append(1)
    if match_p_in_w(
            image_array=image_screen,
            template=fork_2_select,
            match_tolerance=match_tolerance,
            is_test=is_test):
        result.append(2)
    if match_p_in_w(
            image_array=image_screen,
            template=fork_3_select,
            match_tolerance=match_tolerance,
            is_test=is_test):
        result.append(3)
    if match_p_in_w(
            image_array=image_screen,
            template=fork_4_select,
            match_tolerance=match_tolerance,
            is_test=is_test):
        result.append(4)
    if match_p_in_w(
            image_array=image_screen,
            template=fork_5_select,
            match_tolerance=match_tolerance,
            is_test=is_test):
        result.append(5)

    return result


def rcg_hp(
        is_test=False,
        match_tolerance=0.96) -> int:
    img_hp = capture_image_png(search_range["hp"][0])[:, :, :3]
    if match_p_in_w(
            image_array=img_hp,
            template=hp_0,
            match_tolerance=match_tolerance,
            is_test=is_test):
        return 0
    elif match_p_in_w(
            image_array=img_hp,
            template=hp_20,
            match_tolerance=match_tolerance,
            is_test=is_test):
        return 20
    elif match_p_in_w(
            image_array=img_hp,
            template=hp_40,
            match_tolerance=match_tolerance,
            is_test=is_test):
        return 40
    elif match_p_in_w(
            image_array=img_hp,
            template=hp_60,
            match_tolerance=match_tolerance,
            is_test=is_test):
        return 60
    elif match_p_in_w(
            image_array=img_hp,
            template=hp_80,
            match_tolerance=match_tolerance,
            is_test=is_test):
        return 80
    elif match_p_in_w(
            image_array=img_hp,
            template=hp_100,
            match_tolerance=match_tolerance,
            is_test=is_test):
        return 100
    return -1


def rcg_damage_limit(
        is_test=False,
        match_tolerance=0.98):
    """识别有无携带限伤宝玉,若携带,键控选技能要多按一次s"""
    img_damage_limit = capture_image_png(search_range["damage_limit"])[:, :, :3]

    if match_p_in_w(
            image_array=img_damage_limit,
            template=damage_limit_on,
            match_tolerance=match_tolerance,
            is_test=is_test):
        return True
    elif match_p_in_w(
            image_array=img_damage_limit,
            template=damage_limit_off,
            match_tolerance=match_tolerance,
            is_test=is_test):
        return True
    return False


if __name__ == '__main__':

    # time.sleep(1.5)
    t0 = time.time()

    def test_rcg_exit_map():
        map_img = capture_image_png(search_range["map_next_floor"])[:, :, :3]
        return rcg_exit_map(map_img, is_test=True)

    test_rcg_exit_map()
    # print("thresh", skill_available_rcg_thresh)
    # print(is_skill_can_use(1))
    # print(is_skill_can_use(2))
    # print(is_skill_can_use(3))
    # print("damage_limit", rcg_damage_limit(is_test=True))
    # print(is_auto_off_visionary_spiral_battle(is_test=True))
    # rcg_fork_option(is_test=True)
    # print(is_auto_off_visionary_spiral_battle(is_test=True))
    # print(is_in_battle(is_test=True))
    # print("od_battle=", get_od_level_battle(is_test=True))
    # print("od_select=", get_od_level_select(is_test=True))
    # print("od=", get_od_level(is_test=True))
    # print(visionary_spiral_get_flag(is_test=True))
    # print("识图用时(s):", time.time() - t0)
    # print(visionary_spiral_match())

    """
    def show_shot(img):
        cv2.imshow("test", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


    def test_screenshot_and_show(s_range: list,
                                 black_and_white_thresh=None,
                                 save_flag=False,
                                 template=None,
                                 test_flag=False):
        if black_and_white_thresh:
            image_test = capture_image_png_b_and_w(s_range, black_and_white_thresh, test_flag=test_flag)[:, :, :3]
        else:
            image_test = capture_image_png(s_range)[:, :, :3]
        print(image_test)
        if save_flag:
            cv2.imwrite(os.path.join(root_path, "resource", "number_od_model",
                                     get_time_str(is_file_name=True) + "_" +
                                     str(black_and_white_thresh) + "_.png"), image_test)
        show_shot(image_test)

    time.sleep(1)
    test_screenshot_and_show(search_range["map_visionary_spiral"],
                             black_and_white_thresh=0, save_flag=False, test_flag=True)
    # rcg_daily_rewards(6, True)
    # """
    # print(rcg_hp(is_test=True))
    # use_od_before(1)
    # aaa = seraph_skirmish_sim_recognize(1,5)
    # print(aaa)
