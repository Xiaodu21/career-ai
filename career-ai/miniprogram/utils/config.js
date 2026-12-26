const DEFAULT_API_BASE_URL = 'https://career-ai-test.app.workbuddy.host/api/v2';
const DEFAULT_SHARE_CODE = 'IVXMOF65JE';

const STORAGE_KEY = 'careerAiApiBaseUrl';
const STORAGE_VERSION_KEY = 'careerAiApiBaseUrlVersion';
const STORAGE_VERSION = '2026-12-25-7';

function getApiBaseUrl() {
  const stored = wx.getStorageSync(STORAGE_KEY);
  if (
    wx.getStorageSync(STORAGE_VERSION_KEY) === STORAGE_VERSION &&
    typeof stored === 'string' &&
    /^https?:\/\//.test(stored)
  ) {
    return stored.replace(/\/$/, '');
  }
  return DEFAULT_API_BASE_URL;
}

function setApiBaseUrl(value) {
  const url = String(value || '').trim().replace(/\/$/, '');
  if (!/^https?:\/\/.+\/api$/.test(url)) throw new Error('接口地址必须以 http:// 或 https:// 开头，并以 /api 结尾');
  wx.setStorageSync(STORAGE_KEY, url);
  wx.setStorageSync(STORAGE_VERSION_KEY, STORAGE_VERSION);
  return url;
}

function getApiUrl(path) {
  const separator = getApiBaseUrl().includes('?') ? '&' : '?';
  return getApiBaseUrl() + path + separator + 'sharecode=' + encodeURIComponent(DEFAULT_SHARE_CODE);
}

module.exports = {
  DEFAULT_API_BASE_URL,
  getApiBaseUrl,
  getApiUrl,
  setApiBaseUrl,
};
