App({
  globalData: {
    appName: '职航 AI',
  },
  onLaunch() {
    this.authReady = Promise.resolve();
  },
});
