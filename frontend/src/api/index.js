import client from './client.js';

export const fetchTemplates = () => client.get('/api/templates');
export const addTemplatePath = (path) => client.post('/api/templates', { path });
export const deleteTemplatePath = (path) => client.delete('/api/templates', { data: { path } });
export const buildTree = (filePath) => client.post('/api/hdf/tree', { file_path: filePath });
export const fetchDatasetMetadata = (filePath, datasetPath) =>
  client.post('/api/hdf/dataset/metadata', {
    file_path: filePath,
    dataset_path: datasetPath
  });
export const fetchDatasetData = (filePath, datasetPath, sliceIndex) =>
  client.post('/api/hdf/dataset/data', {
    file_path: filePath,
    dataset_path: datasetPath,
    slice_index: sliceIndex
  });
export const downloadCsv = (filePath, datasetPath) =>
  client.post(
    '/api/hdf/dataset/csv',
    { file_path: filePath, dataset_path: datasetPath },
    { responseType: 'blob' }
  );
