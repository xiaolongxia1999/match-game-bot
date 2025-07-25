
###############
# 计算action mask
###############
def update_direction_masks_by_board(board_mask, can_move_arr, left_mask, right_mask, up_mask, down_mask, board_row_size, board_col_size):
    """
    基于地图信息，更新每个格子的四个方向的mask
    """
    for row in range(board_row_size):
        for col in range(board_col_size):
            idx = row * board_col_size + col
            # 只考虑mask为1且可移动的格子
            if board_mask[row, col] == 1 and can_move_arr[row, col] == 1:
                # 左
                if col > 0 and board_mask[row, col-1] == 1 and can_move_arr[row, col-1] == 1:
                    left_mask[idx] = 1
                # 右
                if col < board_col_size - 1 and board_mask[row, col+1] == 1 and can_move_arr[row, col+1] == 1:
                    right_mask[idx] = 1
                # 上
                if row > 0 and board_mask[row-1, col] == 1 and can_move_arr[row-1, col] == 1:
                    up_mask[idx] = 1
                # 下
                if row < board_row_size - 1 and board_mask[row+1, col] == 1 and can_move_arr[row+1, col] == 1:
                    down_mask[idx] = 1

def update_direction_masks_by_elimination_and_tool(item_group_arr, item_type_arr_middle, left_mask, right_mask, up_mask, down_mask, board_row_size, board_col_size):
    """
    同时考虑三消和是否是道具的情况，并且为了减少动作空间，只考虑当前元素是否是道具，和当前元素交换到边上以后，能不能和周围元素组成三消。
    """
    for row in range(board_row_size):
        for col in range(board_col_size):
            idx = row * board_col_size + col
            if item_group_arr[1, row, col] not in [1, 2]:
                # 如果不是普通元素、不是道具元素不能消除
                left_mask[idx] = 0
                right_mask[idx] = 0
                up_mask[idx] = 0
                down_mask[idx] = 0
                continue

            # 检查左侧是否越界
            if left_mask[idx]:
                if (col - 1 < 0 or not can_eliminate_after_swap(item_type_arr_middle, row, col, row, col-1)) and item_group_arr[1, row, col] != 2:
                    # 如果不能交换消除并且不是道具就设置为0，如果不能交换消除但是是道具就不设置为0，因为道具可以交换消除
                    left_mask[idx] = 0
            # 检查右侧是否越界
            if right_mask[idx]:
                if col + 1 >= board_col_size or not can_eliminate_after_swap(item_type_arr_middle, row, col, row, col+1) and item_group_arr[1, row, col] != 2:
                    right_mask[idx] = 0
            # 检查上方是否越界
            if up_mask[idx]:
                if row - 1 < 0 or not can_eliminate_after_swap(item_type_arr_middle, row, col, row-1, col) and item_group_arr[1, row, col] != 2:
                    up_mask[idx] = 0
            # 检查下方是否越界
            if down_mask[idx]:
                if row + 1 >= board_row_size or not can_eliminate_after_swap(item_type_arr_middle, row, col, row+1, col) and item_group_arr[1, row, col] != 2:
                    down_mask[idx] = 0

def can_eliminate_after_swap(board, row1, col1, row2, col2):
    """
    检查交换(row1, col1)和(row2, col2)后，是否能形成3连或4方块
    row1,col1是当前操作元素，row2,col2是被交换的元素.
    所有这是一个镜像问题，为了减少动作空间，只考虑（row1,col1）挪到（row2, col2)后，能不能和周围元素组成组合进行消除。
    board: 2D numpy数组，元素类型

    """
    # 只交换两个点，不 copy
    if (row1, col1) == (row2, col2):
        raise ValueError("row1, col1和row2, col2不能相同")
    # 元素值相同不能交换
    if board[row1, col1] == board[row2, col2]:
        return False

    temp = board[row1, col1]
    board[row1, col1] = board[row2, col2]
    board[row2, col2] = temp

    result = check_line(board, row2, col2) 

    # 还原
    board[row2, col2] = board[row1, col1]
    board[row1, col1] = temp
    return result 

def count_same(board, r, c, dr, dc, max_range=3):
    """统计(r, c)位置在指定方向上与自身相同的连续元素数量（不包括自身）"""
    val = board[r, c]
    count = 0  # 不包含自身
    for offset in range(1, max_range+1):
        nr, nc = r + dr * offset, c + dc * offset
        if nr < 0 or nr >= board.shape[0] or nc < 0 or nc >= board.shape[1]:
            break
        if board[nr, nc] != val:
            break
        count += 1
    return count

def check_line(board, r, c):
    val = board[r, c]
    # 横向检测
    horizontal_count = 1 + count_same(board, r, c, 0, -1) + count_same(board, r, c, 0, 1)
    if horizontal_count >= 3:
        return True

    # 纵向检测
    vertical_count = 1 + count_same(board, r, c, -1, 0) + count_same(board, r, c, 1, 0)
    if vertical_count >= 3:
        return True

    # 检查4方块
    for dr, dc in [(0,0), (-1,0), (0,-1), (-1,-1)]:
        try:
            if (r+dr >= 0 and c+dc >= 0 and
                r+dr+1 < board.shape[0] and c+dc+1 < board.shape[1]):
                v = board[r+dr, c+dc]
                if v == val and \
                    board[r+dr+1, c+dc] == val and \
                    board[r+dr, c+dc+1] == val and \
                    board[r+dr+1, c+dc+1] == val:
                    return True
        except:
            continue
    return False    


def update_direction_mask_for_tool_swap(item_group_arr, left_mask, right_mask, up_mask, down_mask, row_size, col_size):
    """
    如果两个元素都是道具，可以交换，更新mask
    道具编码为2（与click_mask一致）
    """
    for r in range(row_size):
        for c in range(col_size):
            idx = r * col_size + c
            if item_group_arr[1, r, c] == 2:
                # 左
                if c > 0 and item_group_arr[1, r, c-1] == 2:
                    left_mask[idx] = 1
                # 右
                if c < col_size - 1 and item_group_arr[1, r, c+1] == 2:
                    right_mask[idx] = 1
                # 上
                if r > 0 and item_group_arr[1, r-1, c] == 2:
                    up_mask[idx] = 1
                # 下
                if r < row_size - 1 and item_group_arr[1, r+1, c] == 2:
                    down_mask[idx] = 1