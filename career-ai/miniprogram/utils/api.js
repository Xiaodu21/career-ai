const { getApiBaseUrl, getApiUrl } = require('./config');
const auth = require('./auth');

function sendRequest(options, attempt, resolve, reject) {
  wx.request({
    ...options,
    timeout: 20000,
    fail(error) {
      if (attempt < 2) {
        setTimeout(() => sendRequest(options, attempt + 1, resolve, reject), 800);
        return;
      }
      const errMsg = (error && error.errMsg) || '';
      let message = '连接失败：' + (errMsg || '网络异常');
      if (/not in domain list/i.test(errMsg)) {
        message = '手机端请开启调试模式：点右上角「…」→「打开调试」，重启小程序后重试';
      } else if (/127\.0\.0\.1|localhost/i.test(getApiBaseUrl())) {
        message = '当前接口是电脑本地地址，手机访问不到；请在微信开发者工具里点「编译」使用';
      }
      wx.showToast({ title: message, icon: 'none', duration: 4000 });
      reject(new Error(message));
    },
  });
}

function request(path, method, data) {
  return new Promise((resolve, reject) => {
    sendRequest({
      url: getApiUrl(path),
      method: method || 'GET',
      data: data || {},
      header: {
        'content-type': 'application/json',
        ...(auth.getToken() ? { 'X-Auth-Token': auth.getToken() } : {}),
      },
      success(response) {
        if (response.statusCode === 401) {
          auth.clearSession();
          const message = '登录已失效，请重新登录';
          wx.showToast({ title: message, icon: 'none' });
          reject(new Error(message));
          return;
        }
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
    }, 0, resolve, reject);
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
