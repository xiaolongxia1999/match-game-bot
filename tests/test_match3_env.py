import numpy as np
import pytest
from game_bot.env.action_mask import (
    can_eliminate_after_swap,
    check_line,
    update_direction_masks_by_board,
    update_direction_masks_by_elimination
)

from game_bot.env.match3_env import Match3JsonExtractor
import json
from pprint import pprint


def test_can_eliminate_after_swap_horizontal():
    board = np.array([
        [1, 2, 2],
        [1, 1, 2],
        [2, 1, 2]
    ])
    assert not can_eliminate_after_swap(board.copy(), 1, 0, 1, 1)
    assert not can_eliminate_after_swap(board.copy(), 1, 1, 1, 2)
    assert not can_eliminate_after_swap(board.copy(), 0, 1, 1, 1)

def test_can_eliminate_after_swap_vertical():
    board = np.array([
        [1, 2, 1],
        [1, 1, 5],
        [5, 5, 3]
    ])

    assert can_eliminate_after_swap(board.copy(), 0, 1, 1, 1)
    assert can_eliminate_after_swap(board.copy(), 1, 2, 2, 2)
    assert not can_eliminate_after_swap(board.copy(), 1, 1, 2, 1)

def test_can_eliminate_after_swap_square():
    board = np.array([
        [1, 1, 2],
        [1, 1, 2],
        [2, 2, 2]
    ])
    assert can_eliminate_after_swap(board.copy(), 0, 2, 1, 2)

def test_check_line_horizontal():
    board = np.array([
        [1, 1, 1],
        [0, 2, 2]
    ])
    assert check_line(board, 0, 1)

def test_check_line_vertical():
    board = np.array([
        [2, 1],
        [2, 1],
        [2, 0]
    ])
    assert check_line(board, 1, 0)

def test_check_line_square():
    board = np.array([
        [3, 3],
        [3, 3]
    ])
    assert check_line(board, 0, 0)

def test_update_direction_masks_by_board():
    board_mask = np.ones((3, 3), dtype=int)
    can_move_arr = np.ones((3, 3), dtype=int)
    left_mask = np.zeros(9, dtype=int)
    right_mask = np.zeros(9, dtype=int)
    up_mask = np.zeros(9, dtype=int)
    down_mask = np.zeros(9, dtype=int)
    update_direction_masks_by_board(board_mask, can_move_arr, left_mask, right_mask, up_mask, down_mask, 3, 3)
    idx = 1 * 3 + 1
    assert left_mask[idx] == 1
    assert right_mask[idx] == 1
    assert up_mask[idx] == 1
    assert down_mask[idx] == 1

def test_update_direction_masks_by_elimination():
    item_type_arr_middle = np.array([
        [1, 2, 1],
        [3, 1, 3],
        [1, 4, 1]
    ])
    left_mask = np.ones(9, dtype=int)
    right_mask = np.ones(9, dtype=int)
    up_mask = np.ones(9, dtype=int)
    down_mask = np.ones(9, dtype=int)
    update_direction_masks_by_elimination(item_type_arr_middle, left_mask, right_mask, up_mask, down_mask, 3, 3)
    print(left_mask.reshape(3, 3), right_mask.reshape(3, 3), up_mask.reshape(3, 3), down_mask.reshape(3, 3))
    assert left_mask.sum() == 2
    assert right_mask.sum() == 2
    assert up_mask.sum() == 2
    assert down_mask.sum() == 2

