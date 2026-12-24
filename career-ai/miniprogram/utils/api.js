const { getApiBaseUrl } = require('./config');

function request(path, method, data) {
  return new Promise((resolve, reject) => {
    wx.request({
      url: getApiBaseUrl() + path,
      method: method || 'GET',
      data: data || {},
      header: {
        'content-type': 'application/json',
      },
      timeout: 60000,
      success(response) {
        if (response.statusCode >= 200 && response.statusCode < 300) {
          resolve(response);
          return;
        }
        const detail = response.data && response.data.detail;
        let message = '请求失败，请稍后重试';
        if (typeof detail === 'string') message = detail;
        else if (Array.isArray(detail) && detail.length) message = detail[0].msg || message;
        else if (response.data && response.data.message) message = response.data.message;
        wx.showToast({ title: message, icon: 'none' });
        reject(new Error(message));
      },
      fail(error) {
        const message = error.errMsg && error.errMsg.indexOf('timeout') >= 0
          ? '请求超时，请稍后重试'
          : '无法连接后端服务，请检查接口地址和网络';
        wx.showToast({ title: message, icon: 'none' });
        reject(new Error(message));
      },
    });
  });
}

function post(path, data) {
  return request(path, 'POST', data);
}

function get(path) {
  return request(path, 'GET');
}

module.exports = {
  request,
  post,
  get,
  careerPlan: (data) => post('/career/plan', data),
  analyzeSkills: (data) => post('/skills/analyze', data),
  generateResume: (data) => post('/resume/generate', data),
  saveResume: (data) => post('/resume/save', data),
  readResume: (id) => get('/resume/' + id),
  startInterview: (data) => post('/interview/start', data),
  answerInterview: (data) => post('/interview/answer', data),
};
