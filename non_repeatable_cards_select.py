def get_divided_priority(pool_priority, len_card_active):
    """
    把得到的优先级再分为手牌池和待选池输出
    :param pool_priority:
    :return: [手牌1修正后的编号, 手牌2修正后的编号...],[待选卡牌1修正后的编号, 待选卡牌1修正后的编号...]
    """
    return pool_priority[:len_card_active], pool_priority[len_card_active:]


def get_cards_priority_sequence_number_with_non_repeatable_pools(
        card_active: list,
        card_to_be_selected: list,
        non_repeatable_index_list: list = None,
        max_index: int = 100,
        empty_priority: int = None):
    """
    本函数在基础优先级序号上，对不可重复卡池中非最优的卡牌施加 max_index^2 的罚分，从而降低其优先级。

    max_index为池子索引数/卡牌索引数的上限,必须取一个远大于两者较大值的值,如100,以下以100为例
    所有卡牌都可重复发动时,定义优先级序号:卡牌([卡池编号, 卡池内编号, 卡片类型])优先级序号 =
    卡池编号 * 100 + 卡池内编号,优先级序号越小,优先级越高.卡片类型不用于优先级序号计算
    空卡槽(在card_active和card_to_be_selected中为None,而非[卡池编号, 卡池内编号, 卡片类型])视为一张可重复发动的卡片,不属于任何卡池,
    优先级序号固定为empty_priority(默认为10000,即max_index^2),不可变化.

    当卡池中存在由non_repeatable_index_list索引标记的若干不可重复卡池(卡池中的卡片不可重复,仅取最高者发动)时,获取修正后的优先级序号
    优先级序号修正(罚分,降低优先级)的规则为:
    1：若卡牌为不可重复的待选卡牌，且在手牌+待选牌中同一池子的卡牌中，其优先级序号不是最小值，则进行额外的罚分，其优先级序号+10000。
    2：若卡牌为不可重复的手牌，且手牌中存在超过一张的同一池子卡牌，当在手牌中同一池子的卡牌中，其优先级序号不是最小值，
    则进行额外的罚分，其优先级序号+10000。当手牌中不存在其他同一池子的卡牌时，无论待选卡牌中是否存在同一池子的卡牌，都不对该卡牌进行额外的罚分。

    如果有优先级序号相等的不可重复卡牌,根据上述规则,若该优先级序号需要罚分,则对这些卡牌的优先级序号全部进行罚分,优先级序号+10000(max_index^2)
    若该优先级序号根据上述规则不需要罚分,仅card_active + card_to_be_selected中索引最靠左的一张优先级序号不+10000,其他卡牌罚分+10000
    固定卡牌[-1, -1, None]为一张可重复发动的卡片,优先级序号为-101,且不会出现在待选卡牌中,用于标记不可更换的卡牌.

    :param card_active: 手牌列表:[[手牌1的卡池编号,手牌1的卡池内编号, 手牌1的类型]...],没有卡牌为[]
    :param card_to_be_selected: 待选取卡牌列表:[[待选取卡牌1的卡池编号,待选取卡牌1的卡池内编号, 待选取卡牌1的类型],...],没有卡牌为[]
    :param non_repeatable_index_list: 不可重复池的索引列表,如[0, 2]表示编号为0和2的卡池是不可重复池,[]或None为没有不可重复池
    :param max_index: 池子索引数/卡牌索引数的上限,必须取一个大于两者较大值的值,如100
    :param empty_priority: 空卡槽优先级, 只接受以下两个值:
    1:max_index^2,为None时,内部默认设为max_index^2,该值使程序在尝试发动已被+10000的不可重复卡时,优先留空卡槽,以便于后续刷新卡片;
    2:2*max_index^2,需手动输入,该值使程序在尝试发动已被+10000的不可重复卡时,优先用优先级高的卡填满空卡槽.
    :return: [手牌1修正后的编号, 手牌2修正后的编号...],[待选卡牌1修正后的编号, 待选卡牌2修正后的编号...]
    """

    if non_repeatable_index_list is None:
        non_repeatable_index_list = []
    if empty_priority is None:
        empty_priority = max_index * max_index

    pool_all = list(card_active) + list(card_to_be_selected)
    len_selected = len(card_to_be_selected)
    len_active = len(card_active)

    # 自然优先级,数字越小优先级越高
    pool_priority = [
        None if card is None else card[0] * max_index + card[1]
        for card in pool_all
    ]

    # print("修正前的编号(编号越小,优先级越高)为:", get_divided_priority(pool_priority, len_card_active=len_active))

    if not non_repeatable_index_list:
        # 没有不可重复池,直接返回
        return get_divided_priority(pool_priority, len_card_active=len_active)

    # 遍历每一个可重复池
    for pool_index in non_repeatable_index_list:
        # print("non_repetitive_pool_index=", pool_index)

        non_repetitive_cards = []
        top_priority_card = None
        for card in pool_all:
            if card:
                if card[0] == pool_index:
                    # 卡池编号为该不可重复池编号

                    if top_priority_card is None:
                        top_priority_card = card
                    # 加入该不可重复池
                    non_repetitive_cards.append(card)

                    # 寻找优先级最高的卡片
                    if card[1] < top_priority_card[1]:
                        top_priority_card = card

        non_repetitive_cards_active = []
        top_priority_card_active = None
        for card in card_active:
            if card:
                if card[0] == pool_index:
                    non_repetitive_cards_active.append(card)
                    if top_priority_card_active is None:
                        top_priority_card_active = card
                    if card[1] < top_priority_card_active[1]:
                        top_priority_card_active = card
        # 如果属于该不可重复池的卡片数大于一张
        if len(non_repetitive_cards) > 1:
            print("手牌和待选牌中属于不可重复池", pool_index, "的卡牌为", non_repetitive_cards,
                  ",超过1张,优先级最高的卡牌为", top_priority_card)  # , "其他卡牌编号+10000"
            top_priority_card_index_pool_all = pool_all.index(top_priority_card)

            for i in range(len_selected + len_active):
                # 遍历所有卡池
                if pool_all[i]:
                    if pool_all[i][0] == pool_index and i != top_priority_card_index_pool_all:
                        # 不是卡牌+手牌中优先级最高的卡片
                        if pool_priority[i] >= 0:  # 小于0的卡牌不可变更,空卡槽不可变
                            # 手牌
                            if i < len_active:
                                # 手牌中该池子卡牌大于一张
                                if len(non_repetitive_cards_active) > 1:
                                    top_priority_card_index_pool_active = card_active.index(top_priority_card_active)
                                    if i != top_priority_card_index_pool_active:
                                        pool_priority[i] += max_index * max_index
                                        print("手牌中有卡牌", pool_all[i], "的同池卡牌,且其优先级序号非最高,优先级序号罚分+10000")
                                # 手牌中该池子卡牌仅有一张
                                else:
                                    print("手牌中没有卡牌", pool_all[i], "的同池卡牌,不进行优先级序号罚分")
                            # 待选牌
                            elif i >= len_active:
                                pool_priority[i] += max_index * max_index
                                print("待选卡牌", pool_all[i], "非手牌+待选牌中优先级最高的同池卡牌,优先级序号罚分+10000")

    for i in range(len_selected + len_active):
        # 遍历所有卡池
        if pool_all[i] is None:
            pool_priority[i] = empty_priority

    return get_divided_priority(pool_priority, len_card_active=len_active)