def test_match3_json_extractor():
    # 用户提供的json样例
    json_str = '''
    {"data": {"randSend": 0, "info": {"leftStep": 30, "targets": {"1021": 29}, "middleItems": [
        {"row": 0, "col": 0, "itemType": 1003, "canMove": true},
        {"row": 0, "col": 1, "itemType": 1002, "canMove": true},
        {"row": 0, "col": 2, "itemType": 1001, "canMove": true},
        {"row": 0, "col": 3, "itemType": 1003, "canMove": true},
        {"row": 0, "col": 4, "itemType": 1001, "canMove": true},
        {"row": 0, "col": 5, "itemType": 1002, "canMove": true},
        {"row": 0, "col": 6, "itemType": 1003, "canMove": true},
        {"row": 1, "col": 0, "itemType": 1021, "canMove": false},
        {"row": 1, "col": 1, "itemType": 1021, "canMove": false},
        {"row": 1, "col": 2, "itemType": 1021, "canMove": false},
        {"row": 1, "col": 3, "itemType": 1021, "canMove": false},
        {"row": 1, "col": 4, "itemType": 1021, "canMove": false},
        {"row": 1, "col": 5, "itemType": 1021, "canMove": false},
        {"row": 1, "col": 6, "itemType": 1021, "canMove": false},
        {"row": 2, "col": 0, "itemType": 1021, "canMove": false},
        {"row": 2, "col": 1, "itemType": 1021, "canMove": false},
        {"row": 2, "col": 2, "itemType": 1003, "canMove": true},
        {"row": 2, "col": 3, "itemType": 1001, "canMove": true},
        {"row": 2, "col": 4, "itemType": 1003, "canMove": true},
        {"row": 2, "col": 5, "itemType": 1021, "canMove": false},
        {"row": 2, "col": 6, "itemType": 1021, "canMove": false},
        {"row": 3, "col": 0, "itemType": 1021, "canMove": false},
        {"row": 3, "col": 1, "itemType": 1021, "canMove": false},
        {"row": 3, "col": 2, "itemType": 1001, "canMove": true},
        {"row": 3, "col": 3, "itemType": 1003, "canMove": true},
        {"row": 3, "col": 4, "itemType": 1001, "canMove": true},
        {"row": 3, "col": 5, "itemType": 1021, "canMove": false},
        {"row": 3, "col": 6, "itemType": 1021, "canMove": false},
        {"row": 4, "col": 0, "itemType": 1021, "canMove": false},
        {"row": 4, "col": 1, "itemType": 1021, "canMove": false},
        {"row": 4, "col": 2, "itemType": 1021, "canMove": false},
        {"row": 4, "col": 3, "itemType": 1021, "canMove": false},
        {"row": 4, "col": 4, "itemType": 1021, "canMove": false},
        {"row": 4, "col": 5, "itemType": 1021, "canMove": false},
        {"row": 4, "col": 6, "itemType": 1021, "canMove": false},
        {"row": 5, "col": 0, "itemType": 1021, "canMove": false},
        {"row": 5, "col": 1, "itemType": 1021, "canMove": false},
        {"row": 5, "col": 2, "itemType": 1021, "canMove": false},
        {"row": 5, "col": 3, "itemType": 1021, "canMove": false},
        {"row": 5, "col": 4, "itemType": 1021, "canMove": false},
        {"row": 5, "col": 5, "itemType": 1021, "canMove": false},
        {"row": 5, "col": 6, "itemType": 1021, "canMove": false}
      ], "bottomItems": [
        {"row": 0, "col": 0, "itemType": 0, "canMove": true},
        {"row": 0, "col": 1, "itemType": 0, "canMove": true},
        {"row": 0, "col": 2, "itemType": 0, "canMove": true},
        {"row": 0, "col": 3, "itemType": 0, "canMove": true},
        {"row": 0, "col": 4, "itemType": 0, "canMove": true},
        {"row": 0, "col": 5, "itemType": 0, "canMove": true},
        {"row": 0, "col": 6, "itemType": 0, "canMove": true},
        {"row": 1, "col": 0, "itemType": 0, "canMove": true},
        {"row": 1, "col": 1, "itemType": 0, "canMove": true},
        {"row": 1, "col": 2, "itemType": 0, "canMove": true},
        {"row": 1, "col": 3, "itemType": 0, "canMove": true},
        {"row": 1, "col": 4, "itemType": 0, "canMove": true},
        {"row": 1, "col": 5, "itemType": 0, "canMove": true},
        {"row": 1, "col": 6, "itemType": 0, "canMove": true},
        {"row": 2, "col": 0, "itemType": 0, "canMove": true},
        {"row": 2, "col": 1, "itemType": 0, "canMove": true},
        {"row": 2, "col": 2, "itemType": 0, "canMove": true},
        {"row": 2, "col": 3, "itemType": 0, "canMove": true},
        {"row": 2, "col": 4, "itemType": 0, "canMove": true},
        {"row": 2, "col": 5, "itemType": 0, "canMove": true},
        {"row": 2, "col": 6, "itemType": 0, "canMove": true},
        {"row": 3, "col": 0, "itemType": 0, "canMove": true},
        {"row": 3, "col": 1, "itemType": 0, "canMove": true},
        {"row": 3, "col": 2, "itemType": 0, "canMove": true},
        {"row": 3, "col": 3, "itemType": 0, "canMove": true},
        {"row": 3, "col": 4, "itemType": 0, "canMove": true},
        {"row": 3, "col": 5, "itemType": 0, "canMove": true},
        {"row": 3, "col": 6, "itemType": 0, "canMove": true},
        {"row": 4, "col": 0, "itemType": 0, "canMove": true},
        {"row": 4, "col": 1, "itemType": 0, "canMove": true},
        {"row": 4, "col": 2, "itemType": 0, "canMove": true},
        {"row": 4, "col": 3, "itemType": 0, "canMove": true},
        {"row": 4, "col": 4, "itemType": 0, "canMove": true},
        {"row": 4, "col": 5, "itemType": 0, "canMove": true},
        {"row": 4, "col": 6, "itemType": 0, "canMove": true},
        {"row": 5, "col": 0, "itemType": 0, "canMove": true},
        {"row": 5, "col": 1, "itemType": 0, "canMove": true},
        {"row": 5, "col": 2, "itemType": 0, "canMove": true},
        {"row": 5, "col": 3, "itemType": 0, "canMove": true},
        {"row": 5, "col": 4, "itemType": 0, "canMove": true},
        {"row": 5, "col": 5, "itemType": 0, "canMove": true},
        {"row": 5, "col": 6, "itemType": 0, "canMove": true}
      ], "topItems": [
        {"row": 0, "col": 0, "itemType": 0, "canMove": true},
        {"row": 0, "col": 1, "itemType": 0, "canMove": true},
        {"row": 0, "col": 2, "itemType": 0, "canMove": true},
        {"row": 0, "col": 3, "itemType": 0, "canMove": true},
        {"row": 0, "col": 4, "itemType": 0, "canMove": true},
        {"row": 0, "col": 5, "itemType": 0, "canMove": true},
        {"row": 0, "col": 6, "itemType": 0, "canMove": true},
        {"row": 1, "col": 0, "itemType": 0, "canMove": true},
        {"row": 1, "col": 1, "itemType": 0, "canMove": true},
        {"row": 1, "col": 2, "itemType": 0, "canMove": true},
        {"row": 1, "col": 3, "itemType": 0, "canMove": true},
        {"row": 1, "col": 4, "itemType": 0, "canMove": true},
        {"row": 1, "col": 5, "itemType": 0, "canMove": true},
        {"row": 1, "col": 6, "itemType": 0, "canMove": true},
        {"row": 2, "col": 0, "itemType": 0, "canMove": true},
        {"row": 2, "col": 1, "itemType": 0, "canMove": true},
        {"row": 2, "col": 2, "itemType": 0, "canMove": true},
        {"row": 2, "col": 3, "itemType": 0, "canMove": true},
        {"row": 2, "col": 4, "itemType": 0, "canMove": true},
        {"row": 2, "col": 5, "itemType": 0, "canMove": true},
        {"row": 2, "col": 6, "itemType": 0, "canMove": true},
        {"row": 3, "col": 0, "itemType": 0, "canMove": true},
        {"row": 3, "col": 1, "itemType": 0, "canMove": true},
        {"row": 3, "col": 2, "itemType": 0, "canMove": true},
        {"row": 3, "col": 3, "itemType": 0, "canMove": true},
        {"row": 3, "col": 4, "itemType": 0, "canMove": true},
        {"row": 3, "col": 5, "itemType": 0, "canMove": true},
        {"row": 3, "col": 6, "itemType": 0, "canMove": true},
        {"row": 4, "col": 0, "itemType": 0, "canMove": true},
        {"row": 4, "col": 1, "itemType": 0, "canMove": true},
        {"row": 4, "col": 2, "itemType": 0, "canMove": true},
        {"row": 4, "col": 3, "itemType": 0, "canMove": true},
        {"row": 4, "col": 4, "itemType": 0, "canMove": true},
        {"row": 4, "col": 5, "itemType": 0, "canMove": true},
        {"row": 4, "col": 6, "itemType": 0, "canMove": true},
        {"row": 5, "col": 0, "itemType": 0, "canMove": true},
        {"row": 5, "col": 1, "itemType": 0, "canMove": true},
        {"row": 5, "col": 2, "itemType": 0, "canMove": true},
        {"row": 5, "col": 3, "itemType": 0, "canMove": true},
        {"row": 5, "col": 4, "itemType": 0, "canMove": true},
        {"row": 5, "col": 5, "itemType": 0, "canMove": true},
        {"row": 5, "col": 6, "itemType": 0, "canMove": true}
      ], "matchGameStatus": 0, "itemClearCount": 0, "skillCreateCount": 0}}, "code": 200, "message": null, "errors": null}
    '''
    obs = json.loads(json_str)

    # 测试目标字典
    targets = Match3JsonExtractor.get_targets_dict(obs)
    assert isinstance(targets, dict)
    assert "1021" in targets
    assert targets["1021"] == 29

    # 测试middleItems
    middle_items = Match3JsonExtractor.get_middle_items(obs)
    assert isinstance(middle_items, list)
    assert len(middle_items) > 0
    assert middle_items[0]["itemType"] == 1003

    # 测试topItems
    top_items = Match3JsonExtractor.get_top_items(obs)
    assert isinstance(top_items, list)
    assert len(top_items) > 0
    assert top_items[0]["itemType"] == 0

    # 测试bottomItems
    bottom_items = Match3JsonExtractor.get_bottom_items(obs)
    assert isinstance(bottom_items, list)
    assert len(bottom_items) > 0
    assert bottom_items[0]["itemType"] == 0

    # 测试leftStep
    left_step = Match3JsonExtractor.get_left_steps(obs)
    assert left_step == 30

    # 测试matchGameStatus
    match_status = Match3JsonExtractor.get_match_game_status(obs)
    assert match_status == 0

    # 测试itemClearCount
    item_clear_count = Match3JsonExtractor.get_item_clear_count(obs)
    assert item_clear_count == 0

    # 测试skillCreateCount
    skill_create_count = Match3JsonExtractor.get_skill_create_count(obs)
    assert skill_create_count == 0

    # 测试get_all_items
    all_items = Match3JsonExtractor.get_all_items(obs)
    # pprint(f">>>>>> all_items: {all_items}")
    print(f"all_items.keys(): {all_items.keys()}")
    assert set(all_items.keys()) == {"top", "middle", "bottom"}
    assert len(all_items["middle"]) == len(middle_items)
    assert len(all_items["top"]) == len(top_items)
    assert len(all_items["bottom"]) == len(bottom_items)

    # # 测试get_item_type_arr
    # item_types = Match3JsonExtractor.get_item_type_arr(obs, layer="middle")
    # print(f">>>>> item_types: {item_types}")
    # assert isinstance(item_types, list)
    # assert item_types[0] == 1003

    # # 测试get_can_move_arr
    # can_move_arr = Match3JsonExtractor.get_can_move_arr(obs, layer="middle")
    # assert isinstance(can_move_arr, list)
    # assert can_move_arr[0] is True
