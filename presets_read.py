import os
import json
from path_lib import resource_path


root_path_0 = resource_path["root_path"]
setting_path = resource_path["setting"]


# 预设txt读取部分
def read_file(file_path: str, open_type_encoding='utf-8'):
    """读取文件全部内容；若文件不存在则自动创建空文件并返回空字符串"""
    if not os.path.exists(file_path):
        # 确保父目录存在
        dirname = os.path.dirname(file_path)
        if dirname and not os.path.exists(dirname):
            os.makedirs(dirname)
        # 创建空文件
        open(file_path, 'w').close()

    # 读取文件内容
    with open(file_path, 'r', encoding=open_type_encoding) as f:
        return f.read()


def read_file_line(file_path: str, open_type_encoding='utf-8'):
    """逐行读文件"""
    if os.path.exists(file_path):
        file = open(file_path, "r", encoding=open_type_encoding)
        presets_file = file.readlines()
        file.close()  # 关闭避免内存泄露 open_type_encoding='utf-8'
        return presets_file
    else:
        return []


def save_file(file_path: str, save_content):
    """保存文件,没有就创建一个新的保存"""
    if os.path.exists(file_path):
        file_save = open(file_path, "w", encoding='utf-8')
        file_save.write(save_content)
        file_save.close()
    else:
        with open(file_path, 'w', encoding='utf-8') as file_save:
            file_save.write(save_content)


def save_file_line(file_path: str, save_list: list):  # 看一下会不会出现多保存一行的问题
    """根据输入列表逐行保存文件,没有就创建一个新的保存"""
    with open(file_path, 'w', encoding='utf-8') as f:
        for num in save_list:
            f.write(str(num) + '\n')


# 处理txt文件内容
def remove_enter_and_space(string: str):
    """移除一个字符串中所有的空格跟回车"""
    return ''.join(string.split())
"""def remove_enter_and_space(string: str):
    return string.replace(" ", "").replace("\n", "")"""


def remove_enter_and_space_list(list_: list):
    """移除一个列表里字符串元素中所有的空格跟回车"""
    return [remove_enter_and_space(item) for item in list_]


def convert_string_to_number_list(string: str, separator=',', return_int_list=False):
    if not string:
        return []
    if separator == ',':
        string = string.replace('，', ',')
    parts = string.split(separator)
    result = [float(x.strip()) for x in parts if x.strip() != '']
    if return_int_list:
        return [int(x) for x in result]  # 向下取整？注意 int 是向零取整，不是向下取整
    return result


def convert_string_list_to_number_2d_list(string_list: list, separator: str = ',', return_int_list=False):
    """将字符串列表中的每个元素以分隔符separator分割,转化为二维数字列表,return_int_list是否向下取整转化为整数列表"""
    return [convert_string_to_number_list(string, separator=separator, return_int_list=return_int_list)
            for string in string_list]


def separate_list_with_blank_lines(list_: list):
    """以可连续的空白元素作为分隔符,将一个列表分为几个列表"""
    result = [[]]
    flag = 0
    for item in list_:
        if item:
            result[flag].append(item)
        else:
            if result[-1]:
                flag += 1
                result.append([])

    if not result[-1]:  # 若最后连续出现了超过两行的空行,删除最后的空列表
        del result[-1]

    return result


def get_file_line_number_data(file_path: str, return_int_flag=False):
    """
    获得一个文件(txt)中逐行的float/int列表数据 [[第1行元素1, 第1行元素2.....], [第2行元素1, 第2行元素2.....]...]
    :param file_path:
    :param return_int_flag:
    :return: [[第1行元素1, 第1行元素2.....], [第2行元素1, 第2行元素2.....]...] 元素都为float/int
    """
    if os.path.exists(file_path):
        # 读取预设文件
        file_read_string_list = remove_enter_and_space_list(read_file_line(file_path))
        # 分割出不同队伍的字符串战斗列表
        return convert_string_list_to_number_2d_list(file_read_string_list, return_int_list=return_int_flag)
    else:
        print("路径错误")
        return []


# 读系统预设函数
def get_setting_list(file_name: str, return_int_flag=False) -> list | None:
    """读取系统预设文件由各行的第一个数组成1d float列表"""
    path = os.path.join(root_path_0, "program_parameter_presets", file_name + ".txt")
    file_line_data = get_file_line_number_data(path, return_int_flag=return_int_flag)
    return [item[0] for item in file_line_data]


def save_setting_list(file_name: str, setting_list):
    """将setting_list逐行保存进系统预设文件(1行1个数据), 含防呆(将setting_list输入为int/bool/float)"""
    program_setting_path = os.path.join(root_path_0, "program_parameter_presets", file_name + ".txt")
    if isinstance(setting_list, list):
        save_file_line(program_setting_path, setting_list)
    else:
        save_file(program_setting_path, str(setting_list))


# 读取全队battle_list
def output_battle_list(battle_list_file_name) -> list:
    """
    :param battle_list_file_name: 根据输入的txt文件名输出全部队伍的battle_list
    :return: 多队battle_list(也可以只有一队)
    """
    battle_preset_path = os.path.join(root_path_0, "battle_presets", str(battle_list_file_name) + ".txt")
    if os.path.exists(battle_preset_path):
        # 读取预设文件
        file_read_string_list = remove_enter_and_space_list(
            read_file_line(battle_preset_path, open_type_encoding='utf-8'))
        # 分割出不同队伍的字符串战斗列表
        battle_list_all_team_string_list = separate_list_with_blank_lines(file_read_string_list)
        # 将元素从str转为float
        if battle_list_all_team_string_list:
            return [convert_string_list_to_number_2d_list(item) for item in battle_list_all_team_string_list]
        else:
            return [[]]
    else:
        print("战斗方案路径错误")
        return []


