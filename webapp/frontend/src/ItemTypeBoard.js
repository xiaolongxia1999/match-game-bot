import React, { useState } from 'react';
import { Tooltip } from 'antd';

// 元素类型映射表（可根据实际补全）
const ITEM_TYPE_MAP = {
  0: '空白',
  1: '普通1',
  2: '普通2',
  3: '普通3',
  4: '普通4',
  5: '普通5',
  // 6: '特殊1',
  7: '道具1',
  8: '道具2',
  9: '道具3',
  10: '道具4',
  11: '道具5',
  // 12: '特殊',
  // 13: '特殊',
  // 14: '特殊',
  // 15: '特殊1',
  // 16: '特殊2',
  // 17: '特殊3',
  // 18: '特殊4',
  // 19: '特殊5',
  // 20: '特殊6',
  // ...可继续补全
};

const GROUP_MAP = {
  0: '空白',
  1: '普通',
  2: '道具',
  3: '特殊',
  4: '其他'
};
const GROUP_COLORS = ['#fff', '#8bc34a', '#ff9800', '#2196f3', '#e91e63', '#bdbdbd'];
function getGroupColor(idx) {
  return GROUP_COLORS[idx % GROUP_COLORS.length];
}

// 低饱和度的柔和色彩
const COLORS = [
  '#ffffff', // 白
  '#e57373', // 柔和红
  '#aed581', // 柔和绿
  '#90caf9', // 柔和蓝
  '#fff59d', // 柔和黄
  '#b2ebf2', // 柔和青
  '#ce93d8', // 柔和紫
  '#bdbdbd', // 灰
  '#f3e5f5', // 淡紫
  '#ffe0b2', // 淡橙
  '#c5e1a5', // 淡绿
  '#b3e5fc', // 淡蓝
  '#fff9c4', // 淡黄
  '#b2dfdb', // 淡青
  '#d1c4e9', // 淡紫
  '#e0e0e0', // 浅灰
  '#eeeeee', // 更浅灰
  '#ffccbc', // 淡粉橙
  '#d7ccc8', // 淡棕
  '#bbdefb', // 更淡蓝
  '#e6ee9c', // 柔和黄绿
  '#f8bbd0', // 柔和粉
  '#f5f5f5', // 极浅灰
  '#ffe082', // 柔和橙
  '#dcedc8', // 柔和浅绿
  '#f0f4c3', // 柔和浅黄
  '#cfd8dc', // 柔和蓝灰
  '#f9fbe7', // 柔和黄白
  '#fbe9e7', // 柔和橙白
  '#e3f2fd', // 柔和蓝白
  '#ede7f6', // 柔和紫白
  '#e0f2f1', // 柔和青白
  '#f1f8e9', // 柔和绿白
  '#fce4ec', // 柔和粉白
  '#f3e5f5', // 柔和紫白
  '#e8eaf6', // 柔和蓝白
  '#f5f5f5', // 极浅灰
  '#fffde7', // 柔和黄白
  '#e0f7fa', // 柔和青白
  '#f9fbe7', // 柔和黄白
  '#fbe9e7', // 柔和橙白
  '#e3f2fd', // 柔和蓝白
  '#ede7f6', // 柔和紫白
  '#f3e5f5', // 柔和紫白
  '#e0f2f1', // 柔和青白
  '#f1f8e9', // 柔和绿白
  '#fce4ec', // 柔和粉白
  '#757575', // 深灰
  '#cfd8dc', // 柔和蓝灰
  '#f5f5f5', // 极浅灰
  '#fffde7', // 柔和黄白
  '#e0f7fa', // 柔和青白
  '#f9fbe7', // 柔和黄白
  '#fbe9e7', // 柔和橙白
  '#e3f2fd', // 柔和蓝白
  '#ede7f6', // 柔和紫白
  '#f3e5f5', // 柔和紫白
  '#e0f2f1', // 柔和青白
  '#f1f8e9', // 柔和绿白
  '#fce4ec', // 柔和粉白
  '#f3e5f5', // 柔和紫白
  '#e8eaf6', // 柔和蓝白
  '#f5f5f5', // 极浅灰
  '#fffde7', // 柔和黄白
  '#e0f7fa', // 柔和青白
  '#f9fbe7', // 柔和黄白
  '#fbe9e7', // 柔和橙白
  '#e3f2fd', // 柔和蓝白
  '#ede7f6', // 柔和紫白
  '#f3e5f5', // 柔和紫白
  '#e0f2f1', // 柔和青白
  '#f1f8e9', // 柔和绿白
  '#fce4ec', // 柔和粉白
  '#f3e5f5', // 柔和紫白
  '#e8eaf6', // 柔和蓝白
  '#f5f5f5', // 极浅灰
  '#fffde7', // 柔和黄白
  '#e0f7fa', // 柔和青白
  '#f9fbe7', // 柔和黄白
  '#fbe9e7', // 柔和橙白
  '#e3f2fd', // 柔和蓝白
  '#ede7f6', // 柔和紫白
  '#f3e5f5', // 柔和紫白
  '#e0f2f1', // 柔和青白
  '#f1f8e9', // 柔和绿白
  '#fce4ec', // 柔和粉白
  '#f3e5f5', // 柔和紫白
  '#e8eaf6', // 柔和蓝白
  '#f5f5f5', // 极浅灰
  '#fffde7', // 柔和黄白
  '#e0f7fa', // 柔和青白
  '#f9fbe7', // 柔和黄白
  '#fbe9e7', // 柔和橙白
  '#e3f2fd', // 柔和蓝白
  '#ede7f6', // 柔和紫白
  '#f3e5f5', // 柔和紫白
  '#e0f2f1', // 柔和青白
  '#f1f8e9', // 柔和绿白
  '#fce4ec', // 柔和粉白
  '#f3e5f5', // 柔和紫白
  '#e8eaf6', // 柔和蓝白
  '#f5f5f5', // 极浅灰
  '#fffde7', // 柔和黄白
];
function getColor(idx) { return COLORS[idx % COLORS.length]; }
const LAYER_NAMES = ['top', 'middle', 'bottom'];

