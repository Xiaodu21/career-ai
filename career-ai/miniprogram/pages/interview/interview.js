const api = require('../../utils/cloud-api');
const { authPage } = require('../../utils/page-auth');

Page(authPage({
  data: {
    levels: ['初级', '中级', '高级'],
    levelIndex: 0,
    setup: { target: '', level: '初级', count: 5 },
    interviewId: null,
    questions: [],
    current: 0,
    currentQuestion: '',
    progress: 0,
    answerText: '',
    feedback: null,
    results: [],
    finished: false,
    averageScore: 0,
    loading: false,
  },

  onTargetInput(event) {
    this.setData({ 'setup.target': event.detail.value });
  },

  onCountInput(event) {
    const count = Math.max(1, Math.min(20, Number(event.detail.value) || 1));
    this.setData({ 'setup.count': count });
  },

  onLevelChange(event) {
    const index = Number(event.detail.value);
    this.setData({ levelIndex: index, 'setup.level': this.data.levels[index] });
  },

  onAnswerInput(event) {
    this.setData({ answerText: event.detail.value });
  },

  startInterview() {
    if (!this.data.setup.target.trim()) {
      wx.showToast({ title: '请填写目标岗位', icon: 'none' });
      return;
    }
    this.setData({ loading: true });
    api.startInterview({
      target: this.data.setup.target.trim(),
      level: this.data.setup.level,
      count: this.data.setup.count,
    }).then((response) => {
      const questions = response.data.questions || [];
      this.setData({
        interviewId: response.data.interview_id,
        questions,
        current: 0,
        currentQuestion: questions[0] || '',
        progress: questions.length ? Math.round(1 / questions.length * 100) : 0,
        answerText: '',
        feedback: null,
        results: [],
        finished: false,
        averageScore: 0,
        loading: false,
      });
    }).catch((error) => {
      this.setData({ loading: false });
      wx.showToast({ title: error.message || '操作失败，请重试', icon: 'none' });
    });
  },

  submitAnswer() {
    if (!this.data.answerText.trim() || this.data.feedback) return;
    const question = this.data.currentQuestion;
    this.setData({ loading: true });
    api.answerInterview({
      interview_id: this.data.interviewId,
      target: this.data.setup.target.trim(),
      level: this.data.setup.level,
      question,
      answer: this.data.answerText.trim(),
    }).then((response) => {
      const results = this.data.results.concat([{
        question,
        answer: this.data.answerText.trim(),
        score: response.data.score,
        improvements: response.data.improvements || [],
      }]);
      this.setData({ feedback: response.data, results, loading: false });
    }).catch((error) => {
      this.setData({ loading: false });
      wx.showToast({ title: error.message || '操作失败，请重试', icon: 'none' });
    });
  },

  nextQuestion() {
    if (!this.data.feedback) return;
    const next = this.data.current + 1;
    if (next >= this.data.questions.length) {
      const total = this.data.results.reduce((sum, item) => sum + Number(item.score || 0), 0);
      this.setData({
        finished: true,
        averageScore: this.data.results.length ? Math.round(total / this.data.results.length) : 0,
      });
      return;
    }
    this.setData({
      current: next,
      currentQuestion: this.data.questions[next],
      answerText: '',
      feedback: null,
      progress: Math.round((next + 1) / this.data.questions.length * 100),
    });
  },

  reset() {
    this.setData({
      interviewId: null,
      questions: [],
      current: 0,
      currentQuestion: '',
      progress: 0,
      answerText: '',
      feedback: null,
      results: [],
      finished: false,
      averageScore: 0,
    });
  },
}));
