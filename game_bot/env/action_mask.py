
###############
# 计算action mask
###############
def update_direction_masks_by_board(board_mask, can_move_arr, item_group_arr, left_mask, right_mask, up_mask, down_mask, board_row_size, board_col_size):
    """
    基于地图信息，更新每个格子的四个方向的mask
    """
    for row in range(board_row_size):
        for col in range(board_col_size):
            idx = row * board_col_size + col
            # 只考虑mask为1且可移动的格子
            if board_mask[row, col] == 1 and can_move_arr[row, col] == 1:
                # 规则：1 当前元素必须可移动，2 被交换的元素也可以移动，3 被交换的元素必须是普通元素或者是道具元素
                # 左
                if col > 0 and board_mask[row, col-1] == 1 and can_move_arr[row, col-1] == 1 and item_group_arr[1, row, col-1] in [1, 2]: 
                    # 这个item_group_arr[1, row, col-1] == 1表示 如果被交换的元素不是普通元素，那么也不行
                    left_mask[idx] = 1
                # 右
                if col < board_col_size - 1 and board_mask[row, col+1] == 1 and can_move_arr[row, col+1] == 1 and item_group_arr[1, row, col+1] in [1, 2]:
                    right_mask[idx] = 1
                # 上
                if row > 0 and board_mask[row-1, col] == 1 and can_move_arr[row-1, col] == 1 and item_group_arr[1, row-1, col] in [1, 2]:
                    up_mask[idx] = 1
                # 下
                if row < board_row_size - 1 and board_mask[row+1, col] == 1 and can_move_arr[row+1, col] == 1 and item_group_arr[1, row+1, col] in [1, 2]:
                    down_mask[idx] = 1

def update_direction_masks_by_elimination_and_tool(item_group_arr, item_type_arr, left_mask, right_mask, up_mask, down_mask, board_row_size, board_col_size):
    """
    这里的逻辑是把无效的action置0；
    同时考虑三消和是否是道具的情况，并且为了减少动作空间，只考虑当前元素是否是道具，和当前元素交换到边上以后，能不能和周围元素组成三消。
    还需要考虑top层是不是有元素会压住middle层。如果middle层的元素被top层压住无法组合进行消除，那么就无法交换。
    但如果当前元素是道具，则可以直接交换，不需要考虑是否被压住。
    """
    arr = item_type_arr['item_type_arr'].reshape(3, board_row_size, board_col_size)
    top = arr[0]
    middle = arr[1]

    for row in range(board_row_size):
        for col in range(board_col_size):
            idx = row * board_col_size + col
            if item_group_arr[1, row, col] not in [1, 2] or top[row, col] != 0:
                # 如果不是普通元素、不是道具元素不能消除, 或者top有元素则也无法消除
                left_mask[idx] = 0
                right_mask[idx] = 0
                up_mask[idx] = 0
                down_mask[idx] = 0
                continue

            # 普通元素，必须能三消才允许交换，道具元素不需要考虑三消
            if item_group_arr[1, row, col] == 1: # 当前元素可以交换
                if left_mask[idx] and not can_eliminate_after_swap(middle, row, col, row, col-1, top, item_group_arr):
                        left_mask[idx] = 0
                if right_mask[idx] and not can_eliminate_after_swap(middle, row, col, row, col+1, top, item_group_arr):
                        right_mask[idx] = 0
                if up_mask[idx] and not can_eliminate_after_swap(middle, row, col, row-1, col, top, item_group_arr):
                        up_mask[idx] = 0
                if down_mask[idx] and not can_eliminate_after_swap(middle, row, col, row+1, col, top, item_group_arr):
                        down_mask[idx] = 0

def can_eliminate_after_swap(board, row1, col1, row2, col2, top, item_group_arr):
    """
    检查交换(row1, col1)和(row2, col2)后，是否能形成3连或4方块，且组成三消的元素上方top层不能有元素压住
    row1,col1是当前操作元素，row2,col2是被交换的元素.
    board: 2D numpy数组，元素类型
    top: 2D numpy数组，top层元素（可为None，兼容老用法）
    """

    if board[row1, col1] == board[row2, col2]:
        # 相同元素不能交换
        return False

    # 如果被交换的元素不是1或者2，那么也不行
    if item_group_arr[1, row2, col2] not in [1, 2]:
        return False

    temp = board[row1, col1]
    board[row1, col1] = board[row2, col2]
    board[row2, col2] = temp

    # 检查横向
    val = board[row2, col2]
    horizontal = [(row2, col2)]
    r = 3 # 半径
    # 向左
    for d in range(1, r):
        nc = col2 - d
        if nc < 0 or board[row2, nc] != val:
            break
        horizontal.append((row2, nc))
    # 向右
    for d in range(1, r):
        nc = col2 + d
        if nc >= board.shape[1] or board[row2, nc] != val:
            break
        horizontal.append((row2, nc))
    if len(horizontal) >= 3:
        for r, c in horizontal:
            if top[r, c] != 0:
                # 有被压住
                board[row2, col2] = board[row1, col1]
                board[row1, col1] = temp
                return False

        board[row2, col2] = board[row1, col1]
        board[row1, col1] = temp
        return True

    # 检查纵向
    vertical = [(row2, col2)]
    for d in range(1, r):
        nr = row2 - d
        if nr < 0 or board[nr, col2] != val:
            break
        vertical.append((nr, col2))
    for d in range(1, r):
        nr = row2 + d
        if nr >= board.shape[0] or board[nr, col2] != val:
            break
        vertical.append((nr, col2))
    if len(vertical) >= 3:
        for r, c in vertical:
            if top[r, c] != 0:
                board[row2, col2] = board[row1, col1]
                board[row1, col1] = temp
                return False
        board[row2, col2] = board[row1, col1]
        board[row1, col1] = temp
        return True

    # 检查4方块
    for dr, dc in [(0,0), (-1,0), (0,-1), (-1,-1)]:
        try:
            if (row2+dr >= 0 and col2+dc >= 0 and
                row2+dr+1 < board.shape[0] and col2+dc+1 < board.shape[1]):
                v = board[row2+dr, col2+dc]
                if v == val and \
                    board[row2+dr+1, col2+dc] == val and \
                    board[row2+dr, col2+dc+1] == val and \
                    board[row2+dr+1, col2+dc+1] == val:
                    if top is not None:
                        coords = [
                            (row2+dr, col2+dc),
                            (row2+dr+1, col2+dc),
                            (row2+dr, col2+dc+1),
                            (row2+dr+1, col2+dc+1)
                        ]
                        for r, c in coords:
                            if top[r, c] != 0:
                                board[row2, col2] = board[row1, col1]
                                board[row1, col1] = temp
                                return False
                    board[row2, col2] = board[row1, col1]
                    board[row1, col1] = temp
                    return True
        except:
            continue
    board[row2, col2] = board[row1, col1]
    board[row1, col1] = temp
    return False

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