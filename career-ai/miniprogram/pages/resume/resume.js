const api = require('../../utils/cloud-api');
const { authPage } = require('../../utils/page-auth');

Page(authPage({
  data: {
    form: {
      name: '',
      phone: '',
      email: '',
      education: '',
      target: '',
      skillsText: '',
      projects: '',
    },
    generating: false,
    saving: false,
    reading: false,
    result: null,
    editedContent: '',
    savedId: null,
    readData: null,
  },

  onInput(event) {
    const field = event.currentTarget.dataset.field;
    this.setData({ ['form.' + field]: event.detail.value });
  },

  onContentInput(event) {
    this.setData({ editedContent: event.detail.value });
  },

  parseSkills() {
    return this.data.form.skillsText
      .split(/[,，、\n]/)
      .map((item) => item.trim())
      .filter(Boolean);
  },

  generate() {
    if (!this.data.form.name.trim()) {
      wx.showToast({ title: '请填写姓名', icon: 'none' });
      return;
    }
    this.setData({ generating: true });
    api.generateResume({
      name: this.data.form.name.trim(),
      phone: this.data.form.phone.trim(),
      email: this.data.form.email.trim(),
      education: this.data.form.education.trim(),
      target: this.data.form.target.trim(),
      skills: this.parseSkills(),
      projects: this.data.form.projects.trim(),
    }).then((response) => {
      this.setData({
        result: response.data,
        editedContent: response.data.content,
        savedId: null,
        readData: null,
        generating: false,
      });
    }).catch((error) => {
      this.setData({ generating: false });
      wx.showToast({ title: error.message || '生成失败，请重试', icon: 'none' });
    });
  },

  save() {
    if (!this.data.result || !this.data.editedContent.trim()) {
      wx.showToast({ title: '请先生成简历', icon: 'none' });
      return;
    }
    this.setData({ saving: true });
    api.saveResume({
      title: this.data.result.title,
      content: this.data.editedContent,
      sections: this.data.result.sections || {},
    }).then((response) => {
      this.setData({ savedId: response.data.id, saving: false });
      wx.showToast({ title: '简历已保存', icon: 'success' });
    }).catch((error) => {
      this.setData({ saving: false });
      wx.showToast({ title: error.message || '保存失败，请重试', icon: 'none' });
    });
  },

  readBack() {
    if (!this.data.savedId) return;
    this.setData({ reading: true });
    api.readResume(this.data.savedId).then((response) => {
      this.setData({ readData: response.data, reading: false });
    }).catch((error) => {
      this.setData({ reading: false });
      wx.showToast({ title: error.message || '读取失败，请重试', icon: 'none' });
    });
  },
}));
