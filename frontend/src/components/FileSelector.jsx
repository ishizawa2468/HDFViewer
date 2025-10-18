import { Button, Input, Space, Typography } from 'antd';

const { Title, Text } = Typography;

const FileSelector = ({ value, onChange, onLoadTree, loading }) => {
  const handleSubmit = () => {
    if (!value.trim()) return;
    onLoadTree(value.trim());
  };

  return (
    <Space direction="vertical" style={{ width: '100%' }}>
      <Title level={4}>HDF5 ファイル選択</Title>
      <Text type="secondary">ローカル上の HDF5 ファイルパスを指定してください。</Text>
      <Space.Compact style={{ width: '100%' }}>
        <Input value={value} onChange={(e) => onChange(e.target.value)} placeholder="/path/to/data.h5" />
        <Button type="primary" loading={loading} onClick={handleSubmit}>
          ツリーを取得
        </Button>
      </Space.Compact>
    </Space>
  );
};

export default FileSelector;