export default function ItemTypeBoard({ itemTypeArr, itemGroupArr, row = 11, col = 9, layer = 3, action, actionMask }) {
  const [currentLayer, setCurrentLayer] = useState(1);
  if (!itemTypeArr) return null;
  // 还原为3D数组
  const arr = [], groupArr = [];
  for (let l = 0; l < layer; l++) {
    arr.push([]);
    groupArr.push([]);
    for (let r = 0; r < row; r++) {
      arr[l].push(itemTypeArr.slice(l * row * col + r * col, l * row * col + (r + 1) * col));
      if (itemGroupArr) {
        groupArr[l].push(itemGroupArr.slice(l * row * col + r * col, l * row * col + (r + 1) * col));
      }
    }
  }

  // 解析 actionMask，shape: (row*col*5,)
  // 5种操作：点击=0,左=1,右=2,上=3,下=4
  let maskArr = null;
  if (actionMask && Array.isArray(actionMask) && actionMask.length === row * col * 5) {
    maskArr = [];
    for (let r = 0; r < row; r++) {
      maskArr.push([]);
      for (let c = 0; c < col; c++) {
        // 取出该格子的5个操作mask
        const base = (r * col + c) * 5;
        maskArr[r].push(actionMask.slice(base, base + 5));
      }
    }
  }
  const OP_NAMES = ['点击', '左移', '右移', '上移', '下移'];

  // 计算移动终点
  let moveFrom = null, moveTo = null;
  if (action && typeof action.row === 'number' && typeof action.col === 'number') {
    moveFrom = { row: action.row, col: action.col };
    if (action.operation_name === '下移') moveTo = { row: action.row + 1, col: action.col };
    else if (action.operation_name === '上移') moveTo = { row: action.row - 1, col: action.col };
    else if (action.operation_name === '左移') moveTo = { row: action.row, col: action.col - 1 };
    else if (action.operation_name === '右移') moveTo = { row: action.row, col: action.col + 1 };
    // 可扩展其他操作
  }
  return (
    <div style={{ display: 'flex', gap: 32 }}>
      {/* item_type_arr 棋盘 */}
      <div>
        <div style={{ marginBottom: 8 }}>
          {LAYER_NAMES.map((name, idx) => (
            <button
              key={name}
              style={{
                marginRight: 8,
                background: currentLayer === idx ? '#1890ff' : '#eee',
                color: currentLayer === idx ? '#fff' : '#000',
                border: 'none',
                borderRadius: 4,
                padding: '4px 12px',
                cursor: 'pointer',
              }}
              onClick={() => setCurrentLayer(idx)}
            >
              {name}
            </button>
          ))}
        </div>
        <table style={{ borderCollapse: 'collapse', margin: '0 auto' }}>
          <tbody>
            {arr[currentLayer].map((rowArr, r) => (
              <tr key={r}>
                {rowArr.map((cell, c) => {
                  // 判断是否为移动起点或终点
                  let highlight = false;
                  if (moveFrom && moveFrom.row === r && moveFrom.col === c) highlight = 'from';
                  if (moveTo && moveTo.row === r && moveTo.col === c) highlight = 'to';
                  // 判断 action mask
                  let maskOps = maskArr ? maskArr[r][c] : null;
                  let maskActive = maskOps && maskOps.some(v => v);
                  let maskTip = maskOps ? maskOps.map((v, i) => v ? OP_NAMES[i] : null).filter(Boolean).join('、') : '';
                  return (
                    <td
                      key={c}
                      style={{
                        width: 32, height: 32,
                        background: getColor(cell),
                        border: highlight ? (highlight === 'from' ? '2px solid red' : '2px dashed red') : maskActive ? '3px solid #00ff00' : '1px solid #ccc',
                        textAlign: 'center',
                        fontSize: 12,
                        cursor: 'pointer',
                        padding: 0,
                        position: 'relative',
                        boxShadow: maskActive ? '0 0 8px #00ff00' : 'none',
                      }}
                    >
                      <Tooltip title={`(${r},${c}) 类型: ${ITEM_TYPE_MAP[cell] || cell} (编号:${cell})` + (maskTip ? `\n可行动作: ${maskTip}` : '')}>
                        <span style={{ display: 'inline-block', width: '100%', height: '100%' }}>
                          {ITEM_TYPE_MAP[cell] || cell}
                        </span>
                      </Tooltip>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
        <div style={{ textAlign: 'center', marginTop: 8, fontWeight: 'bold' }}>item_type_arr</div>
      </div>
      {/* item_group_arr 棋盘 */}
      {itemGroupArr && (
        <div>
          <table style={{ borderCollapse: 'collapse', margin: '0 auto' }}>
            <tbody>
              {groupArr[currentLayer].map((rowArr, r) => (
                <tr key={r}>
                  {rowArr.map((cell, c) => (
                    <td
                      key={c}
                      style={{
                        width: 32, height: 32,
                        background: getGroupColor(cell),
                        border: '1px solid #ccc',
                        textAlign: 'center',
                        fontSize: 12,
                        cursor: 'pointer',
                        padding: 0,
                      }}
                    >
                      <Tooltip title={`(${r},${c}) 分组: ${GROUP_MAP[cell] || cell} (编号:${cell})`}>
                        <span style={{ display: 'inline-block', width: '100%', height: '100%' }}>
                          {GROUP_MAP[cell] || cell}
                        </span>
                      </Tooltip>
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          <div style={{ textAlign: 'center', marginTop: 8, fontWeight: 'bold' }}>item_group_arr</div>
        </div>
      )}
    </div>
  );
} 