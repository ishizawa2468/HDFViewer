import { Button, Card, Descriptions, Empty, Space, Typography } from 'antd';

const { Text } = Typography;

const DatasetDetails = ({ metadata, onDownloadCsv, disableCsv }) => {
  if (!metadata) {
    return (
      <Card title="データセット詳細">
        <Empty description="データセットを選択してください" />
      </Card>
    );
  }

  return (
    <Card
      title="データセット詳細"
      extra={
        <Button onClick={onDownloadCsv} disabled={disableCsv}>
          CSV ダウンロード
        </Button>
      }
    >
      <Descriptions column={1} bordered size="small">
        <Descriptions.Item label="パス">{metadata.path}</Descriptions.Item>
        <Descriptions.Item label="データ型">{metadata.dtype}</Descriptions.Item>
        <Descriptions.Item label="形状">{metadata.shape.join(' × ')}</Descriptions.Item>
        <Descriptions.Item label="次元数">{metadata.ndim}</Descriptions.Item>
        <Descriptions.Item label="要素数">{metadata.size}</Descriptions.Item>
      </Descriptions>
      {disableCsv && (
        <Space style={{ marginTop: 12 }}>
          <Text type="warning">CSV は 1 次元または 2 次元データでのみ利用できます。</Text>
        </Space>
      )}
    </Card>
  );
};

export default DatasetDetails;
