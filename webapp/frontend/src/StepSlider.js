import React from 'react';
import { Slider } from 'antd';

export default function StepSlider({ totalSteps, value, onChange, small }) {
  return (
    <div style={{ margin: small ? 8 : 24 }}>
      <Slider
        min={1}
        max={totalSteps}
        value={value}
        onChange={onChange}
        tooltip={{ open: true }}
        marks={{ 1: '1', [totalSteps]: String(totalSteps) }}
        style={{ height: small ? 16 : undefined }}
        trackStyle={{ height: small ? 4 : 8 }}
        handleStyle={{ height: small ? 16 : 24, width: small ? 16 : 24, marginTop: small ? -6 : -10 }}
        railStyle={{ height: small ? 4 : 8 }}
      />
    </div>
  );
} 