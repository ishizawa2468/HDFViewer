import { useCallback, useEffect, useMemo, useState } from 'react';
import { Col, ConfigProvider, Layout, message, Row, Spin, Typography } from 'antd';
import TemplateManager from './components/TemplateManager.jsx';
import FileSelector from './components/FileSelector.jsx';
import TreeView from './components/TreeView.jsx';
import DatasetDetails from './components/DatasetDetails.jsx';
import DatasetChart from './components/DatasetChart.jsx';
import {
  addTemplatePath,
  buildTree,
  deleteTemplatePath,
  downloadCsv,
  fetchDatasetData,
  fetchDatasetMetadata,
  fetchTemplates
} from './api/index.js';

const { Header, Content } = Layout;
const { Title } = Typography;

const mapTreeNodes = (nodes, map) =>
  nodes.map((node) => {
    const children = mapTreeNodes(node.children ?? [], map);
    const transformed = {
      title: node.title,
      key: node.key,
      isLeaf: node.type === 'dataset',
      children
    };
    map[node.key] = { ...node, children };
    return transformed;
  });

const App = () => {
  const [templates, setTemplates] = useState([]);
  const [filePath, setFilePath] = useState('');
  const [treeData, setTreeData] = useState([]);
  const [nodeMap, setNodeMap] = useState({});
  const [selectedKey, setSelectedKey] = useState();
  const [metadata, setMetadata] = useState(null);
  const [datasetData, setDatasetData] = useState(null);
  const [loadingTree, setLoadingTree] = useState(false);
  const [loadingDataset, setLoadingDataset] = useState(false);

  useEffect(() => {
    fetchTemplates()
      .then((res) => setTemplates(res.data.paths))
      .catch((error) => {
        console.error(error);
        message.error('テンプレートの取得に失敗しました');
      });
  }, []);

  const refreshTree = useCallback(
    async (path) => {
      setLoadingTree(true);
      try {
        const response = await buildTree(path);
        const map = {};
        const tree = mapTreeNodes(response.data, map);
        setTreeData(tree);
        setNodeMap(map);
        setSelectedKey(undefined);
        setMetadata(null);
        setDatasetData(null);
        setFilePath(path);
      } catch (error) {
        console.error(error);
        message.error('HDF5 ツリーの取得に失敗しました');
      } finally {
        setLoadingTree(false);
      }
    },
    []
  );

  const handleTemplateAdd = async (path) => {
    try {
      const response = await addTemplatePath(path);
      setTemplates(response.data.paths);
      message.success('テンプレートを追加しました');
    } catch (error) {
      console.error(error);
      message.error('テンプレートの追加に失敗しました');
    }
  };

  const handleTemplateDelete = async (path) => {
    try {
      const response = await deleteTemplatePath(path);
      setTemplates(response.data.paths);
      message.success('テンプレートを削除しました');
    } catch (error) {
      console.error(error);
      message.error('テンプレートの削除に失敗しました');
    }
  };

  const handleSelectNode = async (key) => {
    if (!nodeMap[key] || nodeMap[key].type !== 'dataset') {
      setSelectedKey(key);
      setMetadata(null);
      setDatasetData(null);
      return;
    }
    setSelectedKey(key);
    setLoadingDataset(true);
    try {
      const [metaResponse, dataResponse] = await Promise.all([
        fetchDatasetMetadata(filePath, key),
        fetchDatasetData(filePath, key, undefined)
      ]);
      setMetadata(metaResponse.data);
      setDatasetData(dataResponse.data);
    } catch (error) {
      console.error(error);
      message.error('データセットの読み込みに失敗しました');
    } finally {
      setLoadingDataset(false);
    }
  };

  const handleSliceChange = async (sliceIndex) => {
    if (!selectedKey) return;
    setLoadingDataset(true);
    try {
      const response = await fetchDatasetData(filePath, selectedKey, sliceIndex);
      setDatasetData(response.data);
    } catch (error) {
      console.error(error);
      message.error('スライスの読み込みに失敗しました');
    } finally {
      setLoadingDataset(false);
    }
  };

  const handleDownloadCsv = async () => {
    if (!metadata) return;
    try {
      const response = await downloadCsv(filePath, metadata.path);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const anchor = document.createElement('a');
      anchor.href = url;
      anchor.download = `${metadata.path.replace(/\//g, '_')}.csv`;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error(error);
      message.error('CSV のダウンロードに失敗しました');
    }
  };

  const csvDisabled = useMemo(() => {
    if (!metadata) return true;
    return metadata.ndim === 0 || metadata.ndim > 2;
  }, [metadata]);

  return (
    <ConfigProvider theme={{ token: { colorPrimary: '#1677ff' } }}>
      <Layout style={{ minHeight: '100vh' }}>
        <Header style={{ background: '#001529' }}>
          <Title level={3} style={{ color: '#fff', margin: 0 }}>
            HDF Viewer
          </Title>
        </Header>
        <Content style={{ padding: 24 }}>
          <Row gutter={[24, 24]}>
            <Col span={8}>
              <TemplateManager
                templates={templates}
                onAdd={handleTemplateAdd}
                onDelete={handleTemplateDelete}
                onUse={(path) => {
                  setFilePath(path);
                  refreshTree(path);
                }}
              />
            </Col>
            <Col span={16}>
              <FileSelector value={filePath} onChange={setFilePath} onLoadTree={refreshTree} loading={loadingTree} />
            </Col>
          </Row>
          <Row gutter={[24, 24]} style={{ marginTop: 24 }}>
            <Col span={10}>
              <Spin spinning={loadingTree}>
                <TreeView data={treeData} onSelect={handleSelectNode} selectedKeys={selectedKey ? [selectedKey] : []} />
              </Spin>
            </Col>
            <Col span={14}>
              <Spin spinning={loadingDataset}>
                <Row gutter={[24, 24]}>
                  <Col span={24}>
                    <DatasetDetails metadata={metadata} onDownloadCsv={handleDownloadCsv} disableCsv={csvDisabled} />
                  </Col>
                  <Col span={24}>
                    <DatasetChart metadata={metadata} data={datasetData} onSliceChange={handleSliceChange} />
                  </Col>
                </Row>
              </Spin>
            </Col>
          </Row>
        </Content>
      </Layout>
    </ConfigProvider>
  );
};

export default App;
