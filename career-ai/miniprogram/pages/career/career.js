const api = require('../../utils/cloud-api');
const { authPage } = require('../../utils/page-auth');

Page(authPage({
  data: {
    grades: ['大一', '大二', '大三', '大四', '研一', '研二', '研三', '其他'],
    gradeIndex: 2,
    form: {
      major: '',
      grade: '大三',
      interests: '',
      skillsText: '',
      target: '',
    },
    loading: false,
    result: null,
    source: '',
  },

  onInput(event) {
    const field = event.currentTarget.dataset.field;
    this.setData({ ['form.' + field]: event.detail.value });
  },

  onGradeChange(event) {
    const index = Number(event.detail.value);
    this.setData({
      gradeIndex: index,
      'form.grade': this.data.grades[index],
    });
  },

  parseSkills() {
    return this.data.form.skillsText
      .split(/[,，、\n]/)
      .map((item) => item.trim())
      .filter(Boolean);
  },

  submit() {
    if (!this.data.form.major.trim()) {
      wx.showToast({ title: '请填写专业', icon: 'none' });
      return;
    }
    if (!this.data.form.target.trim()) {
      wx.showToast({ title: '请填写目标岗位', icon: 'none' });
      return;
    }
    this.setData({ loading: true });
    api.careerPlan({
      major: this.data.form.major.trim(),
      grade: this.data.form.grade,
      interests: this.data.form.interests.trim(),
      skills: this.parseSkills(),
      target: this.data.form.target.trim(),
    }).then((response) => {
      this.setData({
        result: response.data,
        source: response.header && response.header['X-AI-Source'] === 'api' ? '真实 AI' : '演示 AI',
        loading: false,
      });
    }).catch((error) => {
      this.setData({ loading: false });
      wx.showToast({ title: error.message || '生成失败，请重试', icon: 'none' });
    });
  },
}));
