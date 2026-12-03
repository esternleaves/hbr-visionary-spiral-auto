import os
from pathlib import Path
# 所有识图文件路径字典


def get_root_path():
    """返回该py文件上一级的路径，生成exe后，返回exe所在文件夹的路径"""
    my_path = Path(__file__).resolve()  # 该.py所在目录
    if os.path.exists(my_path.parent.parent):
        return my_path.parent.parent
    else:
        print("路径错误")


root_path = get_root_path()

resource_path = {
    # 文件夹路径
    "root_path": root_path,
    "setting": os.path.join(root_path, "setting.json"),
    "log": os.path.join(root_path, "log.txt"),
    "log_prev": os.path.join(root_path, "log_prev.txt"),
    "score_attack": os.path.join(root_path, "score_attack"),
    # 基本识图模版路径
    "start_action": os.path.join(root_path, "resource", "start_action.png"),
    "change_team": os.path.join(root_path, "resource", "change_team.png"),
    "exit": os.path.join(root_path, "resource", "exit.png"),
    "battle_result": os.path.join(root_path, "resource", "battle_result.png"),  # 战斗奖励结算
    "od_0": os.path.join(root_path, "resource", "od_0.png"),
    "od_1": os.path.join(root_path, "resource", "od_1.png"),
    "od_2": os.path.join(root_path, "resource", "od_2.png"),
    "od_3": os.path.join(root_path, "resource", "od_3.png"),
    # 预设文件路径
}

number_rear_template_path_list = [  # 识图数字模版的地址列表必须10个数字一组,并按顺序排列
]

number_front_template_path_list = [  # 识图数字模版的地址列表必须10个数字一组,并按顺序排列
]

number_od_template_path_list = [
]

for od in range(30):
    od_path = os.path.join(root_path, "resource", "number_od_model", str(od) + ".png")
    number_od_template_path_list.append(od_path)

for sp_f in range(20):
    sp_f_path = os.path.join(root_path, "resource", "number_front_model", str(sp_f) + ".png")
    number_front_template_path_list.append(sp_f_path)

for sp_r in range(20):
    sp_r_path = os.path.join(root_path, "resource", "number_rear_model", str(sp_r) + ".png")
    number_rear_template_path_list.append(sp_r_path)


