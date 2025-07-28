import React, { useEffect, useState, useRef } from 'react';
import { Card, Typography, Spin } from 'antd';
import StepSlider from './StepSlider';
import ItemTypeBoard from './ItemTypeBoard';
import StepRecordsDashboard from './StepRecordsDashboard';

function App() {
  const [steps, setSteps] = useState([]);
  const [currentStep, setCurrentStep] = useState(1);
  const [stepDetail, setStepDetail] = useState(null);
  const [loading, setLoading] = useState(false);
  const [stepFiles, setStepFiles] = useState([]); // step文件列表
  const [selectedFile, setSelectedFile] = useState(''); // 当前选中的step文件
  const [dir, setDir] = useState('../step_records'); // 新增：当前目录，默认step_records
  const boardRef = useRef(null);

  // 获取指定目录下的json文件列表
  useEffect(() => {
    if (!dir) return;
    fetch(`/api/list_json_files?dir=${encodeURIComponent(dir)}`)
      .then(res => res.json())
      .then(files => {
        if (Array.isArray(files)) {
          setStepFiles(files);
          setSelectedFile(files[0] || '');
        } else {
          setStepFiles([]);
          setSelectedFile('');
        }
      });
  }, [dir]);

  // 选中文件变化时加载steps
  useEffect(() => {
    if (selectedFile) {
      fetch(`/api/steps?file=${encodeURIComponent(dir + '/' + selectedFile)}`)
        .then(res => res.json())
        .then(data => {
          setSteps(data);
          setCurrentStep(data[0]?.step || 1);
        });
    }
  }, [selectedFile, dir]);

  // currentStep变化时加载stepDetail
  useEffect(() => {
    if (currentStep && selectedFile) {
      setLoading(true);
      fetch(`/api/step/${currentStep}?file=${encodeURIComponent(dir + '/' + selectedFile)}`)
        .then(res => res.json())
        .then(data => {
          setStepDetail(data);
          setLoading(false);
        });
    }
  }, [currentStep, selectedFile, dir]);

  // 移除自动滚动逻辑，切换步数时页面不再滚动

  return (
    <div style={{ padding: 24, maxWidth: 1200, margin: '0 auto' }}>
      <Typography.Title level={2}>Step记录可视化</Typography.Title>
      {/* 新增：目录输入框和step文件选择下拉框 */}
      <div style={{ marginBottom: 16, display: 'flex', alignItems: 'center', gap: 12 }}>
        <span>选择目录：</span>
        <input
          type="text"
          value={dir}
          onChange={e => setDir(e.target.value)}
          style={{ padding: 4, fontSize: 16, width: 260 }}
        />
        <span>选择step记录文件：</span>
        <select
          value={selectedFile}
          onChange={e => setSelectedFile(e.target.value)}
          style={{ padding: 4, fontSize: 16 }}
        >
          {stepFiles.map(f => (
            <option key={f} value={f}>{f}</option>
          ))}
        </select>
      </div>
      {loading ? <Spin /> : stepDetail && (
        <>
          <Card style={{ marginBottom: 24 }}>
            <b>Step {stepDetail.step} 动作：</b> {JSON.stringify(stepDetail.action)}<br />
            <b>Reward:</b> {stepDetail.reward}
          </Card>
          <div ref={boardRef} />
          <Card
            ref={boardRef}
            style={{ marginBottom: 24, display: 'flex', flexDirection: 'row', alignItems: 'flex-start', justifyContent: 'center', minHeight: 400, boxSizing: 'border-box' }}
            bodyStyle={{ width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: 24 }}
          >
            {/* 标题单独一行 */}
            <div style={{ fontWeight: 'bold', fontSize: 20, textAlign: 'center', marginBottom: 24 }}>
              item_type_arr & item_group_arr 棋盘可视化
            </div>
            {/* 进度条放到棋盘上方，并缩小尺寸 */}
            <div style={{ position: 'absolute', left: 0, right: 0, top: -40, display: 'flex', justifyContent: 'center', zIndex: 2 }}>
              <div style={{ width: 300 }}>
                <StepSlider
                  totalSteps={steps.length}
                  value={currentStep}
                  onChange={setCurrentStep}
                  small // 传递small属性，稍后修改StepSlider支持
                />
              </div>
            </div>
            <div style={{ display: 'flex', flexDirection: 'row', alignItems: 'flex-start', justifyContent: 'center', width: '100%' }}>
              {/* reward_detail信息展示，放在棋盘左边 */}
              <div style={{ minWidth: 220, marginRight: 32, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', justifyContent: 'center' }}>
                <div style={{ fontWeight: 'bold', fontSize: 18, marginBottom: 8 }}>reward_detail</div>
                <textarea
                  style={{ width: 200, height: 180, fontSize: 14, fontFamily: 'monospace', background: '#f6f6f6', border: '1px solid #ccc', borderRadius: 6, padding: 8, resize: 'none' }}
                  value={stepDetail.reward_detail ? JSON.stringify(stepDetail.reward_detail, null, 2) : ''}
                  readOnly
                />
              </div>
              {/* 翻页按钮 */}
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', marginRight: 32, gap: 16 }}>
                <button
                  onClick={() => setCurrentStep(s => Math.max(1, s - 1))}
                  disabled={currentStep <= 1}
                  style={{ padding: '12px 18px', fontSize: 18, borderRadius: 6, border: '1px solid #1890ff', background: currentStep <= 1 ? '#eee' : '#1890ff', color: currentStep <= 1 ? '#aaa' : '#fff', cursor: currentStep <= 1 ? 'not-allowed' : 'pointer', minWidth: 80 }}
                >
                  上一页
                </button>
                <button
                  onClick={() => setCurrentStep(s => Math.min(steps.length, s + 1))}
                  disabled={currentStep >= steps.length}
                  style={{ padding: '12px 18px', fontSize: 18, borderRadius: 6, border: '1px solid #1890ff', background: currentStep >= steps.length ? '#eee' : '#1890ff', color: currentStep >= steps.length ? '#aaa' : '#fff', cursor: currentStep >= steps.length ? 'not-allowed' : 'pointer', minWidth: 80 }}
                >
                  下一页
                </button>
              </div>
              {/* 棋盘可视化 */}
              <div style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
                <ItemTypeBoard 
                  itemTypeArr={stepDetail.prev_observation?.item_type_arr} 
                  itemGroupArr={stepDetail.prev_observation?.item_group_arr}
                  action={stepDetail.action}
                  actionMask={stepDetail.action_mask}
                />
              </div>
              {/* reward信息展示 */}
              <div style={{ minWidth: 120, marginLeft: 32, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', justifyContent: 'center' }}>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                  <div>
                    <div style={{ fontWeight: 'bold', fontSize: 18, marginBottom: 8 }}>Reward</div>
                    <div style={{ fontSize: 28, color: '#faad14', fontWeight: 'bold', background: '#fffbe6', borderRadius: 8, padding: '12px 24px', boxShadow: '0 2px 8px #f0f1f2' }}>
                      {stepDetail.reward}
                    </div>
                  </div>
                  <div>
                    <div style={{ fontWeight: 'bold', fontSize: 18, marginBottom: 8 }}>剩余步数</div>
                    <div style={{ fontSize: 28, color: '#52c41a', fontWeight: 'bold', background: '#f6ffed', borderRadius: 8, padding: '12px 24px', boxShadow: '0 2px 8px #f0f1f2' }}>
                      {stepDetail.left_steps}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </Card>
          <Card title="完整 observation (可滚动)">
            <pre style={{ maxHeight: 300, overflow: 'auto', background: '#f7f7f7', padding: 12 }}>
              {JSON.stringify(stepDetail.observation, null, 2)}
            </pre>
          </Card>
          <Card title="完整 prev_observation (可滚动)">
            <pre style={{ maxHeight: 300, overflow: 'auto', background: '#f0f7ff', padding: 12 }}>
              {JSON.stringify(stepDetail.prev_observation, null, 2)}
            </pre>
          </Card>
          {/* 新增：全局step记录可视化 */}
          <Card title="Step记录全局可视化" style={{ marginTop: 32 }}>
            <StepRecordsDashboard steps={steps} />
          </Card>
        </>
      )}
    </div>
  );
}

export default App; 