import Plot from 'react-plotly.js';
import { Card, Empty, Slider, Space, Typography } from 'antd';

const { Text } = Typography;

const DatasetChart = ({ metadata, data, onSliceChange }) => {
  if (!metadata || !data) {
    return (
      <Card title="データ可視化">
        <Empty description="データセットを選択してください" />
      </Card>
    );
  }

  const { values, original_ndim, original_shape, slice_index } = data;

  const renderPlot = () => {
    if (original_ndim === 0) {
      return <Text strong>値: {values}</Text>;
    }

    if (original_ndim === 1) {
      return (
        <Plot
          data={[
            {
              x: values.map((_, idx) => idx),
              y: values,
              type: 'scatter',
              mode: 'lines+markers',
              marker: { color: '#1677ff' }
            }
          ]}
          layout={{ title: metadata.path, autosize: true }}
          useResizeHandler
          style={{ width: '100%', height: '400px' }}
        />
      );
    }

    if (original_ndim === 2 || (original_ndim === 3 && Array.isArray(values))) {
      return (
        <Plot
          data={[
            {
              z: values,
              type: 'heatmap',
              colorscale: 'Viridis'
            }
          ]}
          layout={{ title: metadata.path, autosize: true }}
          useResizeHandler
          style={{ width: '100%', height: '400px' }}
        />
      );
    }

    return <Text type="warning">4 次元以上のデータはサポートされていません。</Text>;
  };

  return (
    <Card title="データ可視化">
      <Space direction="vertical" style={{ width: '100%' }}>
        {original_ndim === 3 && (
          <Slider
            tooltip={{ formatter: (value) => `スライス ${value}` }}
            min={0}
            max={original_shape[0] - 1}
            value={slice_index ?? 0}
            onChange={onSliceChange}
          />
        )}
        {renderPlot()}
      </Space>
    </Card>
  );
};

export default DatasetChart;
