import cv2
import numpy as np
from typing import Union
from path_lib import number_rear_template_path_list, number_front_template_path_list, number_od_template_path_list
from global_data import search_range
from screenshot_match import capture_image_png_b_and_w, match_p_in_w


# 预加载一下模版的list,注意不同数字的模版尺寸不同,不能用array存,数字"1"的模版不能截得跟其他数字一样大,不然识别到后的涂黑环节中会涂掉相邻数字
img_array_front_template_list = []
img_array_rear_template_list = []
img_array_od_template_list = []
# 前排sp数字,字体稍大.加载进内存后不需要反复读取,减少长期运行卡顿.
for front_template in range(len(number_front_template_path_list)):
    img_front_template = cv2.imdecode(
        buf=np.fromfile(file=number_front_template_path_list[front_template], dtype=np.uint8), flags=-1)
    img_array_front_template_list.append(img_front_template)
# 后排sp数字
for rear_template in range(len(number_rear_template_path_list)):
    img_rear_template = cv2.imdecode(
        buf=np.fromfile(file=number_rear_template_path_list[rear_template], dtype=np.uint8), flags=-1)
    img_array_rear_template_list.append(img_rear_template)
# od数字
for od_template in range(len(number_od_template_path_list)):
    img_od_template = cv2.imdecode(
        buf=np.fromfile(file=number_od_template_path_list[od_template], dtype=np.uint8), flags=-1)
    img_array_od_template_list.append(img_od_template)


def recognize_all_number_data(template_number_array: list,
                              image_array: np.ndarray,
                              match_tolerance: float = 0.75,
                              r=0) -> Union[list, None]:
    """
    根据模板匹配图片中的所有数字
    :param template_number_array: 已经截取的数字模板
    :param image_array:  需要识别的图像
    :param match_tolerance: 匹配度
    :param r: 涂黑范围
    :return:[[识别到的数字a, 该数字a中心的横坐标],[识别到的数字b, 该数字b中心的横坐标]......] or None
    """
    all_number_data = []
    img = image_array
    number_template_length = len(template_number_array)

    number_count = 0
    while number_count < number_template_length:
        result_number = match_p_in_w(template=template_number_array[number_count],
                                     match_tolerance=match_tolerance,
                                     image_array=img)

        print(number_count, result_number)
        if result_number:
            # 识别到了数字, 把识别到的部分涂黑,这是为了防止在识别111,22等有相同数字的数时错误识别
            model_shape = template_number_array[number_count].shape  # 获取模版大小,避免涂黑不必要的区域
            for i in range(result_number[1] - (int(model_shape[0] / 2 + r)),
                           result_number[1] + (int(model_shape[0] / 2 + r))):
                for j in range(result_number[0] - (int(model_shape[1] / 2 + r)),
                               result_number[0] + (int(model_shape[1] / 2 + r))):
                    img[i][j] = [0, 0, 0]  # 按模版大小涂黑已识别内容
            # 加进结果
            all_number_data.append([number_count % 10, result_number[0]])  # 数字,中心x坐标
        else:
            # 搜索到后不+1是为了重复识别相同数字
            number_count = number_count + 1

    if all_number_data:
        return all_number_data
    else:
        return None


def recognize_number(template_number_array: list,
                     image_array: np.ndarray,
                     match_tolerance: float = 0.75) -> Union[int, None]:
    """
    识别数字
    :param template_number_array:
    :param image_array:
    :param match_tolerance:
    :return:
    """
    number_list = recognize_all_number_data(template_number_array, image_array, match_tolerance)
    print(number_list)
    if number_list:
        number_list_sorted = sorted(number_list, key=lambda x: x[1])
        number_str = ""
        for number in number_list_sorted:
            number_str = number_str + str(number[0])
        return int(number_str)
    else:  # 识别不到
        return None


def get_sp_if_can_use_skill(search_range: list,
                            match_template: list,
                            match_tolerance: float = 0.75) -> Union[int, None]:  # sp识图函数
    """
    如果角色的sp可以使用技能(数字高光),返回sp,反之返回none,暂时还无法识别欠费但可使用技能的情况(那也就一个港孔)\n
    注意,如果数字1的模版截掉了边框的黑色部分,会把数字4的一竖识别成1,考虑扩充数字1的模版的宽度,使之和其他数字宽度差不多
    :param search_range: 搜索数字的范围
    :param match_template: 数字模版的图像数组列表
    :param match_tolerance: 匹配度
    :return: 如果角色的sp可以使用技能(数字高光),返回sp,反之返回none,暂时还无法识别欠费
    """
    sp_image = capture_image_png_b_and_w(search_range)
    return recognize_number(match_template, sp_image, match_tolerance)


def get_od_percentage(
        thresh=190,
        match_tolerance: float = 0.78) -> Union[int, None]:  # od识图函数
    """
    识别od数字
    :param thresh:
    :param match_tolerance:
    :return:
    """
    od_image = capture_image_png_b_and_w(search_range["od_percentage"], thresh=thresh)
    return recognize_number(img_array_od_template_list, od_image, match_tolerance)


def get_sp(
        recognize_order: int,
        match_tolerance=0.78) -> Union[int, None]:
    """
    如果从左到右第recognize_order个角色可以释放技能,返回其现在的sp
    :param recognize_order: 需要匹配的角色编号,从左到右为123456
    :param match_tolerance: 匹配度
    :return: 角色的sp
    """
    if recognize_order in [1, 2, 3]:
        sp = get_sp_if_can_use_skill(
            search_range[str(recognize_order) + "_sp"], img_array_front_template_list, match_tolerance=match_tolerance)
    elif recognize_order in [4, 5, 6]:
        sp = get_sp_if_can_use_skill(
            search_range[str(recognize_order) + "_sp"], img_array_rear_template_list, match_tolerance=match_tolerance)
    else:
        sp = None
    return sp


def return_now_order(initial_order, order_of_stations) -> int:
    """返回进场编号为initial_order的角色现在的位置编号,从左到右分别为1,2,3,4,5,6,或返回敌人的位置编号
    order_of_stations[a],order_of_stations[b] = order_of_stations[b],order_of_stations[a]
    """
    for now_order_of_stations in range(6):
        if order_of_stations[now_order_of_stations] == initial_order:
            return now_order_of_stations + 1  # 己方实际位置是数组序号+1


def get_sp_through_initial_position(initial_order_of_station: int,
                                    order_of_stations: list = None,
                                    match_tolerance=0.75) -> Union[int, None]:
    """
    获得初始站位为initial_order_of_station的角色目前的sp,本文件唯一被引用的函数
    :param initial_order_of_station: 进场编号,即初始站位
    :param order_of_stations: 所有队伍目前的站位,取0位前台队伍
    :param match_tolerance: 匹配度
    :return: sp值int
    """
    if order_of_stations is None:
        order_of_stations = [1, 2, 3, 4, 5, 6]
    order_now = return_now_order(initial_order_of_station, order_of_stations)
    sp = get_sp(order_now, match_tolerance=match_tolerance)
    return sp


if __name__ == '__main__':
    sp = get_sp_through_initial_position(1, match_tolerance=0.50)
    # od = get_od(thresh=190, match_tolerance=0.78)
    # show_shot(img_od_template)
    # print(od)
    print(sp)