if __name__ == '__main__':
    """selected = [[3, 2], [0, 3], [1, 1], [2, 3], [2, 1]]
    active = [[0, 1], [0, 1], [0, 9], [2, 2], [4, 2], [3, 1], None, None]
    active = [[0, 5], None]

    selected = []
    """

    active = [[0, 1], [0, 1], [0, 9], [2, 2], [4, 2], [3, 1], None, None]
    selected = [[3, 2], [0, 3], [1, 1], [2, 3], [2, 1], [0, 1]]
    print("手牌:", active)
    print("待选卡牌:", selected)
    result = get_cards_priority_sequence_number_with_non_repeatable_pools(
        card_active=active,
        card_to_be_selected=selected,
        non_repeatable_index_list=[0, 2],
        max_index=100,
        empty_priority=None)
    print("修正后的编号(编号越小,优先级越高)为:", result)


"""
def get_cards_priority_sequence_number_with_non_repeatable_pools(
        card_active: list,
        card_to_be_selected: list,
        non_repeatable_index_list: list = None,
        max_index: int = 100,
        empty_priority: int = None):
    if non_repeatable_index_list is None:
        non_repeatable_index_list = []
    if empty_priority is None:
        empty_priority = max_index * max_index

    len_active = len(card_active)
    pool_all = list(card_active) + list(card_to_be_selected)

    # 自然优先级, 数字越小优先级越高; 空卡槽为 None, 后续统一赋 empty_priority
    pool_priority = [
        None if card is None else card[0] * max_index + card[1]
        for card in pool_all
    ]

    if not non_repeatable_index_list:
        return get_divided_priority(pool_priority, len_card_active=len_active)

    penalty = max_index * max_index
    non_repeatable_set = set(non_repeatable_index_list)

    for pool_index in non_repeatable_set:
        # 收集该不可重复池在"手牌"与"全局"中的下标
        active_idx = [
            i for i in range(len_active)
            if pool_all[i] and pool_all[i][0] == pool_index
        ]
        all_idx = [
            i for i in range(len(pool_all))
            if pool_all[i] and pool_all[i][0] == pool_index
        ]

        # 该池在全局只有一张, 无需罚分
        if len(all_idx) <= 1:
            continue

        # 全局最小序号对应的最靠左下标
        top_all = min(all_idx, key=lambda i: pool_priority[i])
        # 手牌内最小序号对应的最靠左下标(手牌为空则为 None)
        top_active = min(active_idx, key=lambda i: pool_priority[i]) if active_idx else None

        for i in all_idx:
            if i == top_all or pool_priority[i] < 0:
                continue  # 全局最优 / 固定卡, 不罚
            if i < len_active:
                # 手牌: 仅当手牌同池 >1 张且非手牌内最优时罚
                if len(active_idx) > 1 and i != top_active:
                    pool_priority[i] += penalty
            else:
                # 待选牌: 全局非最优即罚
                pool_priority[i] += penalty

    # 空卡槽统一赋固定优先级
    for i, card in enumerate(pool_all):
        if card is None:
            pool_priority[i] = empty_priority

    return get_divided_priority(pool_priority, len_card_active=len_active)
"""