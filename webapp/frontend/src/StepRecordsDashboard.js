import React, { useState, useEffect } from "react";
import ReactECharts from "echarts-for-react";

function StepRecordsDashboard({ steps }) {
  const [records, setRecords] = useState([]);
  const [error, setError] = useState("");

  // 如果有props.steps，直接用
  useEffect(() => {
    if (steps && Array.isArray(steps) && steps.length > 0) {
      setRecords(steps);
      setError("");
    }
  }, [steps]);

  // 文件上传
  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (evt) => {
      try {
        const data = JSON.parse(evt.target.result);
        setRecords(data);
        setError("");
      } catch (err) {
        setError("文件格式错误，请上传有效的JSON step记录文件。");
      }
    };
    reader.readAsText(file, "utf-8");
  };

  // 摘要信息
  const getSummary = () => {
    if (!records.length) return null;
    const totalSteps = records.length;
    const totalReward = records.reduce((acc, r) => acc + r.reward, 0);
    const avgReward = totalReward / totalSteps;
    const finalStatus = records[records.length - 1]?.game_status || "unknown";
    // 操作类型统计
    const opCounts = {};
    records.forEach((r) => {
      const op = r.action?.operation_name || "unknown";
      opCounts[op] = (opCounts[op] || 0) + 1;
    });
    // 位置统计
    const posCounts = {};
    records.forEach((r) => {
      const pos = `(${r.action?.row},${r.action?.col})`;
      posCounts[pos] = (posCounts[pos] || 0) + 1;
    });
    const topPositions = Object.entries(posCounts)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 5);

    return (
      <div style={{ margin: "24px 0" }}>
        <h3>摘要信息</h3>
        <div>总步数: {totalSteps}</div>
        <div>总Reward: {totalReward.toFixed(4)}</div>
        <div>平均Reward: {avgReward.toFixed(4)}</div>
        <div>最终游戏状态: {finalStatus}</div>
        <div style={{ marginTop: 8 }}>
          <b>操作类型分布:</b>
          <ul>
            {Object.entries(opCounts).map(([op, count]) => (
              <li key={op}>
                {op}: {count}次 ({((count / totalSteps) * 100).toFixed(1)}%)
              </li>
            ))}
          </ul>
        </div>
        <div>
          <b>最常操作的位置 (前5):</b>
          <ul>
            {topPositions.map(([pos, count]) => (
              <li key={pos}>
                {pos}: {count}次
              </li>
            ))}
          </ul>
        </div>
      </div>
    );
  };

  // Reward趋势图
  const getRewardTrendOption = () => {
    if (!records.length) return {};
    const steps = records.map((r) => r.step);
    const rewards = records.map((r) => r.reward);
    let cumulative = [];
    rewards.reduce((acc, cur, idx) => {
      cumulative[idx] = acc + cur;
      return cumulative[idx];
    }, 0);

    return {
      title: [
        { text: "单步Reward趋势", left: "center", top: 0 },
        { text: "累积Reward趋势", left: "center", top: "55%" }
      ],
      grid: [
        { left: 60, right: 30, top: 40, height: "35%" },
        { left: 60, right: 30, top: "60%", height: "35%" }
      ],
      tooltip: { trigger: "axis" },
      xAxis: [
        { type: "category", data: steps, gridIndex: 0, name: "Step" },
        { type: "category", data: steps, gridIndex: 1, name: "Step" }
      ],
      yAxis: [
        { type: "value", gridIndex: 0, name: "Reward" },
        { type: "value", gridIndex: 1, name: "累积Reward" }
      ],
      series: [
        {
          name: "Reward",
          type: "line",
          data: rewards,
          xAxisIndex: 0,
          yAxisIndex: 0,
          lineStyle: { color: "#5470C6" }
        },
        {
          name: "累积Reward",
          type: "line",
          data: cumulative,
          xAxisIndex: 1,
          yAxisIndex: 1,
          lineStyle: { color: "#EE6666" }
        }
      ]
    };
  };

  // 操作类型分布
  const getOperationDistributionOption = () => {
    if (!records.length) return {};
    const opCounts = {};
    records.forEach((r) => {
      const op = r.action?.operation_name || "unknown";
      opCounts[op] = (opCounts[op] || 0) + 1;
    });
    const labels = Object.keys(opCounts);
    const sizes = Object.values(opCounts);

    return {
      title: [
        { text: "操作类型分布（饼图）", left: "25%", top: 0 },
        { text: "操作类型统计（柱状图）", left: "75%", top: 0, textAlign: "right" }
      ],
      grid: [
        { left: "55%", right: 30, top: 60, width: "40%" }
      ],
      tooltip: { trigger: "item" },
      legend: { left: "left", top: 40, data: labels },
      series: [
        {
          name: "操作类型分布",
          type: "pie",
          radius: "40%",
          center: ["25%", "55%"],
          data: labels.map((label, i) => ({
            value: sizes[i],
            name: label
          })),
          label: { formatter: "{b}: {d}%" }
        },
        {
          name: "操作类型统计",
          type: "bar",
          xAxisIndex: 0,
          yAxisIndex: 0,
          data: sizes,
          barWidth: 30,
          itemStyle: { color: "#91cc75" },
          label: { show: true, position: "top" }
        }
      ],
      xAxis: [
        {
          type: "category",
          data: labels,
          gridIndex: 0,
          axisLabel: { rotate: 45 }
        }
      ],
      yAxis: [
        {
          type: "value",
          gridIndex: 0
        }
      ]
    };
  };

  // 动作热力图
  const getActionHeatmapOption = () => {
    if (!records.length) return {};
    // 假设11x9
    const rows = 11, cols = 9;
    const grid = Array.from({ length: rows }, () => Array(cols).fill(0));
    records.forEach((r) => {
      const row = r.action?.row;
      const col = r.action?.col;
      if (
        typeof row === "number" &&
        typeof col === "number" &&
        row >= 0 &&
        row < rows &&
        col >= 0 &&
        col < cols
      ) {
        grid[row][col] += 1;
      }
    });
    // 转为echarts热力图数据格式
    const data = [];
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        data.push([c, r, grid[r][c]]);
      }
    }
    return {
      title: { text: "动作位置分布热力图", left: "center" },
      tooltip: { position: "top" },
      grid: { left: 60, right: 30, top: 60, bottom: 40 },
      xAxis: {
        type: "category",
        data: Array.from({ length: cols }, (_, i) => i),
        name: "列"
      },
      yAxis: {
        type: "category",
        data: Array.from({ length: rows }, (_, i) => i),
        name: "行"
      },
      visualMap: {
        min: 0,
        max: Math.max(...data.map((d) => d[2])),
        calculable: true,
        orient: "horizontal",
        left: "center",
        bottom: 10
      },
      series: [
        {
          name: "动作热力图",
          type: "heatmap",
          data: data,
          label: { show: true },
          emphasis: { itemStyle: { shadowBlur: 10, shadowColor: "rgba(0,0,0,0.5)" } }
        }
      ]
    };
  };

  // 游戏状态时间线
  const getGameStatusTimelineOption = () => {
    if (!records.length) return {};
    const steps = records.map((r) => r.step);
    const statuses = records.map((r) => r.game_status || "unknown");
    const leftSteps = records.map((r) =>
      typeof r.left_steps === "number" ? r.left_steps : 0
    );
    // 状态转为数字
    const statusSet = Array.from(new Set(statuses));
    const statusToNum = Object.fromEntries(statusSet.map((s, i) => [s, i]));
    const statusNums = statuses.map((s) => statusToNum[s]);

    return {
      title: [
        { text: "游戏状态变化", left: "center", top: 0 },
        { text: "剩余步数变化", left: "center", top: "55%" }
      ],
      grid: [
        { left: 60, right: 30, top: 40, height: "35%" },
        { left: 60, right: 30, top: "60%", height: "35%" }
      ],
      tooltip: { trigger: "axis" },
      xAxis: [
        { type: "category", data: steps, gridIndex: 0, name: "Step" },
        { type: "category", data: steps, gridIndex: 1, name: "Step" }
      ],
      yAxis: [
        {
          type: "category",
          data: statusSet,
          gridIndex: 0,
          name: "游戏状态"
        },
        {
          type: "value",
          gridIndex: 1,
          name: "剩余步数"
        }
      ],
      series: [
        {
          name: "游戏状态",
          type: "line",
          data: statusNums,
          xAxisIndex: 0,
          yAxisIndex: 0,
          symbol: "circle",
          lineStyle: { color: "#73c0de" },
          label: {
            show: true,
            formatter: (params) => statusSet[params.data]
          }
        },
        {
          name: "剩余步数",
          type: "line",
          data: leftSteps,
          xAxisIndex: 1,
          yAxisIndex: 1,
          symbol: "circle",
          lineStyle: { color: "#fac858" }
        }
      ]
    };
  };

  return (
    <div style={{ padding: 24 }}>
      <h2>Step记录可视化</h2>
      {/* 仅在未传入steps时显示文件上传 */}
      {!steps && (
        <input type="file" accept=".json" onChange={handleFileChange} />
      )}
      {error && <div style={{ color: "red" }}>{error}</div>}

      {records.length > 0 && (
        <>
          {getSummary()}

          <div style={{ margin: "32px 0" }}>
            <h3>Reward趋势图</h3>
            <ReactECharts option={getRewardTrendOption()} style={{ height: 500 }} />
          </div>

          <div style={{ margin: "32px 0" }}>
            <h3>操作类型分布</h3>
            <ReactECharts option={getOperationDistributionOption()} style={{ height: 500 }} />
          </div>

          <div style={{ margin: "32px 0" }}>
            <h3>动作位置热力图</h3>
            <ReactECharts option={getActionHeatmapOption()} style={{ height: 500 }} />
          </div>

          <div style={{ margin: "32px 0" }}>
            <h3>游戏状态时间线</h3>
            <ReactECharts option={getGameStatusTimelineOption()} style={{ height: 500 }} />
          </div>
        </>
      )}
    </div>
  );
}

export default StepRecordsDashboard; 