# 全队sp检查列表
def get_sp_check_list(battle_preset_name: str = None) -> list | None:
    """
    获取sp检查列表,如果没有指定文件名("sp_check-" + str(preset_name) + ".txt"),获取默认
    :param battle_preset_name: sp检查表对应的battle_list
    :return: sp检查列表,没有则为None
    """

    if battle_preset_name is None:
        file_name = "0_sp_check"
    else:
        file_name = os.path.join(battle_preset_name + "_sp_check")

    path = os.path.join(root_path_0, "battle_presets", file_name + ".txt")

    if os.path.exists(path):
        sp_check_list = get_file_line_number_data(path, return_int_flag=True)
        return sp_check_list
    else:
        return []


# od检查列表
def get_od_check_list(battle_preset_name: str = None) -> list | None:
    """
    获取sp检查列表,如果没有指定文件名("sp_check-" + str(preset_name) + ".txt"),获取默认
    :param battle_preset_name: od检查表对应的battle_list
    :return: sp检查列表,没有则为None
    """

    if battle_preset_name is None:
        file_name = "od_check"
    else:
        file_name = os.path.join(battle_preset_name + "_od_check")

    path = os.path.join(root_path_0, "battle_presets", file_name + ".txt")

    if os.path.exists(path):
        od_check_list = get_file_line_number_data(path, return_int_flag=True)
        return od_check_list
    else:
        return []


def save_text_content_into_txt(text_tkinter, path):
    """将tkinter中text元件的内容内容保存到记事本中"""
    save_text = text_tkinter.get(1.0, 'end')[:-1]  # 不加[:-1]每次会多保存一个换行回车,用久了会爆
    # print(save_text)
    save_file(path, save_text)


def load_txt_content_into_text(text_tkinter, path):
    """将记事本中的内容加载到tkinter中的text元件内"""
    file_read = read_file(path)
    text_tkinter.delete(1.0, 'end')
    text_tkinter.insert(1.0, file_read)


def get_skill_clear_list():
    """获得需要清空技能选择回合的列表"""
    return get_setting_list("skill_clear_set", return_int_flag=True)


def get_quick_settings():
    """获取快捷设置"""

    def get_txt_settings_list(setting_file_path,
                              int_list_flag=False) -> list:
        """
        根据txt文件的路径,获取其中逐行第一个存储的数字的列表
        :param setting_file_path:
        :param int_list_flag:
        :return: settings_list
        """
        file_line_number_data = get_file_line_number_data(setting_file_path, int_list_flag)
        return [item[0] for item in file_line_number_data]

    quick_setting_path = os.path.join(root_path_0, "quick_settings.txt")
    return get_txt_settings_list(quick_setting_path, int_list_flag=False)


def save_quick_settings(save_list):
    quick_setting_path = os.path.join(root_path_0, "quick_settings.txt")
    save_file_line(quick_setting_path, save_list)


def save_setting(
        key,
        value,
        setting_pool=None,
        file_path=setting_path):
    """存入单个数据，文件结构为 {"setting": {...}}"""

    data = {}  # 总根字典

    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = {}

    if setting_pool:
        if setting_pool not in data:
            data[setting_pool] = {}
        data[setting_pool][key] = value

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    else:
        data[key] = value

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)


def load_setting(
        key,
        default=None,
        setting_pool=None,
        file_path=setting_path):
    """读取 setting.json 中指定 key 的值，如果不存在则返回 default"""
    data = {}

    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except (json.JSONDecodeError, ValueError):
                return default

    if setting_pool:  # 设置池内的设置
        if setting_pool in data:
            return data[setting_pool].get(key, default)
        else:
            return default
    else:  # 全局设置
        if key in data:
            return data.get(key, default)
        else:
            return default


if __name__ == '__main__':
    print("测试内容")
    test_settings_path = os.path.join(root_path_0, "battle_presets", "test.txt")
    file_line = read_file_line(test_settings_path)
    print("file_line=", file_line)
    print("battle_list=", output_battle_list("7"))
    print("sp_check_list=", get_sp_check_list())
    print("skill_clear_list=", get_skill_clear_list())
    print("od_check_list=", get_od_check_list())
    print(get_setting_list("start_mode", return_int_flag=True))

    default_setting = {  # 读取program_parameter_presets参数
        # 战斗内外识图频率
        "search_frequency_visionary_spiral": 0.5,
        # 是否调试
        "is_test": False,
        # 战斗内外识图频率
        "search_frequency": 0.5,
        "recognize_button_circle": 0.5,
        # 读取无限循环打分标签识图的自定义匹配度
        "match_tolerance_special_1": 0.95,
        # 一动限时,超出认为被打死
        "action_time_limit": 90,
        # 读取先开od后检测sp时的等待时间  "action_time_limit"
        "click_od_time_before_sp_check": 40,
        # 技能可用性识别阈值
        "skill_available_rcg_thresh": 185,
    }

    save_setting("vitality_use_limit", 12, setting_pool="0")

    # with open(setting_path, 'w', encoding='utf-8') as f:
    # json.dump({"setting": default_setting}, f, indent=4, ensure_ascii=False)
