const api = require('../../utils/api');
const { DEFAULT_API_BASE_URL } = require('../../utils/config');

Page({
  data: {
    features: [
      { key: 'career', mark: 'C', title: 'AI 职业规划', desc: '结合专业、兴趣与目标岗位，生成方向建议与行动计划。', path: '/pages/career/career', bg: '#eef2ff', color: '#4f46e5' },
      { key: 'skills', mark: 'S', title: '能力画像', desc: '录入技能自评，看到优势、短板与提升建议。', path: '/pages/skills/skills', bg: '#ecfeff', color: '#0891b2' },
      { key: 'resume', mark: 'R', title: 'AI 智能简历', desc: '基于真实信息组织简历，支持编辑、保存与回读。', path: '/pages/resume/resume', bg: '#f0fdf4', color: '#16a34a' },
      { key: 'interview', mark: 'I', title: 'AI 模拟面试', desc: '生成针对性问题，逐题作答并获得结构化反馈。', path: '/pages/interview/interview', bg: '#fff7ed', color: '#ea580c' },
    ],
    steps: [
      { title: '先做职业规划', desc: '明确目标岗位与技能重点，避免盲目努力。' },
      { title: '再建能力画像', desc: '诚实录入技能自评，找到需要补齐的短板。' },
      { title: '生成并完善简历', desc: '按真实经历填写，生成后逐项核对再保存。' },
      { title: '进行模拟面试', desc: '围绕目标岗位练习，用反馈定位表达短板。' },
    ],
    checking: false,
    backendReady: false,
    apiBaseUrl: DEFAULT_API_BASE_URL,
  },

  onShow() {
    this.setData({ apiBaseUrl: wx.getStorageSync('careerAiApiBaseUrl') || DEFAULT_API_BASE_URL });
    this.checkBackend();
  },

  onApiInput(event) {
    this.setData({ apiBaseUrl: event.detail.value });
  },

  saveApiBaseUrl() {
    const value = this.data.apiBaseUrl.trim().replace(/\/$/, '');
    if (!value) {
      wx.showToast({ title: '请输入接口地址', icon: 'none' });
      return;
    }
    wx.setStorageSync('careerAiApiBaseUrl', value);
    this.setData({ apiBaseUrl: value });
    wx.showToast({ title: '接口地址已保存', icon: 'success' });
    this.checkBackend();
  },

  checkBackend() {
    this.setData({ checking: true });
    api.request('/health', 'GET')
      .then(() => this.setData({ checking: false, backendReady: true }))
      .catch(() => this.setData({ checking: false, backendReady: false }));
  },

  openFeature(event) {
    const path = event.currentTarget.dataset.path;
    wx.navigateTo({
      url: path,
      fail() {
        wx.showToast({ title: '页面暂未开放', icon: 'none' });
      },
    });
  },

  openCareer() {
    wx.navigateTo({ url: '/pages/career/career' });
  },

  openInterview() {
    wx.navigateTo({ url: '/pages/interview/interview' });
  },
});
