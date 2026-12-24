const api = require('../../utils/api');

Page({
  data: {
    form: {
      target: '',
      skills: [
        { name: 'Python', score: 75 },
        { name: '机器学习', score: 60 },
        { name: '深度学习', score: 45 },
        { name: '项目实践', score: 70 },
      ],
    },
    chartSkills: [],
    loading: false,
    result: null,
  },

  onTargetInput(event) {
    this.setData({ 'form.target': event.detail.value });
  },

  onSkillName(event) {
    const index = Number(event.currentTarget.dataset.index);
    this.setData({ ['form.skills[' + index + '].name']: event.detail.value });
  },

  onScoreChange(event) {
    const index = Number(event.currentTarget.dataset.index);
    this.setData({ ['form.skills[' + index + '].score']: Number(event.detail.value) });
  },

  addSkill() {
    this.setData({
      'form.skills': this.data.form.skills.concat([{ name: '', score: 50 }]),
    });
  },

  removeSkill(event) {
    const index = Number(event.currentTarget.dataset.index);
    const skills = this.data.form.skills.slice();
    skills.splice(index, 1);
    this.setData({ 'form.skills': skills });
  },

  submit() {
    const valid = this.data.form.skills.filter((item) => item.name.trim());
    if (!valid.length) {
      wx.showToast({ title: '请至少添加一项技能', icon: 'none' });
      return;
    }
    const skills = valid.map((item) => ({ name: item.name.trim(), score: item.score }));
    this.setData({ loading: true });
    api.analyzeSkills({ target: this.data.form.target.trim(), skills })
      .then((response) => {
        this.setData({
          result: response.data,
          chartSkills: skills,
          loading: false,
        });
      })
      .catch(() => this.setData({ loading: false }));
  },
});
