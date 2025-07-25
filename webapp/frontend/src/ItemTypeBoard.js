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
  6: '普通6',
  7: '普通7',
  8: '普通8',
  9: '普通9',
  10: '普通10',
  11: '道具1',
  12: '道具2',
  13: '道具3',
  14: '道具4',
  15: '特殊1',
  16: '特殊2',
  17: '特殊3',
  18: '特殊4',
  19: '特殊5',
  20: '特殊6',
  // ...可继续补全
};

const GROUP_MAP = {
  0: '空白',
  1: '普通',
  2: '道具',
  3: '特殊',
  4: '其他',
  5: '未知'
};
const GROUP_COLORS = ['#fff', '#8bc34a', '#ff9800', '#2196f3', '#e91e63', '#bdbdbd'];
function getGroupColor(idx) {
  return GROUP_COLORS[idx % GROUP_COLORS.length];
}

const COLORS = [
  '#fff', '#f00', '#0f0', '#00f', '#ff0', '#0ff', '#f0f', '#888', '#000',
  '#e57373', '#81c784', '#64b5f6', '#ffd54f', '#4dd0e1', '#ba68c8', '#bdbdbd',
  '#212121', '#ff8a65', '#a1887f', '#90caf9', '#a5d6a7', '#fff176', '#ce93d8',
  '#f06292', '#9575cd', '#7986cb', '#e0e0e0', '#b2dfdb', '#c5e1a5', '#ffb74d',
  '#dce775', '#fffde7', '#f5f5f5', '#b0bec5', '#cfd8dc', '#ffecb3', '#ffe0b2',
  '#d7ccc8', '#f8bbd0', '#c8e6c9', '#b3e5fc', '#e1bee7', '#f9fbe7', '#fbe9e7',
  '#e3f2fd', '#ede7f6', '#f3e5f5', '#e0f2f1', '#f1f8e9', '#fce4ec', '#f3e5f5',
  '#e8eaf6', '#f5f5f5', '#fffde7', '#e0f7fa', '#f9fbe7', '#fbe9e7', '#e3f2fd',
  '#ede7f6', '#f3e5f5', '#e0f2f1', '#f1f8e9', '#fce4ec', '#f3e5f5', '#e8eaf6',
  '#f5f5f5', '#fffde7', '#e0f7fa', '#f9fbe7', '#fbe9e7', '#e3f2fd', '#ede7f6',
  '#f3e5f5', '#e0f2f1', '#f1f8e9', '#fce4ec', '#f3e5f5', '#e8eaf6', '#f5f5f5',
  '#fffde7', '#e0f7fa', '#f9fbe7', '#fbe9e7', '#e3f2fd', '#ede7f6', '#f3e5f5',
  '#e0f2f1', '#f1f8e9', '#fce4ec', '#f3e5f5', '#e8eaf6', '#f5f5f5', '#fffde7',
  '#e0f7fa', '#f9fbe7', '#fbe9e7', '#e3f2fd', '#ede7f6', '#f3e5f5', '#e0f2f1',
  '#f1f8e9', '#fce4ec', '#f3e5f5', '#e8eaf6', '#f5f5f5', '#fffde7', '#e0f7fa',
  '#f9fbe7', '#fbe9e7', '#e3f2fd', '#ede7f6', '#f3e5f5', '#e0f2f1', '#f1f8e9',
  '#fce4ec', '#f3e5f5', '#e8eaf6', '#f5f5f5', '#fffde7', '#e0f7fa', '#f9fbe7',
  '#fbe9e7', '#e3f2fd', '#ede7f6', '#f3e5f5', '#e0f2f1', '#f1f8e9', '#fce4ec',
  '#f3e5f5', '#e8eaf6', '#f5f5f5', '#fffde7', '#e0f7fa', '#f9fbe7', '#fbe9e7',
  '#e3f2fd', '#ede7f6', '#f3e5f5', '#e0f2f1', '#f1f8e9', '#fce4ec', '#f3e5f5',
  '#e8eaf6', '#f5f5f5', '#fffde7', '#e0f7fa', '#f9fbe7', '#fbe9e7', '#e3f2fd',
  '#ede7f6', '#f3e5f5', '#e0f2f1', '#f1f8e9', '#fce4ec', '#f3e5f5', '#e8eaf6',
  '#f5f5f5', '#fffde7', '#e0f7fa', '#f9fbe7', '#fbe9e7', '#e3f2fd', '#ede7f6',
  '#f3e5f5', '#e0f2f1', '#f1f8e9', '#fce4ec', '#f3e5f5', '#e8eaf6', '#f5f5f5',
  '#fffde7', '#e0f7fa', '#f9fbe7', '#fbe9e7', '#e3f2fd', '#ede7f6', '#f3e5f5',
  '#e0f2f1', '#f1f8e9', '#fce4ec', '#f3e5f5', '#e8eaf6', '#f5f5f5', '#fffde7',
];
function getColor(idx) { return COLORS[idx % COLORS.length]; }
const LAYER_NAMES = ['top', 'middle', 'bottom'];

export default function ItemTypeBoard({ itemTypeArr, itemGroupArr, row = 11, col = 9, layer = 3, action }) {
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
                  return (
                    <td
                      key={c}
                      style={{
                        width: 32, height: 32,
                        background: getColor(cell),
                        border: highlight ? (highlight === 'from' ? '2px solid red' : '2px dashed red') : '1px solid #ccc',
                        textAlign: 'center',
                        fontSize: 12,
                        cursor: 'pointer',
                        padding: 0,
                      }}
                    >
                      <Tooltip title={`(${r},${c}) 类型: ${ITEM_TYPE_MAP[cell] || cell} (编号:${cell})`}>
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