import { Card, Empty, Tree } from 'antd';

const TreeView = ({ data, onSelect, selectedKeys }) => (
  <Card title="ファイル構造">
    {data.length ? (
      <Tree
        showLine
        treeData={data}
        selectedKeys={selectedKeys}
        onSelect={(keys) => keys.length && onSelect(keys[0])}
        height={600}
      />
    ) : (
      <Empty description="ツリーを取得してください" />
    )}
  </Card>
);

export default TreeView;
