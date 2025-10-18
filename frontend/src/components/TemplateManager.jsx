import { useState } from 'react';
import { Button, Input, List, Space, Typography } from 'antd';

const { Title, Text } = Typography;

const TemplateManager = ({ templates, onAdd, onDelete, onUse }) => {
  const [value, setValue] = useState('');

  const handleAdd = () => {
    if (!value.trim()) return;
    onAdd(value.trim());
    setValue('');
  };

  return (
    <Space direction="vertical" style={{ width: '100%' }}>
      <Title level={4}>テンプレートパス</Title>
      <Text type="secondary">
        よく利用する HDF5 ファイルのパスを登録できます。
      </Text>
      <Space.Compact style={{ width: '100%' }}>
        <Input
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="/path/to/file.h5"
        />
        <Button type="primary" onClick={handleAdd}>
          追加
        </Button>
      </Space.Compact>
      <List
        bordered
        dataSource={templates}
        locale={{ emptyText: '登録されたパスはありません' }}
        renderItem={(item) => (
          <List.Item
            actions={[
              onUse && (
                <Button type="link" onClick={() => onUse(item)} key="use">
                  選択
                </Button>
              ),
              <Button danger type="text" onClick={() => onDelete(item)} key="delete">
                削除
              </Button>
            ]}
          >
            <Text code>{item}</Text>
          </List.Item>
        )}
      />
    </Space>
  );
};

export default TemplateManager;
